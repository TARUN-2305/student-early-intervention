"""QR code for the published demo video, for the printed report and the References slide.

Writes artifacts/review2/figures/demo-qr.png, used by all three builders. (XeTeX cannot read segno's PDF
output; a QR is square modules, so a large PNG prints just as sharply.) Black on white with the standard
four-module quiet zone, so phones read it from paper or a projector.
"""
import sys
from pathlib import Path

import segno

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "report"))
import content as C  # noqa: E402

OUT = ROOT / "artifacts" / "review2" / "figures" / "demo-qr.png"

qr = segno.make_qr(C.DEMO_URL, error="m")  # error correction is raised automatically if the size allows
qr.save(OUT, scale=24, border=4)
print(f"{C.DEMO_URL}: version {qr.version}, error level {qr.error}, "
      f"{qr.symbol_size(scale=1, border=0)[0]} modules -> {OUT}")
