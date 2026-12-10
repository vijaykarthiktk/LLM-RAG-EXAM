#!/usr/bin/env python3
"""Convert study/*.md to styled PDFs in study/pdf/ using ReportLab + DejaVu."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".venv", "lib", "python3.14", "site-packages"))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, HRFlowable, Preformatted, KeepTogether)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pdf")
os.makedirs(OUT, exist_ok=True)

# --- fonts (DejaVu ships with matplotlib in the venv) ---
import matplotlib
FDIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DVS", os.path.join(FDIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVS-B", os.path.join(FDIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVS-I", os.path.join(FDIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DVS-BI", os.path.join(FDIR, "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFont(TTFont("DVM", os.path.join(FDIR, "DejaVuSansMono.ttf")))
pdfmetrics.registerFontFamily("DVS", normal="DVS", bold="DVS-B", italic="DVS-I", boldItalic="DVS-BI")

NAVY = colors.HexColor("#1F3864")
LIGHT = colors.HexColor("#EEF2F7")
GREY = colors.HexColor("#808080")

sTitle = ParagraphStyle("Title", fontName="DVS-B", fontSize=19, leading=24, textColor=NAVY, spaceAfter=6)
sH2 = ParagraphStyle("H2", fontName="DVS-B", fontSize=13.5, leading=17, textColor=NAVY, spaceBefore=12, spaceAfter=4)
sH3 = ParagraphStyle("H3", fontName="DVS-B", fontSize=11, leading=14, textColor=colors.HexColor("#2E5496"), spaceBefore=10, spaceAfter=3)
sBody = ParagraphStyle("Body", fontName="DVS", fontSize=9.5, leading=13.5, spaceAfter=4)
sBullet = ParagraphStyle("Bullet", parent=sBody, leftIndent=14, firstLineIndent=0, bulletIndent=4, spaceAfter=3)
sCell = ParagraphStyle("Cell", fontName="DVS", fontSize=8.3, leading=10.8)
sCellH = ParagraphStyle("CellH", parent=sCell, fontName="DVS-B", textColor=colors.white)
sCode = ParagraphStyle("Code", fontName="DVM", fontSize=8, leading=10.5, leftIndent=8, spaceAfter=4)
sCover = ParagraphStyle("Cover", fontName="DVS-B", fontSize=26, leading=32, textColor=NAVY, alignment=1)
sCoverSub = ParagraphStyle("CoverSub", fontName="DVS", fontSize=13, leading=18, alignment=1, textColor=colors.HexColor("#404040"))


def inline(text):
    t = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"`([^`]+)`", r'<font face="DVM" size="8.5">\1</font>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<i>\1</i>", t)
    return t


def md_to_story(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    story, buf = [], []

    def flush():
        if buf:
            story.append(Paragraph(inline(" ".join(buf)), sBody))
            buf.clear()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        # fenced code
        if stripped.startswith("```"):
            flush(); i += 1; code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            i += 1
            esc = "\n".join(code).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Preformatted(esc, sCode))
            continue
        # table
        if stripped.startswith("|"):
            flush(); rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c or "-") for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                ncol = max(len(r) for r in rows)
                avail = A4[0] - 36 * mm
                widths = [avail / ncol] * ncol
                data = []
                for ri, r in enumerate(rows):
                    r = r + [""] * (ncol - len(r))
                    style = sCellH if ri == 0 else sCell
                    data.append([Paragraph(inline(c), style) for c in r])
                tbl = Table(data, colWidths=widths, repeatRows=1)
                cmds = [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("GRID", (0, 0), (-1, -1), 0.4, GREY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
                for ri in range(1, len(rows)):
                    if ri % 2 == 0:
                        cmds.append(("BACKGROUND", (0, ri), (-1, ri), LIGHT))
                tbl.setStyle(TableStyle(cmds))
                story.append(tbl); story.append(Spacer(1, 4))
            continue
        if not stripped:
            flush(); i += 1; continue
        if re.fullmatch(r"-{3,}", stripped):
            flush(); story.append(HRFlowable(width="100%", thickness=0.7, color=GREY, spaceAfter=6, spaceBefore=4)); i += 1; continue
        m = re.match(r"^(#{1,4})\s+(.*)", stripped)
        if m:
            flush()
            lvl, txt = len(m.group(1)), inline(m.group(2))
            story.append(Paragraph(txt, sTitle if lvl == 1 else sH2 if lvl == 2 else sH3))
            i += 1; continue
        m = re.match(r"^[-*]\s+(.*)", stripped)
        if m:
            flush()
            story.append(Paragraph(inline(m.group(1)), sBullet, bulletText="•"))
            i += 1; continue
        m = re.match(r"^(\d+)\.\s+(.*)", stripped)
        if m:
            flush()
            story.append(Paragraph(inline(m.group(2)), sBullet, bulletText=m.group(1) + "."))
            i += 1; continue
        buf.append(stripped); i += 1
    flush()
    return story


def footer(title):
    def _f(canvas, doc):
        canvas.saveState()
        canvas.setFont("DVS", 7.5); canvas.setFillColor(GREY)
        canvas.drawString(18 * mm, 12 * mm, title[:80])
        canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, f"Page {doc.page}")
        canvas.setStrokeColor(colors.HexColor("#D9D9D9")); canvas.setLineWidth(0.5)
        canvas.line(18 * mm, 14.5 * mm, A4[0] - 18 * mm, 14.5 * mm)
        canvas.restoreState()
    return _f


def build_one(md_path, pdf_path):
    title = open(md_path, encoding="utf-8").readline().lstrip("# ").strip()
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=18*mm, title=title, author="LLM RAG Exam Buddy")
    doc.build(md_to_story(md_path), onFirstPage=footer(title), onLaterPages=footer(title))
    return title


def build_combined(md_files, pdf_path):
    story = [Paragraph("LLM, RAG &amp; Agentic AI", sCover), Spacer(1, 6),
             Paragraph("Complete Exam Buddy — All 4 Modules", sCoverSub), Spacer(1, 4),
             Paragraph("Module I Foundations · Module II RAG · Module III Agents · Module IV Security", sCoverSub),
             Spacer(1, 10),
             Paragraph("Notes + Cheat Sheet + Self-Test (30 MCQs, CO5 diagnosis drills, CO4 case drills)", sCoverSub),
             PageBreak()]
    for k, p in enumerate(md_files):
        if k: story.append(PageBreak())
        story.extend(md_to_story(p))
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=18*mm, title="LLM RAG Complete Exam Buddy", author="LLM RAG Exam Buddy")
    doc.build(story, onFirstPage=footer("LLM, RAG & Agentic AI — Exam Buddy"),
              onLaterPages=footer("LLM, RAG & Agentic AI — Exam Buddy"))


if __name__ == "__main__":
    files = sorted(f for f in os.listdir(HERE) if f.endswith(".md") and f != "make_pdfs.py")
    made = []
    for f in files:
        out = os.path.join(OUT, f[:-3] + ".pdf")
        t = build_one(os.path.join(HERE, f), out)
        made.append(out); print(f"OK  {os.path.basename(out)}  ({os.path.getsize(out)//1024} KB)  {t[:60]}")
    combined = os.path.join(OUT, "00_COMPLETE_Exam_Buddy_ALL.pdf")
    build_combined([os.path.join(HERE, f) for f in files], combined)
    print(f"OK  {os.path.basename(combined)}  ({os.path.getsize(combined)//1024} KB)  <- ALL IN ONE")
