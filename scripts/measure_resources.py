"""Measure time, memory and estimated energy for each stage of the system on this laptop.

Run it when nothing else heavy is running (the check-in evaluation skews timings):

    .venv\\Scripts\\python.exe scripts/measure_resources.py            # local tasks only
    .venv\\Scripts\\python.exe scripts/measure_resources.py --cloud    # also time Groq speech-to-text on a synthetic clip

Writes artifacts/review2/resources/resources.json and resources.csv.

Energy and CO2 come from CodeCarbon in machine mode. On Windows without a power-meter interface it
estimates CPU power from the processor's TDP and load and RAM power from its size, so every energy
figure here is an ESTIMATE, not a meter reading. CO2 uses CodeCarbon's grid intensity for India.
The ETL writes to a temporary folder, never over data/processed.
"""

from __future__ import annotations

import argparse
import csv
import gc
import json
import logging
import platform
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd
import psutil

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.academic.serving import CheckpointModel  # noqa: E402
from src.academic.training import fit_serving_artifact, predict_proba  # noqa: E402
from src.data.oulad_pipeline import CHECKPOINTS, OuladTemporalFeaturePipeline  # noqa: E402
from src.models.oulad_manifests import FEATURE_MANIFESTS  # noqa: E402
from src.utils.config import config  # noqa: E402

OUT = ROOT / "artifacts" / "review2" / "resources"
CLIP = ROOT / "eval" / "audio" / "synthetic_answer.wav"
MODELS = ["logistic_regression", "random_forest", "xgboost", "lightgbm"]
LLM_SAMPLE_ANSWERS = [
    "I work night shifts now so I mostly study on my days off, which has been patchy.",
    "Two deadlines landed in the same week and I missed one of them.",
    "Hypothesis testing still confuses me even after rereading the chapter.",
    "Honestly the course feels a bit pointless since the promotion fell through.",
    "I've been really tired looking after my mum, it's hard to focus.",
    "I don't really know who to ask, I just stay stuck.",
]
logging.getLogger("codecarbon").setLevel(logging.ERROR)


class PeakRSS:
    """Sample this process's resident memory every 50 ms while a task runs."""

    def __init__(self) -> None:
        self.proc = psutil.Process()
        self.start = self.peak = self.proc.memory_info().rss
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        while not self._stop.is_set():
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(0.05)

    def __enter__(self) -> "PeakRSS":
        self._t.start()
        return self

    def __exit__(self, *exc: Any) -> None:
        self._stop.set()
        self._t.join()
        self.peak = max(self.peak, self.proc.memory_info().rss)


def measure(name: str, fn: Callable[[], dict[str, Any] | None], note: str = "") -> dict[str, Any]:
    from codecarbon import OfflineEmissionsTracker

    gc.collect()
    tracker = OfflineEmissionsTracker(country_iso_code="IND", measure_power_secs=1, save_to_file=False,
                                      log_level="error", tracking_mode="machine")
    cpu0 = psutil.cpu_times()
    tracker.start()
    t0 = time.perf_counter()
    with PeakRSS() as mem:
        extra = fn() or {}
    seconds = time.perf_counter() - t0
    kg = tracker.stop() or 0.0
    data = tracker.final_emissions_data
    cpu1 = psutil.cpu_times()
    busy = (cpu1.user - cpu0.user) + (cpu1.system - cpu0.system)
    row = {
        "task": name,
        "seconds": round(seconds, 3),
        "peak_rss_mb": round(mem.peak / 2**20, 1),
        "rss_increase_mb": round((mem.peak - mem.start) / 2**20, 1),
        "cpu_busy_seconds": round(busy, 2),
        "energy_wh_est": round(float(getattr(data, "energy_consumed", 0.0)) * 1000, 4),
        "co2_g_est": round(float(kg) * 1000, 4),
        "note": note,
        **extra,
    }
    print(json.dumps({k: v for k, v in row.items() if k != "note"}), flush=True)
    return row


def cpu_name() -> str:
    """The marketing name (e.g. "12th Gen Intel(R) Core(TM) ..."); platform.processor() only gives the family code."""
    if platform.system() == "Windows":
        try:
            import subprocess
            out = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"],
                                 capture_output=True, text=True, timeout=30).stdout.strip()
            if out:
                return " ".join(out.split())
        except Exception:
            pass
    return platform.processor()


def model_process_memory() -> dict[str, float]:
    """Memory of the Ollama runner holding the model (a separate process, so peak_rss_mb above does not see it)."""
    best = None
    for pr in psutil.process_iter(["name"]):
        if (pr.info["name"] or "").lower().startswith(("llama-server", "ollama_llama_server")):
            try:
                mi = pr.memory_info()
            except psutil.Error:
                continue
            if best is None or mi.rss > best.rss:
                best = mi
    if best is None:
        return {}
    return {"model_process_rss_mb": round(best.rss / 2**20, 1),
            "model_process_private_mb": round(getattr(best, "private", best.vms) / 2**20, 1)}


def machine() -> dict[str, Any]:
    import sklearn

    freq = psutil.cpu_freq()
    return {
        "measured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "cpu": cpu_name(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "cpu_max_mhz": round(freq.max) if freq else None,
        "ram_gb": round(psutil.virtual_memory().total / 2**30, 1),
        "gpu": "none used (CPU only)",
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "scikit_learn": sklearn.__version__,
        "energy_method": "CodeCarbon (machine mode, TDP-based estimate on Windows); CO2 with India grid intensity",
    }


def load_cp(cp: str) -> pd.DataFrame:
    return pd.read_parquet(config.DATA_PROCESSED_DIR / "oulad" / f"oulad_checkpoint_{cp}.parquet")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cloud", action="store_true", help="also time Groq speech-to-text on the synthetic clip")
    ap.add_argument("--skip", nargs="*", default=[], help="task groups to skip: etl train score stt llm")
    ap.add_argument("--merge", action="store_true",
                    help="keep tasks already in resources.json and replace only the ones measured now")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []

    # ---------------------------------------------------------------- data pipeline (week_8 checkpoint)
    if "etl" not in args.skip:
        vle = config.DATA_RAW_DIR / "oulad" / "studentVle.csv" if hasattr(config, "DATA_RAW_DIR") else ROOT / "data/raw/oulad/studentVle.csv"
        with tempfile.TemporaryDirectory() as tmp:
            def etl() -> dict[str, Any]:
                p = OuladTemporalFeaturePipeline(processed_dir=Path(tmp))
                df = p.generate_checkpoint_dataset("week_8")
                return {"rows_out": int(len(df))}
            rows.append(measure("etl_week8_chunked", etl,
                                "Builds the day-56 feature table, streaming the 10.6M-row click log in chunks"))

        def full_load() -> dict[str, Any]:
            df = pd.read_csv(vle)
            n = len(df)
            del df
            return {"rows_in": int(n)}
        rows.append(measure("vle_full_load_in_memory", full_load,
                            "For comparison: loading the whole click log into memory at once (what chunking avoids)"))
        gc.collect()

    # ---------------------------------------------------------------- training (week_8, served feature set)
    if "train" not in args.skip:
        df = load_cp("week_8")
        train = df[df.code_presentation.str.startswith(config.SERVING_TRAIN_PREFIX)]
        test = df[df.code_presentation.str.startswith(config.DEMO_PRESENTATION_PREFIX)]
        feats = FEATURE_MANIFESTS["exp_e_no_demographics"]
        for m in MODELS:
            holder: dict[str, Any] = {}

            def fit(m: str = m) -> dict[str, Any]:
                holder["a"] = fit_serving_artifact(train, feats, m, "week_8", "exp_e_no_demographics",
                                                   CHECKPOINTS["week_8"].cutoff_day)
                return {"train_rows": int(len(train))}
            rows.append(measure(f"train_{m}_week8", fit,
                                "Preprocess + fit + isotonic calibration (3-fold) + threshold, 2013 students"))

            def score(m: str = m) -> dict[str, Any]:
                predict_proba(holder["a"], test)
                return {"test_rows": int(len(test))}
            r = measure(f"score_{m}_week8", score, "Calibrated estimates for every 2014 student at day 56")
            r["ms_per_student"] = round(r["seconds"] * 1000 / len(test), 4)
            rows.append(r)
        del df, train, test
        gc.collect()

    # ---------------------------------------------------------------- serving: SHAP explanations of the served model
    if "score" not in args.skip:
        served = CheckpointModel(config.ACADEMIC_MODELS_DIR / "week_8")
        sample = served.cohort.sample(200, random_state=config.RANDOM_SEED)
        X = sample[served.artifact["feature_cols"]]
        _ = served.explainer  # build once, outside the timing

        def shap200() -> dict[str, Any]:
            served.explainer.drivers(X)
            return {"students": 200, "served_model": served.artifact.get("model_name")}
        r = measure("shap_reasons_200_students", shap200, "Reasons (SHAP) for 200 students with the served model")
        r["ms_per_student"] = round(r["seconds"] * 1000 / 200, 3)
        rows.append(r)

    # ---------------------------------------------------------------- speech-to-text on a synthetic clip
    if "stt" not in args.skip and CLIP.exists():
        from src.speech.stt import GroqSTT, LocalWhisperSTT, decode_to_16k
        from src.utils.settings import get_settings

        audio = decode_to_16k(CLIP.read_bytes())
        secs = len(audio) / 16000
        local = LocalWhisperSTT(get_settings().whisper_model, "en")
        local.transcribe(audio)  # load and warm the model outside the timing

        def stt_local() -> dict[str, Any]:
            t = local.transcribe(audio)
            return {"audio_seconds": round(secs, 2), "words": len(t.text.split())}
        r = measure("stt_local_whisper_small", stt_local, "faster-whisper small, int8 on CPU, warm")
        r["seconds_per_audio_minute"] = round(r["seconds"] * 60 / secs, 2)
        rows.append(r)

        if args.cloud:
            s = get_settings()
            if s.groq_api_key is not None:
                g = GroqSTT(s.groq_api_key.get_secret_value(), s.groq_stt_model, "en")

                def stt_groq() -> dict[str, Any]:
                    t = g.transcribe(audio)
                    return {"audio_seconds": round(secs, 2), "words": len(t.text.split())}
                r = measure("stt_groq_whisper_large_v3_turbo", stt_groq,
                            "Hosted; laptop energy covers upload and waiting only, not the provider's servers")
                r["seconds_per_audio_minute"] = round(r["seconds"] * 60 / secs, 2)
                rows.append(r)

    # ---------------------------------------------------------------- local interviewer LLM per answer
    if "llm" not in args.skip:
        from src.checkin.llm import OllamaProvider
        from src.checkin.session import CheckinEngine

        for model in ("qwen2.5:1.5b", "qwen3:4b"):
            llm = OllamaProvider("http://127.0.0.1:11434", model, timeout=300, keep_alive="10m")
            try:  # load the model without judging a reply (qwen3 can answer a tiny warm-up prompt badly)
                import httpx
                httpx.post("http://127.0.0.1:11434/api/generate", json={"model": model, "keep_alive": "10m"},
                           timeout=300).raise_for_status()
            except Exception as exc:  # model missing or Ollama down: record and move on
                print(f"skip {model}: {type(exc).__name__}", flush=True)
                continue
            engine = CheckinEngine(llm, max_questions=12, max_probes=0)

            def answers(engine: CheckinEngine = engine) -> dict[str, Any]:
                state = engine.start(student_key="RES-1", checkpoint="week_8", drivers=[], features={},
                                     adaptive=False, seeded=False)
                for a in LLM_SAMPLE_ANSWERS:
                    engine.answer(state, a)
                return {"answers": len(LLM_SAMPLE_ANSWERS),
                        "completion_tokens": sum(c["completion_tokens"] for c in state.llm_calls)}
            r = measure(f"llm_{model.replace(':', '_')}_6_answers", answers,
                        "Safety screen + understanding step for 6 fixed answers (Ollama runs as its own process; "
                        "machine-mode energy includes it)")
            r["seconds_per_answer"] = round(r["seconds"] / len(LLM_SAMPLE_ANSWERS), 2)
            r["energy_wh_per_answer_est"] = round(r["energy_wh_est"] / len(LLM_SAMPLE_ANSWERS), 4)
            r.update(model_process_memory())
            print(json.dumps({k: r[k] for k in r if k.startswith("model_process")}), flush=True)
            rows.append(r)
            # unload so the next model and later tasks get the memory back
            try:
                import httpx
                httpx.post("http://127.0.0.1:11434/api/generate", json={"model": model, "keep_alive": 0}, timeout=30)
            except Exception:
                pass

    if args.merge and (OUT / "resources.json").exists():
        new = {r["task"] for r in rows}
        old = json.loads((OUT / "resources.json").read_text(encoding="utf-8"))["tasks"]
        rows = [r for r in old if r["task"] not in new] + rows
    result = {"machine": machine(), "tasks": rows}
    (OUT / "resources.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with (OUT / "resources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT / 'resources.json'}")


if __name__ == "__main__":
    main()
