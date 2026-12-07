"""Draw the Review 2 figures from artifacts/review2/numbers.json (and nothing else).

    .venv\\Scripts\\python.exe scripts/build_review2_figures.py

Writes PNGs (200 dpi, white background) to artifacts/review2/figures/. A figure whose source section is
missing from numbers.json is skipped and reported. Colours: the app's Railways Blue for single series,
grey vs blue for a two-way comparison, and a validated 4-hue categorical set (with marker shapes and a
legend, since three hues sit under 3:1 contrast) for the four model families.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
N = json.loads((ROOT / "artifacts" / "review2" / "numbers.json").read_text(encoding="utf-8"))
OUT = ROOT / "artifacts" / "review2" / "figures"

BLUE, GREY, INK, INK2, GRID = "#1f3a7a", "#9a9c94", "#16181d", "#5f625a", "#e6e7e2"
MODEL_COLOURS = {"logistic_regression": "#257de0", "random_forest": "#f47230", "xgboost": "#00b894", "lightgbm": "#f2a600"}
MODEL_MARKERS = {"logistic_regression": "o", "random_forest": "s", "xgboost": "D", "lightgbm": "^"}
MODEL_NAMES = {"logistic_regression": "Logistic regression", "random_forest": "Random forest",
               "xgboost": "XGBoost", "lightgbm": "LightGBM"}
CP_LABEL = {"week_4": "Day 28", "week_8": "Day 56", "week_12": "Day 84"}
CPS = ["week_4", "week_8", "week_12"]

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.facecolor": "white", "axes.facecolor": "white", "legend.frameon": False, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
})


def save(fig: plt.Figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {OUT / name}")


def model_tie() -> None:
    c = N["research"]["phases"]["c"]["by_checkpoint"]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    xs = range(len(CPS))
    for i, m in enumerate(MODEL_COLOURS):
        ys = [c[cp]["full_features_pr_auc_by_model"][m] for cp in CPS]
        ax.scatter([x + (i - 1.5) * 0.08 for x in xs], ys, s=55, color=MODEL_COLOURS[m], marker=MODEL_MARKERS[m],
                   edgecolors="white", linewidths=1.5, label=MODEL_NAMES[m], zorder=3)
    lo = [c[cp]["profile_only_pr_auc_range"][0] for cp in CPS]
    hi = [c[cp]["profile_only_pr_auc_range"][1] for cp in CPS]
    ax.fill_between(list(xs), lo, hi, color=GREY, alpha=0.25, linewidth=0, label="Profile only (no activity data)")
    base = [N["dataset"][cp]["base_rate_2014"] for cp in CPS]
    ax.plot(list(xs), base, color=INK2, linewidth=1, linestyle=(0, (4, 3)), label="Chance (base rate)")
    ax.set_xticks(list(xs), [CP_LABEL[cp] for cp in CPS])
    ax.set_ylabel("PR-AUC on 2014 students")
    ax.set_ylim(0.35, 0.85)
    spread = {cp: c[cp]["full_features_pr_auc_spread_across_models"] for cp in CPS}
    late = max(spread["week_8"], spread["week_12"])
    ax.set_title(f"From day 56 the four model families are within {late:.2f} PR-AUC; "
                 f"at day 28 the gap is {spread['week_4']:.2f}", fontsize=10.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8.5, ncol=3)
    save(fig, "fig_model_tie.png")


def fairness_served() -> None:
    s = N["served_models"]
    attrs = ["gender", "imd_band", "age_band", "disability", "region"]
    names = {"gender": "Gender", "imd_band": "Deprivation band", "age_band": "Age band", "disability": "Disability",
             "region": "Region"}
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.2), sharey=True)
    for ax, cp in zip(axes, CPS):
        f = s[cp]["fairness"]
        present = [a for a in attrs if a in f]
        gaps = [f[a]["fpr_gap"] * 100 for a in present]
        # a max-minus-min gap is biased upward, so its bootstrap interval can sit off the point estimate
        err = [[max(0.0, g - f[a]["fpr_gap_ci95"][0] * 100) for a, g in zip(present, gaps)],
               [max(0.0, f[a]["fpr_gap_ci95"][1] * 100 - g) for a, g in zip(present, gaps)]]
        ys = list(range(len(present)))[::-1]
        ax.barh(ys, gaps, height=0.55, color=BLUE, xerr=err, error_kw={"ecolor": INK2, "elinewidth": 1, "capsize": 2})
        ax.axvline(15, color=INK, linewidth=1, linestyle=(0, (4, 3)))
        ax.set_yticks(ys, [names[a] for a in present])
        ax.set_xlim(0, 30)
        ax.set_title(CP_LABEL[cp], fontsize=10)
        ax.text(15.6, ys[-1] - 0.45, "limit", fontsize=8, color=INK, va="center")
        ax.set_xlabel("False-alarm gap (points)")
        ax.grid(axis="y", visible=False)
    fig.suptitle("Served models: gap in false-alarm rate between groups (95% interval)", x=0.01, ha="left",
                 fontsize=11, fontweight="bold", color=INK)
    fig.tight_layout()
    save(fig, "fig_fairness_served.png")


def calibration() -> None:
    import pandas as pd  # noqa: F401  (kept for parity with other scripts)
    card = json.loads((ROOT / "models" / "academic" / "week_8" / "model_card.json").read_text(encoding="utf-8"))
    cc = card["holdout_2014"]["calibration_curve"]
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    ax.plot([0, 1], [0, 1], color=GREY, linewidth=1, linestyle=(0, (4, 3)), label="Perfect calibration")
    ax.plot(cc["predicted"], cc["observed"], color=BLUE, linewidth=2, marker="o", markersize=6,
            markeredgecolor="white", markeredgewidth=1.5, label="Served model, day 56")
    ax.set_xlabel("Estimated chance of not completing")
    ax.set_ylabel("Share who did not complete (2014)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("Estimate against outcome, day 56", fontsize=10.5)
    ax.legend(loc="upper left", fontsize=8.5)
    save(fig, "fig_calibration_day56.png")


def evaluation() -> None:
    ev = N["checkin_evaluation"]
    if "groups" not in ev:
        print("skip fig_checkin_eval.png:", ev.get("missing"))
        return
    groups = ev["groups"]
    models = sorted({g["model"] for g in groups})
    get = lambda m, c, k: next((g[k] for g in groups if g["model"] == m and g["condition"] == c), None)  # noqa: E731
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    panels = [("issue_found_top2", "Hidden issue in the report's top two areas", ev["chance_top2"]),
              ("other_areas_rated_none", "Other areas correctly rated 'no difficulty'", None)]
    for ax, (key, title, chance) in zip(axes, panels):
        for j, (cond, colour, label) in enumerate([("fixed", GREY, "Fixed questions"),
                                                   ("adaptive", BLUE, "Adaptive + seeded")]):
            vals = [(get(m, cond, key) or 0) * 100 for m in models]
            xs = [i + (j - 0.5) * 0.3 for i in range(len(models))]
            ax.bar(xs, vals, width=0.28, color=colour, label=label)
            for x, v in zip(xs, vals):
                ax.text(x, v + 2, f"{v:.0f}%", ha="center", fontsize=8.5, color=INK)
        if chance:
            ax.axhline(chance * 100, color=INK, linewidth=1, linestyle=(0, (4, 3)))
            ax.text(len(models) - 0.55, chance * 100 + 2, "chance", fontsize=8, color=INK, ha="right")
        ax.set_xticks(range(len(models)), models)
        ax.set_ylim(0, 110)
        ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", visible=False)
    axes[0].legend(loc="upper left", fontsize=8.5)
    fig.suptitle(f"Simulated-student check-ins ({ev['personas'] - ev['crisis_personas']} personas with one hidden issue)",
                 x=0.01, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.tight_layout()
    save(fig, "fig_checkin_eval.png")


def resources() -> None:
    r = N["resources"]
    if "tasks" not in r:
        print("skip fig_resources.png:", r.get("missing"))
        return
    nice = {
        "etl_week8_chunked": "Build day-56 features (chunked)",
        "vle_full_load_in_memory": "Load click log in memory (comparison)",
        "train_logistic_regression_week8": "Train logistic regression",
        "train_random_forest_week8": "Train random forest",
        "train_xgboost_week8": "Train XGBoost",
        "train_lightgbm_week8": "Train LightGBM",
        "shap_reasons_200_students": "Reasons for 200 students",
        "stt_local_whisper_small": "Transcribe 1 voice answer (local)",
        "stt_groq_whisper_large_v3_turbo": "Transcribe 1 voice answer (Groq)",
        "llm_qwen2.5_1.5b_6_answers": "6 check-in answers, qwen2.5 1.5B",
        "llm_qwen3_4b_6_answers": "6 check-in answers, qwen3 4B",
    }
    tasks = [t for t in r["tasks"] if t["task"] in nice]
    fig, axes = plt.subplots(1, 2, figsize=(10, 0.42 * len(tasks) + 1.2), sharey=True)
    ys = list(range(len(tasks)))[::-1]
    # time
    ax = axes[0]
    secs = [t["seconds"] for t in tasks]
    ax.barh(ys, secs, height=0.55, color=BLUE)
    for y, v in zip(ys, secs):
        ax.text(v * 1.08, y, f"{v:,.1f}" if v < 100 else f"{v:,.0f}", va="center", fontsize=8, color=INK)
    ax.set_xscale("log")
    ax.set_xlabel("Seconds (log scale)")
    ax.grid(axis="y", visible=False)
    # memory: our process, plus the Ollama process that holds the language model (a separate process)
    ax = axes[1]
    own = [t["peak_rss_mb"] for t in tasks]
    model = [t.get("model_process_rss_mb", 0.0) for t in tasks]
    ax.barh(ys, own, height=0.55, color=BLUE, label="Python process")
    if any(model):
        ax.barh(ys, model, left=own, height=0.55, color=GREY, edgecolor="white", linewidth=1.5,
                label="Language model (Ollama process)")
        ax.legend(loc="upper right", frameon=False, fontsize=8)
    for y, o, m in zip(ys, own, model):
        ax.text(o + m + 30, y, f"{o + m:,.0f}", va="center", fontsize=8, color=INK)
    ax.set_xlabel("Peak memory (MB)")
    ax.grid(axis="y", visible=False)
    axes[0].set_yticks(ys, [nice[t["task"]] for t in tasks])
    axes[1].set_xlim(0, max(o + m for o, m in zip(own, model)) * 1.15)
    fig.suptitle("Time and memory on the laptop (CPU only)", x=0.01, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.tight_layout()
    save(fig, "fig_resources.png")


def system_flow() -> None:
    """Four stages of the system, with who sees what. Plain boxes and arrows."""
    from matplotlib.patches import FancyBboxPatch

    stages = [("1  Flag early", "Calibrated model\nday 28 / 56 / 84\n(no demographics)"),
              ("2  Explain why", "SHAP reasons\nin plain facts\n+ what-if"),
              ("3  Talk to understand", "Private check-in\ntext or voice\nsafety stop"),
              ("4  Plan with a human", "Student reviews,\nthen shares;\nmentor follows up")]
    fig, ax = plt.subplots(figsize=(10, 2.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.6)
    ax.axis("off")
    for i, (head, body) in enumerate(stages):
        x = 0.1 + i * 2.5
        ax.add_patch(FancyBboxPatch((x, 0.35), 2.1, 1.9, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor="white", edgecolor=BLUE, linewidth=1.6))
        ax.add_patch(FancyBboxPatch((x, 1.75), 2.1, 0.5, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor=BLUE, edgecolor=BLUE, linewidth=1.6))
        ax.text(x + 1.05, 2.0, head, ha="center", va="center", color="white", fontsize=10, fontweight="bold")
        ax.text(x + 1.05, 1.05, body, ha="center", va="center", color=INK, fontsize=9.5, linespacing=1.4)
        if i < 3:
            ax.annotate("", xy=(x + 2.47, 1.3), xytext=(x + 2.13, 1.3),
                        arrowprops={"arrowstyle": "-|>", "color": INK2, "lw": 1.5})
    ax.text(0.1, 0.08, "Mentor sees: estimate, reasons, shared reports.   Student sees: plain facts, their own summary; "
            "never an estimate or tier.", fontsize=8.5, color=INK2)
    save(fig, "fig_system_flow.png")


if __name__ == "__main__":
    for fn in (system_flow, model_tie, fairness_served, calibration, evaluation, resources):
        fn()
