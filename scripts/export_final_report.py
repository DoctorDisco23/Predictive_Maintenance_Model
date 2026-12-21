"""Export the final eight-page Markdown report using existing matplotlib/Pillow.

No dependency installation. Run from any directory with the repository's pinned
benchmark environment. Refuses existing PDF/architecture outputs.
"""
from pathlib import Path
import re
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/final"


def architecture():
    fig, ax = plt.subplots(figsize=(11, 3.8), facecolor="white")
    ax.set(xlim=(0, 11), ylim=(0, 4)); ax.axis("off")
    for y, title, steps, color in (
        (2.8, "A. Completed UCI simulator benchmark",
         ["Static simulator rows\n16 predictors / 2 targets", "Frozen splits + seven\nstatistical baselines", "Coefficient interpolation\nand failed speed transfer"], "#205d82"),
        (.9, "B. Separate synthetic physics investigation",
         ["Known compressor law\nPrescribed eta + bias", "Varied operating points\nJoint linear least squares", "State + bias estimates\nRank failure exposed"], "#287065")):
        ax.text(.25, y+.65, title, fontsize=12, weight="bold", color=color)
        for j, label in enumerate(steps):
            x=.25+j*3.65
            ax.add_patch(FancyBboxPatch((x,y-.35),3.15,.8,boxstyle="round,pad=0.08",facecolor=color,edgecolor="none"))
            ax.text(x+1.575,y+.05,label,ha="center",va="center",fontsize=10,color="white")
            if j<2: ax.annotate("",xy=(x+3.55,y+.05),xytext=(x+3.2,y+.05),arrowprops={"arrowstyle":"->","color":color,"lw":2})
    ax.text(5.5,.1,"Separate evidence and targets; combined only in research interpretation",ha="center",fontsize=10,color="#404c59")
    path=DOC/"figures/architecture.png"
    if path.exists(): raise FileExistsError(path)
    fig.savefig(path,dpi=180,bbox_inches="tight"); plt.close(fig)


def main():
    output=ROOT/"output/pdf/technical-report.pdf"
    if output.exists(): raise FileExistsError(output)
    architecture()
    output.parent.mkdir(parents=True,exist_ok=True)
    pages=(DOC/"technical-report.md").read_text(encoding="utf-8").split("<!-- page -->")
    assert len(pages)==8
    with PdfPages(output,metadata={"Title":"Physics-Informed Degradation and Sensor Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study",
                                  "Subject":"Final computational engineering research report"}) as pdf:
        for index,page in enumerate(pages,1):
            fig=plt.figure(figsize=(8.27,11.69),facecolor="white")
            fig.text(.085,.958,"MARINE PROPULSION | COMPUTATIONAL ENGINEERING STUDY",fontsize=8,color="#205d82",weight="bold")
            y=.915
            for paragraph in re.split(r"\n\s*\n",page.strip()):
                if " | " in paragraph:
                    rows=[[c.strip() for c in row.split('|')] for row in paragraph.splitlines()]
                    widths=[max(len(row[j]) for row in rows) for j in range(len(rows[0]))]
                    lines=[' | '.join(c.ljust(widths[j]) for j,c in enumerate(row)) for row in rows]
                    fig.text(.085,y,'\n'.join(lines),fontsize=7.3,family='monospace',va='top',linespacing=1.5)
                    y-=len(lines)*.015+.02
                    continue
                paragraph=" ".join(paragraph.splitlines())
                match=re.fullmatch(r"!\[(.*?)\]\((.*?)\)",paragraph)
                if match:
                    label,path=match.groups(); path=DOC/path
                    im=Image.open(path); width=6.86; height=min(width*im.height/im.width,3.0)
                    fh=height/11.69
                    ax=fig.add_axes([.085,y-fh,.83,fh]); ax.imshow(im); ax.axis("off")
                    y-=fh+.013
                    lines=textwrap.wrap(label,100)
                    fig.text(.085,y,"\n".join(lines),fontsize=8,color="#4d5964",va="top")
                    y-=len(lines)*.012+.016
                    continue
                heading=paragraph.startswith("#")
                subheading=paragraph.startswith("##")
                text=paragraph.lstrip("# ") if heading else paragraph
                size=16 if heading and not subheading else 11 if subheading else 10
                wrap=57 if size==16 else 85 if heading else 96
                # Long source paths are wrapped, not clipped.
                lines=textwrap.wrap(text,width=wrap,break_long_words=True)
                line_height=(size*1.28)/72/11.69
                if y-len(lines)*line_height<.065:
                    raise RuntimeError(f"Page {index} overflow near {text[:65]}")
                fig.text(.085,y,"\n".join(lines),fontsize=size,weight="bold" if heading else "normal",
                         color="#163b53" if heading else "#202b33",va="top",linespacing=1.28)
                y-=len(lines)*line_height+(.013 if heading else .012)
            fig.text(.085,.035,"Final closure | Synthetic evidence is not machinery validation",fontsize=8,color="#52616c")
            fig.text(.915,.035,f"{index} / 8",ha="right",fontsize=8,color="#52616c")
            pdf.savefig(fig); plt.close(fig)
    print(f"Exported eight pages: {output}")


if __name__=="__main__":
    main()
