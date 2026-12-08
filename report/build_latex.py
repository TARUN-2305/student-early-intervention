"""Build the printed report with LaTeX (Tectonic, XeTeX engine) from the same content as the Word copy.

    .venv\\Scripts\\python.exe report/build_report.py     # Word copy for the guide (also renders the front pages)
    .venv\\Scripts\\python.exe report/build_latex.py      # printed PDF

The cover and the college certificate are the college template's own pages, taken from the Word copy's render
(report/_render/word_render.pdf) so that their format is exactly the template's. Page (i) is the internship
certificate itself (report/assets/industry_certificate.pdf).
Everything after them is typeset here: same page border, Times New Roman, the template's front-matter order and
page labels. Diagrams are included as vector PDFs. Output: report/Tarun_R_1RV23CS271_Internship_Report.pdf
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402

ROOT = HERE.parent
LATEX = HERE / "latex"
WORD_RENDER = HERE / "_render" / "word_render.pdf"
OUT_PDF = HERE / "Tarun_R_1RV23CS271_Internship_Report.pdf"
TECTONIC = ROOT / ".tools" / "tectonic" / "tectonic.exe"
MARK = re.compile(r"(\[(?:VERIFY|PENDING)[^\]]*\])")

PREAMBLE = r"""\documentclass[12pt,a4paper,oneside]{report}
\usepackage{fontspec}
\setmainfont{Times New Roman}
\setmonofont{Consolas}[Scale=0.88]
\usepackage[a4paper,left=3cm,right=2.2cm,top=2.4cm,bottom=2.6cm,footskip=1.1cm]{geometry}
\usepackage{setspace}
\setstretch{1.38}
\usepackage{graphicx,xcolor,array,booktabs,enumitem,float,placeins,needspace}
\usepackage[labelformat=empty,font={small,bf},justification=centering,skip=6pt]{caption}
\usepackage{titlesec,fancyhdr,pdfpages,eso-pic,tikz,soul}
\usepackage[titles]{tocloft}
\usepackage[hidelinks]{hyperref}
\definecolor{verify}{HTML}{FFF34D}
\setlength{\parskip}{5pt}
\setlength{\parindent}{0pt}
\emergencystretch=2em
\makeatletter\setlength{\@fptop}{0pt}\setlength{\@fpbot}{0pt plus 1fil}\makeatother
\sethlcolor{verify}
\hyphenation{VERIFY PENDING}
\newcommand{\verifymark}[1]{\hl{#1}}

% page border in the template's style: a double rule set in from the page edge
\newcommand{\pageborder}{\AddToShipoutPictureBG{\begin{tikzpicture}[remember picture,overlay]
  \draw[line width=2.4pt] ([xshift=0.84cm,yshift=-0.84cm]current page.north west) rectangle ([xshift=-0.84cm,yshift=0.84cm]current page.south east);
  \draw[line width=0.7pt] ([xshift=0.98cm,yshift=-0.98cm]current page.north west) rectangle ([xshift=-0.98cm,yshift=0.98cm]current page.south east);
\end{tikzpicture}}}

% page labels: (ii) in the front matter, 1 2 3 in the chapters
\newcommand{\pagefmt}{(\thepage)}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyfoot[C]{\small\pagefmt}
\fancypagestyle{plain}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyfoot[C]{\small\pagefmt}}

% headings as in the template: centred chapter label and title, bold numbered sections
\titleformat{\chapter}[display]{\normalfont\bfseries\centering\fontsize{16}{20}\selectfont}{Chapter \thechapter}{4pt}{}
\titlespacing*{\chapter}{0pt}{-12pt}{22pt}
\titleformat{\section}{\normalfont\bfseries\fontsize{14}{17}\selectfont}{}{0pt}{}
\titlespacing*{\section}{0pt}{14pt}{6pt}
\titleformat{\subsection}{\normalfont\bfseries\fontsize{12.5}{15}\selectfont}{}{0pt}{}
\titlespacing*{\subsection}{0pt}{12pt}{4pt}
\newcommand{\minorhead}[1]{\par\needspace{4\baselineskip}\vspace{4pt}\noindent\textbf{\textit{#1}}\par\nobreak\vspace{1pt}}

% contents and lists
\renewcommand{\contentsname}{\underline{Table of Contents}}
\renewcommand{\listfigurename}{\underline{List of Figures}}
\renewcommand{\listtablename}{\underline{List of Tables}}
\renewcommand{\cftchappresnum}{Chapter }
\setlength{\cftchapnumwidth}{5.6em}
\renewcommand{\cftchapfont}{\bfseries}
\renewcommand{\cftchappagefont}{\bfseries}
\renewcommand{\cftchapleader}{\cftdotfill{\cftdotsep}}
\setlength{\cftsecindent}{1.2em}
\setlength{\cftsecnumwidth}{2.6em}
\setlength{\cftsubsecindent}{3.8em}
\setlength{\cftsubsecnumwidth}{3.2em}
\renewcommand{\cftfigpresnum}{Figure }
\setlength{\cftfignumwidth}{6.2em}
\renewcommand{\cfttabpresnum}{Table }
\setlength{\cfttabnumwidth}{5.6em}
\setlength{\cftbeforechapskip}{6pt}
\newcommand{\frontentry}[1]{\addtocontents{toc}{\protect\contentsline{chapter}{#1}{(\thepage)}{}}}
\setlist[itemize]{leftmargin=1.3em,itemsep=2pt,topsep=3pt,parsep=0pt}
"""


def esc(text: str) -> str:
    """Escape one piece of plain text for LaTeX; [VERIFY ...] marks become highlighted boxes."""
    out = []
    for part in MARK.split(text):
        if not part:
            continue
        t = part.replace("\\", r"\textbackslash{}")
        for a, b in (("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"),
                     ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
            t = t.replace(a, b)
        for a, b in (("→", r"$\rightarrow$"), ("≤", r"$\leq$"), ("≥", r"$\geq$"), ("×", r"$\times$"),
                     ("±", r"$\pm$"), ("≈", r"$\approx$"), ("↔", r"$\leftrightarrow$")):
            t = t.replace(a, b)
        # let long file paths and links break after a slash instead of running into the margin
        t = re.sub(r"(?<=[A-Za-z0-9>.])/(?=[A-Za-z0-9<])", lambda m: r"/\allowbreak{}", t)
        # straight double quotes become curly pairs
        q = iter(["“", "”"] * 200)
        t = re.sub(r'"', lambda m: next(q), t)
        out.append(r"\verifymark{" + t + "}" if MARK.fullmatch(part) else t)
    return "".join(out)


def fig_path(path: Path) -> Path | None:
    path = Path(path)
    pdf = path.with_suffix(".pdf")
    if pdf.exists():
        return pdf
    return path if path.exists() else None


def tex_path(p: Path) -> str:
    return Path(p).resolve().as_posix()


def figure(path: Path, caption: str, width_cm: float) -> str:
    num, title = caption.split(": ", 1)
    num = num.replace("Figure ", "")
    src = fig_path(path)
    body = (rf"\includegraphics[width={min(width_cm, 15.6):.1f}cm,height=0.62\textheight,keepaspectratio]{{{tex_path(src)}}}"
            if src else r"\verifymark{[PENDING figure: " + esc(Path(path).name) + "]}")
    return (r"\begin{figure}[!htbp]\centering" + "\n" + body + "\n"
            + rf"\caption[{esc(title)}]{{{esc(caption)}}}" + "\n" + r"\end{figure}")


def table(caption: str, header: list[str], rows: list[list[str]], widths: list[float]) -> str:
    num, title = caption.split(": ", 1)
    num = num.replace("Table ", "")
    total = sum(widths)
    cols = "".join(rf">{{\raggedright\arraybackslash}}p{{\dimexpr {w / total:.3f}\linewidth-2\tabcolsep\relax}}"
                   for w in widths)
    lines = [r"\begin{table}[!htbp]\centering",
             rf"\caption[{esc(title)}]{{{esc(caption)}}}",
             r"\small\setstretch{1.08}\renewcommand{\arraystretch}{1.25}",
             rf"\begin{{tabular}}{{{cols}}}", r"\toprule",
             " & ".join(r"\textbf{" + esc(h) + "}" for h in header) + r" \\", r"\midrule"]
    lines += [" & ".join(esc(c) for c in row) + r" \\" for row in rows]
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


def heading(kind: str, text: str) -> str:
    m = re.match(r"(\d+(?:\.\d+)+) (.*)", text)
    cmd = "section" if kind == "h2" else "subsection"
    if not m:
        return rf"\FloatBarrier\{cmd}*{{{esc(text)}}}"
    num, title = m.groups()
    return (rf"\FloatBarrier\{cmd}*{{{num}\quad {esc(title)}}}"
            + rf"\addcontentsline{{toc}}{{{cmd}}}{{\protect\numberline{{{num}}}{esc(title)}}}")


def body(blocks: list[tuple]) -> str:
    out = []
    for b in blocks:
        kind = b[0]
        if kind == "chapter":
            out.append(rf"\FloatBarrier\chapter{{{esc(b[2])}}}")
        elif kind == "heading":
            out.append(r"\FloatBarrier\chapter*{" + esc(b[1]) + "}"
                       + r"\addcontentsline{toc}{chapter}{References and Annexures}")
        elif kind in ("h2", "h3"):
            out.append(heading(kind, b[1]))
        elif kind == "h4":
            out.append(r"\minorhead{" + esc(b[1]) + "}")
        elif kind == "p":
            out.append(esc(b[1]) + "\n")
        elif kind == "note":
            out.append(r"{\small\itshape " + esc(b[1]) + "}\n")
        elif kind == "bullets":
            out.append(r"\begin{itemize}" + "".join(r"\item " + esc(x) + "\n" for x in b[1]) + r"\end{itemize}")
        elif kind == "numbered":
            out.append(r"{\setstretch{1.15}\begin{enumerate}[label={[\arabic*]},leftmargin=2.4em,itemsep=4pt]"
                       + "".join(r"\item " + esc(x) + "\n" for x in b[1]) + r"\end{enumerate}}")
        elif kind == "table":
            out.append(table(b[1], b[2], b[3], b[4]))
        elif kind == "figure":
            out.append(figure(b[1], b[2], b[3]))
        elif kind == "qr":  # small, uncaptioned and not floating: it sits right under the paragraph that cites it
            out.append(r"\begin{center}\begin{minipage}{12cm}\centering\setstretch{1}"
                       + rf"\includegraphics[width=3.2cm]{{{tex_path(b[1])}}}\\[3pt]"
                       + r"{\small " + esc(b[2]) + r"}\end{minipage}\end{center}")
    return "\n\n".join(out)


def front_matter() -> str:
    ack = "\n\n".join(esc(t) for t in C.ACKNOWLEDGEMENT)
    summary = "\n\n".join(esc(t) for t in C.executive_summary())
    return rf"""
\includepdf[pages=1-2,pagecommand={{\thispagestyle{{empty}}}}]{{front.pdf}}
\pagenumbering{{roman}}\setcounter{{page}}{{1}}
\includepdf[pages=1,scale=0.9,pagecommand={{\thispagestyle{{plain}}\frontentry{{Certificate from Industry/Organization}}}}]{{../assets/industry_certificate.pdf}}
\pageborder
\chapter*{{\fontsize{{14}}{{17}}\selectfont ACKNOWLEDGEMENT}}\frontentry{{Acknowledgement}}
{ack}

\vspace{{1.2cm}}
\begin{{flushright}}\textbf{{{esc(C.STUDENT)}}}\\\textbf{{{esc(C.USN)}}}\end{{flushright}}
\chapter*{{\fontsize{{14}}{{17}}\selectfont Executive Summary}}\frontentry{{Executive Summary}}
{summary}
\clearpage{{\setstretch{{1.12}}\tableofcontents}}
\clearpage\frontentry{{List of Figures}}
{{\setstretch{{1.12}}\listoffigures}}
\clearpage\frontentry{{List of Tables}}
{{\setstretch{{1.12}}\listoftables}}
\clearpage
\pagenumbering{{arabic}}\setcounter{{page}}{{1}}
\renewcommand{{\pagefmt}}{{\thepage}}
"""


def build() -> Path:
    if not WORD_RENDER.exists():
        raise SystemExit("run report/build_report.py first: the front pages come from the Word copy's render")
    LATEX.mkdir(exist_ok=True)
    src = pymupdf.open(str(WORD_RENDER))
    front = pymupdf.open()
    front.insert_pdf(src, from_page=0, to_page=2)
    front.save(str(LATEX / "front.pdf"))
    tex = PREAMBLE + "\n\\begin{document}\n" + front_matter() + body(C.all_blocks()) + "\n\\end{document}\n"
    (LATEX / "main.tex").write_text(tex, encoding="utf-8")
    r = subprocess.run([str(TECTONIC), "--keep-logs", "--keep-intermediates", "main.tex"], cwd=LATEX,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("tectonic failed")
    missing = sorted(set(re.findall(r"Missing character: There is no (.) ", (LATEX / "main.log").read_text(
        encoding="utf-8", errors="replace"))))
    if missing:
        print("warning: glyphs missing from the font:", missing)
    shutil.copyfile(LATEX / "main.pdf", OUT_PDF)
    print(f"wrote {OUT_PDF} ({len(pymupdf.open(str(OUT_PDF)))} pages)")
    return OUT_PDF


if __name__ == "__main__":
    build()
