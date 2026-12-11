#!/usr/bin/env python3
"""Reproducible academic deliverables generator for Digital Line Coding & Signal Visualizer.

Generates editable Microsoft Word (.docx) and PowerPoint (.pptx) deliverables
from synthesized Markdown sources and verified project assets using Pandoc,
python-docx, python-pptx, and Pillow.

Usage (from project root with .venv-docs):
    .\\.venv-docs\\Scripts\\python.exe scripts/export_deliverables.py --force
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches as PptxInches
from pptx.util import Pt as PptxPt

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
ASSETS_DIR = DOCS_DIR / "assets"
DELIV_DIR = ROOT / "deliverables"
TEMPLATES_DIR = DELIV_DIR / "templates"
SOURCE_DIR = DELIV_DIR / "source"
DIAGRAMS_DIR = DELIV_DIR / "assets" / "diagrams"

# Engineering color palette
HEX_NAVY = "0F172A"
HEX_BLUE = "2563EB"
HEX_CYAN = "38BDF8"
HEX_TEAL = "14B8A6"
HEX_WHITE = "F8FAFC"
HEX_SLATE = "334155"
HEX_MUTED = "64748B"
HEX_BORDER = "CBD5E1"
HEX_TBL_HDR = "E2E8F0"
HEX_ROW_ALT = "F8FAFC"

PPT_NAVY = PptxRGB(0x0F, 0x17, 0x2A)
PPT_NAVY_MID = PptxRGB(0x1E, 0x29, 0x3B)
PPT_BLUE = PptxRGB(0x25, 0x63, 0xEB)
PPT_CYAN = PptxRGB(0x38, 0xBD, 0xF8)
PPT_TEAL = PptxRGB(0x14, 0xB8, 0xA6)
PPT_WHITE = PptxRGB(0xF8, 0xFA, 0xFC)
PPT_PURE_WHITE = PptxRGB(0xFF, 0xFF, 0xFF)
PPT_DARK = PptxRGB(0x0F, 0x17, 0x2A)
PPT_SLATE = PptxRGB(0x33, 0x41, 0x55)
PPT_MUTED = PptxRGB(0x64, 0x74, 0x8B)
PPT_CARD_BG = PptxRGB(0xFF, 0xFF, 0xFF)
PPT_CARD_BORDER = PptxRGB(0xCB, 0xD5, 0xE1)
PPT_SOFT_BLUE = PptxRGB(0xEF, 0xF6, 0xFF)
PPT_SOFT_TEAL = PptxRGB(0xF0, 0xFD, 0xFA)
PPT_SOFT_AMBER = PptxRGB(0xFF, 0xFB, 0xEB)
PPT_AMBER = PptxRGB(0xB4, 0x53, 0x09)

DIAGRAM_NAMES = [
    "diag01_architecture",
    "diag02_main_workflow",
    "diag03_line_coding_flow",
    "diag04_fft_psd_flow",
    "diag05_baseline_flow",
    "diag06_clock_flow",
    "diag07_lazy_csv_lifecycle",
]

REQUIRED_ASSETS = [
    ASSETS_DIR / "waveforms" / "exp01_waveforms_16bit.png",
    ASSETS_DIR / "spectra" / "exp02_fft_16bit.png",
    ASSETS_DIR / "spectra" / "exp03_psd_random_4096_boxcar.png",
    ASSETS_DIR / "spectra" / "exp03_psd_hann_vs_boxcar.png",
    ASSETS_DIR / "experiments" / "exp04_dc_analysis.png",
    ASSETS_DIR / "experiments" / "exp05_transitions.png",
    ASSETS_DIR / "experiments" / "exp06_baseline_tau_sweep.png",
    ASSETS_DIR / "experiments" / "exp06_baseline_scheme_comparison.png",
    ASSETS_DIR / "experiments" / "exp07_clock_desync_waveforms.png",
    ASSETS_DIR / "experiments" / "exp07_clock_ppm_sweep.png",
    ASSETS_DIR / "experiments" / "exp08_8b6t_disparity.png",
    ASSETS_DIR / "experiments" / "exp09_performance.png",
    ASSETS_DIR / "screenshots" / "dashboard_tab1_waveform.png",
    ASSETS_DIR / "screenshots" / "dashboard_tab2_spectrum.png",
]


def _check_overwrite(path: Path, force: bool) -> bool:
    """Return True if writing is allowed under the overwrite policy."""
    if path.exists() and not force:
        print(f"[SKIP] {path.relative_to(ROOT)} exists (pass --force to overwrite).")
        return False
    return True


def _set_run_font(
    run: Any,
    font_name: str = "Times New Roman",
    size_pt: float | None = None,
    bold: bool | None = None,
    italic: bool | None = None,
    color_hex: str | None = None,
) -> None:
    """Configure font name (including East Asian / CS) and formatting on a docx run."""
    run.font.name = font_name
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), font_name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_hex is not None:
        run.font.color.rgb = RGBColor.from_string(color_hex)


def _set_style_font(style: Any, font_name: str = "Times New Roman") -> None:
    """Ensure style rFonts uses Times New Roman across ASCII, HAnsi, CS, and EastAsia."""
    style.font.name = font_name
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), font_name)


def _add_field_to_paragraph(paragraph: Any, field_instr: str, placeholder_text: str = "") -> None:
    """Insert a Word complex field (e.g., PAGE, NUMPAGES, TOC) into a paragraph."""
    run_begin = paragraph.add_run()
    _set_run_font(run_begin, size_pt=12)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    fld_begin.set(qn("w:dirty"), "true")
    run_begin._r.append(fld_begin)

    run_instr = paragraph.add_run()
    _set_run_font(run_instr, size_pt=12)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_instr} "
    run_instr._r.append(instr)

    run_sep = paragraph.add_run()
    _set_run_font(run_sep, size_pt=12)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    if placeholder_text:
        run_ph = paragraph.add_run(placeholder_text)
        _set_run_font(run_ph, size_pt=12, italic=True, color_hex=HEX_MUTED)

    run_end = paragraph.add_run()
    _set_run_font(run_end, size_pt=12)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def _configure_a4_section(section: Any) -> None:
    """Apply standard Vietnamese engineering report A4 page geometry."""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.0)


def _add_header_footer(section: Any, header_text: str) -> None:
    """Configure professional header and automatic page numbering footer."""
    section.different_first_page_header_footer = False

    hdr = section.header
    hdr.is_linked_to_previous = False
    hp = hdr.paragraphs[0]
    hp.text = ""
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run(header_text)
    _set_run_font(hrun, size_pt=10, italic=True, color_hex=HEX_MUTED)
    pPr = hp._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="4" w:color="{HEX_BORDER}"/></w:pBdr>'
    )
    pPr.append(pBdr)

    ftr = section.footer
    ftr.is_linked_to_previous = False
    fp = ftr.paragraphs[0]
    fp.text = ""
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run("Trang ")
    _set_run_font(r1, size_pt=11, color_hex=HEX_SLATE)
    _add_field_to_paragraph(fp, "PAGE")
    r2 = fp.add_run(" / ")
    _set_run_font(r2, size_pt=11, color_hex=HEX_SLATE)
    _add_field_to_paragraph(fp, "NUMPAGES")


def build_reference_docx(output_path: Path, header_text: str) -> None:
    """Create a Pandoc-compatible reference.docx with formal academic Word styles."""
    doc = Document()
    _configure_a4_section(doc.sections[0])
    _add_header_footer(doc.sections[0], header_text)

    # Normal / Body Text
    normal = doc.styles["Normal"]
    _set_style_font(normal, "Times New Roman")
    normal.font.size = Pt(13)
    normal.font.color.rgb = RGBColor.from_string("000000")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.widow_control = True

    for extra_body in ("Body Text", "First Paragraph", "Compact"):
        if extra_body not in doc.styles:
            st = doc.styles.add_style(extra_body, 1)
            st.base_style = normal
        else:
            st = doc.styles[extra_body]
        _set_style_font(st, "Times New Roman")
        st.font.size = Pt(13)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        st.paragraph_format.widow_control = True

    # Heading 1 (Chapters)
    h1 = doc.styles["Heading 1"]
    _set_style_font(h1, "Times New Roman")
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.all_caps = True
    h1.font.color.rgb = RGBColor.from_string(HEX_NAVY)
    h1.paragraph_format.page_break_before = True
    h1.paragraph_format.keep_with_next = True
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.line_spacing = 1.25
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Heading 2 (Sections)
    h2 = doc.styles["Heading 2"]
    _set_style_font(h2, "Times New Roman")
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor.from_string(HEX_NAVY)
    h2.paragraph_format.keep_with_next = True
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.line_spacing = 1.25
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Heading 3 (Subsections)
    h3 = doc.styles["Heading 3"]
    _set_style_font(h3, "Times New Roman")
    h3.font.size = Pt(13)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor.from_string(HEX_SLATE)
    h3.paragraph_format.keep_with_next = True
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.25
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Captions (Pandoc uses Image Caption, Table Caption, Captioned Figure)
    for cap_name in ("Caption", "Image Caption", "Table Caption"):
        if cap_name not in doc.styles:
            cst = doc.styles.add_style(cap_name, 1)
        else:
            cst = doc.styles[cap_name]
        _set_style_font(cst, "Times New Roman")
        cst.font.size = Pt(12)
        cst.font.italic = True
        cst.font.color.rgb = RGBColor.from_string(HEX_SLATE)
        cst.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cst.paragraph_format.space_before = Pt(4)
        cst.paragraph_format.space_after = Pt(10)
        cst.paragraph_format.line_spacing = 1.15
        cst.paragraph_format.keep_with_next = cap_name == "Table Caption"

    if "Captioned Figure" not in doc.styles:
        cf = doc.styles.add_style("Captioned Figure", 1)
    else:
        cf = doc.styles["Captioned Figure"]
    cf.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cf.paragraph_format.keep_with_next = True
    cf.paragraph_format.space_before = Pt(8)
    cf.paragraph_format.space_after = Pt(2)

    # Inline & block code styles
    if "Verbatim Char" not in doc.styles:
        vc = doc.styles.add_style("Verbatim Char", 2)  # character style
    else:
        vc = doc.styles["Verbatim Char"]
    _set_style_font(vc, "Consolas")
    vc.font.size = Pt(11)
    vc.font.color.rgb = RGBColor.from_string("1E293B")

    if "Source Code" not in doc.styles:
        sc = doc.styles.add_style("Source Code", 1)
    else:
        sc = doc.styles["Source Code"]
    _set_style_font(sc, "Consolas")
    sc.font.size = Pt(10.5)
    sc.paragraph_format.line_spacing = 1.15
    sc.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))


def _style_word_tables(doc: Document) -> None:
    """Format all Word tables for A4 fit, borders, repeating headers, and clean typography."""
    printable_w_cm = 15.5
    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        tblPr = table._tbl.tblPr
        # Set table width to 100% of printable area
        for old_w in tblPr.findall(qn("w:tblW")):
            tblPr.remove(old_w)
        tblW = OxmlElement("w:tblW")
        tblW.set(qn("w:w"), str(int(printable_w_cm * 567)))
        tblW.set(qn("w:type"), "dxa")
        tblPr.append(tblW)

        # Clean thin grid borders
        for old_b in tblPr.findall(qn("w:tblBorders")):
            tblPr.remove(old_b)
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{HEX_NAVY}"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{HEX_NAVY}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f"</w:tblBorders>"
        )
        tblPr.append(borders)

        # Cell margins (padding)
        for old_m in tblPr.findall(qn("w:tblCellMar")):
            tblPr.remove(old_m)
        cell_mar = parse_xml(
            f'<w:tblCellMar {nsdecls("w")}>'
            '<w:top w:w="70" w:type="dxa"/>'
            '<w:bottom w:w="70" w:type="dxa"/>'
            '<w:left w:w="100" w:type="dxa"/>'
            '<w:right w:w="100" w:type="dxa"/>'
            "</w:tblCellMar>"
        )
        tblPr.append(cell_mar)

        n_cols = len(table.columns)
        cell_font_pt = 10.5 if n_cols >= 7 else 11.5

        for r_idx, row in enumerate(table.rows):
            trPr = row._tr.get_or_add_trPr()
            # Prevent row splitting across pages
            if trPr.find(qn("w:cantSplit")) is None:
                trPr.append(OxmlElement("w:cantSplit"))
            # Repeat header row across pages
            if r_idx == 0 and trPr.find(qn("w:tblHeader")) is None:
                trPr.append(OxmlElement("w:tblHeader"))

            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                tcPr = cell._tc.get_or_add_tcPr()
                for old_shd in tcPr.findall(qn("w:shd")):
                    tcPr.remove(old_shd)
                if r_idx == 0:
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{HEX_TBL_HDR}"/>'))
                elif r_idx % 2 == 0:
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{HEX_ROW_ALT}"/>'))

                for p in cell.paragraphs:
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    if r_idx == 0:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        _set_run_font(
                            run,
                            font_name="Times New Roman",
                            size_pt=cell_font_pt,
                            bold=(True if r_idx == 0 else None),
                            color_hex=(HEX_NAVY if r_idx == 0 else None),
                        )


def _constrain_word_images(doc: Document, max_w_cm: float = 14.8, max_h_cm: float = 17.5) -> None:
    """Constrain all inline drawings within A4 bounds preserving exact aspect ratio."""
    emu_per_cm = 360000
    max_w_emu = int(max_w_cm * emu_per_cm)
    max_h_emu = int(max_h_cm * emu_per_cm)

    for shape in doc.inline_shapes:
        w = shape.width
        h = shape.height
        if w <= 0 or h <= 0:
            continue
        scale = min(max_w_emu / w, max_h_emu / h, 1.0)
        # Also upscale tiny diagrams gently if needed, otherwise fit cleanly
        if w < int(12.0 * emu_per_cm) and h < int(14.0 * emu_per_cm):
            scale = min(max_w_emu / w, max_h_emu / h)
        shape.width = int(w * scale)
        shape.height = int(h * scale)

    # Ensure every paragraph containing a drawing is centered and keeps with caption
    for p in doc.paragraphs:
        if p._p.findall(".//" + qn("w:drawing")):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)


def _enable_update_fields_on_open(doc: Document) -> None:
    """Mark Word settings.xml so Word prompts/updates TOC, LOF, LOT fields on open."""
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def _prepend_cover_page(doc: Document) -> None:
    """Insert a formal engineering cover page with explicit editable placeholders."""
    body = doc.element.body
    first_elem = body[0]

    # Build a temporary document to create clean cover elements, then move XML nodes
    tmp = Document()
    _configure_a4_section(tmp.sections[0])

    # Single-cell bordered frame table for classic Vietnamese thesis cover look
    frame = tmp.add_table(rows=1, cols=1)
    frame.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = frame.cell(0, 0)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP

    tblPr = frame._tbl.tblPr
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(15.5 * 567)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="double" w:sz="12" w:space="0" w:color="{HEX_NAVY}"/>'
            f'<w:bottom w:val="double" w:sz="12" w:space="0" w:color="{HEX_NAVY}"/>'
            f'<w:left w:val="double" w:sz="12" w:space="0" w:color="{HEX_NAVY}"/>'
            f'<w:right w:val="double" w:sz="12" w:space="0" w:color="{HEX_NAVY}"/>'
            f"</w:tblBorders>"
        )
    )
    tblPr.append(
        parse_xml(
            f'<w:tblCellMar {nsdecls("w")}>'
            '<w:top w:w="360" w:type="dxa"/>'
            '<w:bottom w:w="360" w:type="dxa"/>'
            '<w:left w:w="360" w:type="dxa"/>'
            '<w:right w:w="360" w:type="dxa"/>'
            "</w:tblCellMar>"
        )
    )
    trPr = frame.rows[0]._tr.get_or_add_trPr()
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), str(int(24.8 * 567)))
    trHeight.set(qn("w:hRule"), "atLeast")
    trPr.append(trHeight)

    def _add_cover_line(
        text: str,
        size: float = 13,
        bold: bool = False,
        italic: bool = False,
        color: str = "000000",
        align: Any = WD_ALIGN_PARAGRAPH.CENTER,
        before: float = 0,
        after: float = 6,
    ) -> Any:
        p = cell.paragraphs[0] if (len(cell.paragraphs) == 1 and not cell.paragraphs[0].text) else cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.35
        r = p.add_run(text)
        _set_run_font(r, size_pt=size, bold=bold, italic=italic, color_hex=color)
        return p

    _add_cover_line("[TÊN TRƯỜNG ĐẠI HỌC]", size=14, bold=True, color=HEX_NAVY, before=6, after=4)
    _add_cover_line("[TÊN KHOA / BỘ MÔN]", size=13, bold=True, color=HEX_SLATE, after=2)
    _add_cover_line("───────────────", size=12, color=HEX_BLUE, after=36)

    _add_cover_line("BÁO CÁO ĐỒ ÁN KỸ THUẬT", size=16, bold=True, color=HEX_BLUE, before=12, after=20)
    _add_cover_line(
        "XÂY DỰNG HỆ THỐNG MÔ PHỎNG MÃ HÓA ĐƯỜNG TRUYỀN SỐ\nVÀ TRỰC QUAN HÓA TÍN HIỆU",
        size=18,
        bold=True,
        color=HEX_NAVY,
        before=6,
        after=12,
    )
    _add_cover_line(
        "Digital Line Coding & Signal Visualizer",
        size=15,
        bold=False,
        italic=True,
        color=HEX_SLATE,
        before=0,
        after=48,
    )

    # Student / Supervisor metadata block (aligned neatly inside cover)
    info_lines = [
        ("Sinh viên thực hiện:", "[HỌ VÀ TÊN SINH VIÊN]"),
        ("Mã số sinh viên:", "[MÃ SỐ SINH VIÊN]"),
        ("Lớp:", "[LỚP]"),
        ("Giảng viên hướng dẫn:", "[HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN]"),
        ("Phiên bản phần mềm:", "v1.0.0 (Python 3.12 / NumPy / Matplotlib / Streamlit)"),
    ]
    for label, value in info_lines:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(1.4)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.35
        r_lbl = p.add_run(f"{label:<24} ")
        _set_run_font(r_lbl, size_pt=13, bold=True, color_hex=HEX_NAVY)
        r_val = p.add_run(value)
        _set_run_font(r_val, size_pt=13, bold=False, color_hex="000000")

    _add_cover_line("", size=13, before=64, after=0)
    _add_cover_line("[ĐỊA ĐIỂM — NĂM HỌC / THÁNG NĂM NỘP]", size=13, bold=True, color=HEX_NAVY, before=24, after=6)

    # Section break paragraph after cover page so cover has no header/footer
    p_brk = tmp.add_paragraph()
    p_brk.paragraph_format.space_before = Pt(0)
    p_brk.paragraph_format.space_after = Pt(0)
    pPr = p_brk._p.get_or_add_pPr()
    sectPr = parse_xml(
        f'<w:sectPr {nsdecls("w")}>'
        '<w:type w:val="nextPage"/>'
        '<w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1984" w:header="567" w:footer="567" w:gutter="0"/>'
        "</w:sectPr>"
    )
    pPr.append(sectPr)

    # Insert cover table and section break before original first element
    first_elem.addprevious(frame._tbl)
    first_elem.addprevious(p_brk._p)

    # Ensure section 1 (body) restarts page numbering at 1
    body_sectPr = doc.sections[-1]._sectPr
    for old_pg in body_sectPr.findall(qn("w:pgNumType")):
        body_sectPr.remove(old_pg)
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), "1")
    body_sectPr.append(pg_num)


def _insert_front_matter_lists(doc: Document) -> None:
    """Replace [[FRONT_MATTER_LISTS]] marker with Word TOC, List of Figures, and List of Tables."""
    target_p = None
    for p in doc.paragraphs:
        if p.text.strip() == "[[FRONT_MATTER_LISTS]]":
            target_p = p
            break
    if target_p is None:
        return

    lists_spec = [
        ("MỤC LỤC", 'TOC \\o "1-3" \\h \\z \\u', "Nhấp chuột phải -> Update Field trong Microsoft Word để cập nhật Mục lục."),
        (
            "DANH MỤC HÌNH ẢNH",
            'TOC \\h \\z \\t "Image Caption,1"',
            "Nhấp chuột phải -> Update Field trong Microsoft Word để cập nhật Danh mục hình ảnh.",
        ),
        (
            "DANH MỤC BẢNG BIỂU",
            'TOC \\h \\z \\t "Table Caption,1"',
            "Nhấp chuột phải -> Update Field trong Microsoft Word để cập nhật Danh mục bảng biểu.",
        ),
    ]

    for title, instr, hint in lists_spec:
        hp = target_p.insert_paragraph_before(title, style="Heading 1")
        hp.paragraph_format.page_break_before = True
        fp = target_p.insert_paragraph_before("")
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp.paragraph_format.line_spacing = 1.25
        _add_field_to_paragraph(fp, instr, hint)

    # Remove placeholder paragraph
    target_p._element.getparent().remove(target_p._element)


def _run_pandoc(md_path: Path, ref_docx: Path, out_docx: Path) -> None:
    """Convert Markdown to DOCX via Pandoc with native OMML math support."""
    pandoc = shutil.which("pandoc")
    if not pandoc:
        raise RuntimeError("Pandoc not found on PATH. Install Pandoc >= 3.0.")

    resource_paths = os.pathsep.join(
        [
            str(md_path.parent),
            str(DELIV_DIR),
            str(DOCS_DIR),
            str(ROOT),
        ]
    )
    cmd = [
        pandoc,
        str(md_path),
        "--from=markdown+tex_math_dollars+pipe_tables+table_captions+implicit_figures",
        "--to=docx",
        f"--reference-doc={ref_docx}",
        f"--resource-path={resource_paths}",
        "-o",
        str(out_docx),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Pandoc failed ({res.returncode}):\n{res.stderr}")
    if res.stderr.strip():
        print(f"[PANDOC WARN] {md_path.name}: {res.stderr.strip()}")


import os  # noqa: E402


def export_word_report(force: bool) -> Path:
    """Generate deliverables/BAO_CAO_DO_AN.docx from REPORT_FINAL.md."""
    out_docx = DELIV_DIR / "BAO_CAO_DO_AN.docx"
    if not _check_overwrite(out_docx, force):
        return out_docx

    ref_docx = TEMPLATES_DIR / "reference.docx"
    build_reference_docx(ref_docx, "Digital Line Coding & Signal Visualizer — Báo cáo Đồ án")

    report_md = SOURCE_DIR / "REPORT_FINAL.md"
    if not report_md.exists():
        raise FileNotFoundError(f"Missing synthesized report source: {report_md}")

    _run_pandoc(report_md, ref_docx, out_docx)

    doc = Document(str(out_docx))
    _insert_front_matter_lists(doc)
    _style_word_tables(doc)
    _constrain_word_images(doc, max_w_cm=14.8, max_h_cm=17.5)
    _prepend_cover_page(doc)
    doc.save(str(out_docx))
    print(f"[OK] Generated {out_docx.relative_to(ROOT)} ({out_docx.stat().st_size // 1024} KB)")
    return out_docx


def export_defense_qa_docx(force: bool) -> Path:
    """Generate deliverables/CAU_HOI_PHAN_BIEN.docx preserving all 38 verified Q&As in 7 topics."""
    out_docx = DELIV_DIR / "CAU_HOI_PHAN_BIEN.docx"
    if not _check_overwrite(out_docx, force):
        return out_docx

    qa_src = DOCS_DIR / "DEFENSE_QA.md"
    raw = qa_src.read_text(encoding="utf-8")

    # Parse all 38 questions: **Câu N. ...** followed by answer paragraph(s)
    pattern = re.compile(r"\*\*Câu\s+(\d+)\.\s*(.*?)\*\*\s*\n(.*?)(?=\n\*\*Câu\s+\d+\.|\n---|\n##\s+|\Z)", re.S)
    qa_map: dict[int, tuple[str, str]] = {}
    for m in pattern.finditer(raw):
        qnum = int(m.group(1))
        qtext = m.group(2).strip()
        atext = m.group(3).strip()
        qa_map[qnum] = (qtext, atext)

    if len(qa_map) != 38:
        raise RuntimeError(f"Expected 38 defense questions in DEFENSE_QA.md, parsed {len(qa_map)}")

    topics = [
        ("Chủ đề 1. Nền tảng khoa học và lựa chọn công nghệ", [1, 2, 3, 4, 5]),
        ("Chủ đề 2. Mã hóa đường truyền và bảng mã 8B6T", [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]),
        ("Chủ đề 3. Phân tích phổ FFT, Periodogram PSD và thành phần DC", [17, 18, 19, 20, 21, 22, 23, 24, 25]),
        ("Chủ đề 4. Mô phỏng suy giảm kênh truyền (RC Baseline & Clock Desync)", [26, 27, 28, 29, 30, 31]),
        ("Chủ đề 5. Kiến trúc phần mềm và thiết kế giao diện", [32, 33, 34, 35]),
        ("Chủ đề 6. Kiểm thử hồi quy và đánh giá hiệu năng", [36]),
        ("Chủ đề 7. Giới hạn thực tế và hướng phát triển", [37, 38]),
    ]

    md_lines = [
        "# BỘ 38 CÂU HỎI VÀ TRẢ LỜI PHẢN BIỆN ĐỒ ÁN",
        "",
        "**Đề tài:** Xây dựng hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu (*Digital Line Coding & Signal Visualizer*, `v1.0.0`).",
        "",
        "Tài liệu này tổng hợp đầy đủ **38 câu hỏi phản biện học thuật và kỹ thuật** đã được kiểm chứng từ `docs/DEFENSE_QA.md`, sắp xếp thành 7 nhóm chủ đề trọng tâm nhằm phục vụ công tác chuẩn bị bảo vệ đồ án trước hội đồng.",
        "",
    ]

    for topic_title, qnums in topics:
        md_lines.append(f"## {topic_title}")
        md_lines.append("")
        for qn_i in qnums:
            qt, at = qa_map[qn_i]
            md_lines.append(f"### Câu {qn_i}. {qt}")
            md_lines.append("")
            md_lines.append(f"**Trả lời:** {at}")
            md_lines.append("")

    tmp_md = SOURCE_DIR / "_CAU_HOI_PHAN_BIEN_SRC.md"
    tmp_md.write_text("\n".join(md_lines), encoding="utf-8")

    ref_docx = TEMPLATES_DIR / "reference_support.docx"
    build_reference_docx(ref_docx, "Digital Line Coding & Signal Visualizer — Câu hỏi phản biện")
    # For supporting docs, don't force page break before every H1/H2
    dref = Document(str(ref_docx))
    dref.styles["Heading 1"].paragraph_format.page_break_before = False
    dref.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    dref.styles["Heading 3"].font.color.rgb = RGBColor.from_string(HEX_BLUE)
    dref.save(str(ref_docx))

    _run_pandoc(tmp_md, ref_docx, out_docx)
    doc = Document(str(out_docx))
    _style_word_tables(doc)
    _enable_update_fields_on_open(doc)
    doc.save(str(out_docx))
    print(f"[OK] Generated {out_docx.relative_to(ROOT)} ({out_docx.stat().st_size // 1024} KB)")
    return out_docx


# ---------------------------------------------------------------------------
# Slide data (shared by PPTX generator & KICH_BAN_THUYET_TRINH.docx for 100% consistency)
# ---------------------------------------------------------------------------

SLIDE_SCRIPTS: list[dict[str, Any]] = [
    {
        "num": 1,
        "title": "Trang bìa",
        "duration_min": 0.5,
        "demo_params": "Chạy sẵn terminal tại thư mục gốc dự án (`run.bat` hoặc `streamlit run app.py`).",
        "expected": "Hiển thị trang bìa đồ án, giới thiệu đề tài và cấu trúc trình bày 14 phút.",
        "notes": (
            "Xin chào quý thầy cô trong hội đồng. Em xin trình bày đồ án 'Xây dựng hệ thống mô phỏng mã hóa "
            "đường truyền số và trực quan hóa tín hiệu — Digital Line Coding & Signal Visualizer' phiên bản 1.0.0. "
            "Phần trình bày và trình diễn trực tiếp kéo dài khoảng 14 phút, gồm 6 phần chính từ đặt vấn đề, cơ sở lý thuyết, "
            "kiến trúc phần mềm, kết quả thực nghiệm đến trình diễn trực tiếp trên dashboard."
        ),
        "transition": "Trước hết, em xin trình bày lý do chọn đề tài và bài toán đặt ra.",
    },
    {
        "num": 2,
        "title": "Lý do chọn đề tài",
        "duration_min": 0.5,
        "demo_params": "Không thao tác demo.",
        "expected": "Nêu rõ khoảng trống giữa hình vẽ tĩnh giáo trình và các mô phỏng trực tuyến thiếu chuẩn xác.",
        "notes": (
            "Mã hóa đường truyền số là kiến thức nền tảng của môn Truyền số liệu và Xử lý tín hiệu số. "
            "Tuy nhiên, hình vẽ tĩnh trong giáo trình chỉ thể hiện vài bit mẫu, khó giúp người học kiểm chứng định lượng "
            "phổ FFT/PSD hay hiện tượng trôi đường nền và trượt xung nhịp. Nhiều công cụ trực tuyến đơn giản lại chuẩn hóa sai "
            "phổ một phía, tự động khử DC trong PSD hoặc giả lập sai bảng mã 8B6T. Từ đó đặt ra nhu cầu xây dựng một công cụ "
            "mô phỏng vừa trực quan tương tác, vừa chặt chẽ toán học và tái lập được kết quả."
        ),
        "transition": "Từ động cơ đó, đồ án xác định bốn mục tiêu và phạm vi nghiên cứu rõ ràng ở slide tiếp theo.",
    },
    {
        "num": 3,
        "title": "Mục tiêu và phạm vi nghiên cứu",
        "duration_min": 0.5,
        "demo_params": "Không thao tác demo.",
        "expected": "Khẳng định hoàn thành 18/18 FR, 207 ca kiểm thử và công khai phạm vi giáo dục.",
        "notes": (
            "Đồ án đặt bốn mục tiêu: hệ thống hóa cơ sở toán học của 7 mã đường truyền; thiết kế kiến trúc phân tầng với lõi "
            "thuần NumPy tách rời giao diện; triển khai đủ 18 yêu cầu chức năng từ FR-01 đến FR-18 với bảng mã 8B6T chuẩn "
            "IEEE 802.3; và xây dựng 10 thực nghiệm tái lập cùng 207 ca kiểm thử tự động. Hệ thống chạy hoàn toàn ngoại tuyến "
            "và công khai rõ phạm vi giáo dục, không tuyên bố mô phỏng tầng vật lý 100BASE-T4 3 đôi dây hay mạch PLL/CDR."
        ),
        "transition": "Tiếp theo, em xin tóm lược cơ sở lý thuyết cốt lõi của hệ thống.",
    },
    {
        "num": 4,
        "title": "Cơ sở lý thuyết mã hóa đường truyền",
        "duration_min": 0.75,
        "demo_params": "Không thao tác demo.",
        "expected": "Làm rõ quan hệ Rs = (l/g)Rb, lý do SPB chia hết cho 6 và 4 tiêu chí đánh đổi.",
        "notes": (
            "Khi một mã nhóm g bit thành l khoảng mức điện áp, tốc độ ký hiệu là Rs = (l/g)Rb và số mẫu trên mỗi ký hiệu là "
            "Nsps = SPB * g / l. Hệ thống quy định SPB thuộc tập {24, 60, 120} chia hết cho 6 để Nsps luôn là số nguyên chính xác "
            "cho cả Manchester (tỷ lệ 1/2), 2B1Q (tỷ lệ 2) và 8B6T (tỷ lệ 4/3). Trong thiết kế mã đường truyền luôn có sự đánh đổi "
            "giữa cân bằng DC, mật độ chuyển mức, hiệu quả băng thông và yêu cầu SNR."
        ),
        "transition": "Để hiện thực hóa các mô hình toán học này một cách sạch và dễ kiểm chứng, hệ thống áp dụng kiến trúc phân tầng sau.",
    },
    {
        "num": 5,
        "title": "Kiến trúc tổng thể hệ thống",
        "duration_min": 0.75,
        "demo_params": "Không thao tác demo.",
        "expected": "Trình bày sơ đồ kiến trúc phân tầng 1 chiều từ app.py -> ui.py -> lõi thuần NumPy.",
        "notes": (
            "Sơ đồ kiến trúc minh họa cấu trúc phân tầng một chiều: app.py chỉ khởi chạy ui.py, còn toàn bộ 6 module lõi "
            "(models, bitstream, encoders, waveform, spectrum, channel) chỉ phụ thuộc duy nhất NumPy, hoàn toàn không import "
            "Streamlit hay Matplotlib pyplot. Mọi đối tượng kết quả là frozen dataclass kèm mảng NumPy chỉ đọc, kiểm soát trần "
            "600,000 mẫu trước khi cấp phát và luôn đóng Figure trong khối try...finally."
        ),
        "transition": "Kế tiếp là ngăn xếp công nghệ và phân chia trách nhiệm các module phần mềm.",
    },
    {
        "num": 6,
        "title": "Công nghệ sử dụng và cấu trúc phần mềm",
        "duration_min": 0.75,
        "demo_params": "Không thao tác demo.",
        "expected": "Nhấn mạnh Python 3.12, NumPy 2.5.5, khóa phiên bản requirements-lock.txt và vai trò oracle của SciPy.",
        "notes": (
            "Phần mềm phát hành phiên bản 1.0.0 trên Python 3.12.10 với tập thư viện runtime tối giản gồm NumPy 2.5.5, "
            "Matplotlib 3.11.2, Pandas 2.3.3 và Streamlit 1.68.0. Đáng chú ý, SciPy không được import trong mã sản phẩm mà "
            "chỉ dùng trong bộ kiểm thử như một chuẩn đối chiếu độc lập cho Periodogram PSD. Bảng mã 8B6T được đóng gói "
            "bên trong package và nạp bằng importlib.resources nên chạy độc lập với thư mục làm việc."
        ),
        "transition": "Sau đây là nguyên lý và quy ước toán học của bảy phương pháp mã hóa đã triển khai.",
    },
    {
        "num": 7,
        "title": "Nguyên lý bảy phương pháp mã hóa",
        "duration_min": 1.0,
        "demo_params": "Chuẩn bị chuỗi mặc định `10110010` trên Tab 1 khi chuyển sang demo.",
        "expected": "Trình bày rõ tập mức, tỷ số Rs/Rb, trạng thái khởi tạo và quy tắc đệm phải không cắt bỏ dữ liệu.",
        "notes": (
            "Bảng tổng hợp đầy đủ quy ước của cả 7 mã: NRZ-L, NRZ-I, Manchester theo chuẩn IEEE 802.3, Differential Manchester, "
            "2B1Q mã Gray 4 mức, 8B6T dùng bảng chuẩn 256 mục và MLT-3 chu trình 4 trạng thái. Tất cả đều được vector hóa bằng "
            "NumPy với độ phức tạp tuyến tính O(Kp), kể cả các mã có trạng thái thông qua tổng tích lũy cumsum và phép toán bit. "
            "Với 2B1Q và 8B6T, hệ thống đệm phải bit 0 và công bố rõ vùng đệm thay vì âm thầm cắt bỏ bit đầu vào."
        ),
        "transition": "Hãy quan sát kết quả mô phỏng dạng sóng miền thời gian của 7 mã này trong thực nghiệm EXP-01.",
    },
    {
        "num": 8,
        "title": "Kết quả mô phỏng dạng sóng",
        "duration_min": 1.0,
        "demo_params": "EXP-01: chuỗi 16 bit `1011001001101001`, Rb = 1000 bit/s, A = 1.0 V, SPB = 60, N = 960 mẫu.",
        "expected": "Manchester 2000 baud (1.31–1.50 chuyển/bit), 2B1Q 500 baud (P = 6.0 V²), 8B6T 750 baud (DC dư +0.083 V do kết thúc D=1).",
        "notes": (
            "Trên cùng chuỗi 16 bit dài 16 mili-giây, đồ thị dạng sóng bậc thang cho thấy rõ sự khác biệt về nhịp chuyển mức "
            "và biên độ. Manchester và Differential Manchester đạt 2000 baud với mật độ chuyển mức cao nhất. 2B1Q giảm tốc độ "
            "ký hiệu còn 500 baud nhưng công suất đo lên tới 6 V² do dùng mức ±3 V. Một chi tiết khoa học quan trọng là trên "
            "chuỗi ngắn 16 bit này, 8B6T kết thúc ở disparity D = 1 nên vẫn còn trung bình DC dư +0.083 V."
        ),
        "transition": "Chuyển sang miền tần số, ta phân tích phổ biên độ FFT một phía trên cùng bản ghi này.",
    },
    {
        "num": 9,
        "title": "Phân tích phổ FFT",
        "duration_min": 0.75,
        "demo_params": "EXP-02: chuỗi 16 bit, Fs = 60 kHz, Δf = 62.5 Hz, không cửa sổ, không zero-padding ngầm.",
        "expected": "Bin DC f=0 khớp chính xác |mean_v| (2B1Q = 1.0 V, Manchester = 0.0 V); đỉnh phổ Manchester dịch lên 0.69–0.75 Rb.",
        "notes": (
            "Phổ biên độ một phía tính bằng rfft với hệ số c[k] bằng 1 tại bin DC và bin Nyquist (khi N chẵn), bằng 2 ở các "
            "bin dương ghép cặp. Kết quả thực nghiệm xác nhận biên độ tại f = 0 khớp chính xác giá trị trung bình miền thời gian. "
            "Năng lượng của 2B1Q, 8B6T và MLT-3 tập trung ở dải tần thấp 0.125 đến 0.188 Rb, trong khi nhóm Manchester đẩy đỉnh "
            "phổ lên vùng tần số cao hơn hẳn."
        ),
        "transition": "Để đo băng thông chiếm dụng và kiểm chứng định lý Parseval trên chuỗi dài, ta sang thực nghiệm PSD.",
    },
    {
        "num": 10,
        "title": "Phân tích và so sánh PSD",
        "duration_min": 1.0,
        "demo_params": "EXP-03: chuỗi ngẫu nhiên 4096 bit (seed=42), N = 245,760, Δf = 0.244 Hz, cửa sổ Boxcar & Hann.",
        "expected": "Sai số Parseval <= 4.44e-16 trên 14 tổ hợp; BW90/Rb: 2B1Q (0.421) < MLT-3 (0.496) < NRZ (0.83) < 8B6T (0.976) << Manchester (3.04).",
        "notes": (
            "Trên chuỗi ngẫu nhiên 4096 bit, Periodogram PSD bảo toàn DC của hệ thống đạt sai số Parseval nhỏ hơn hoặc bằng "
            "4.44 nhân 10 mũ trừ 16 cho cả hai cửa sổ boxcar và hann — trong đó cửa sổ hann được kiểm chứng theo đúng công suất "
            "có trọng số cửa sổ. Biểu đồ thanh BW90/Rb cho thấy 2B1Q và MLT-3 nén phổ tốt nhất dưới 0.5 Rb, còn hai mã Manchester "
            "cần băng thông rộng nhất khoảng 3.04 Rb. Em cũng nhấn mạnh đây là Periodogram hữu hạn, không phải ensemble PSD lý thuyết."
        ),
        "transition": "Tiếp theo, ta đối chiếu trực tiếp thành phần DC và mật độ chuyển mức trên chuỗi 256 bit.",
    },
    {
        "num": 11,
        "title": "Thành phần DC và đặc tính chuyển mức",
        "duration_min": 1.0,
        "demo_params": "EXP-04 & EXP-05: 5 mẫu chuỗi 256 bit (all_zeros, all_ones, alternating, long_runs L=16, random), ngưỡng DC = 1%.",
        "expected": "Manchester/Diff 0% DC mọi chuỗi, max hằng <= 1 ms; 8B6T đo 0% trên 4 chuỗi 256b (D=0); 2B1Q 100% DC cả trên 0101.",
        "notes": (
            "Hai biểu đồ đối chiếu thành phần DC và mật độ chuyển mức trên chuỗi 256 bit. Manchester và Differential Manchester "
            "đảm bảo DC bằng 0% tuyệt đối trên mọi chuỗi và giới hạn đoạn phẳng tối đa 1 mili-giây. 8B6T đo được 0.00% trên cả "
            "4 kịch bản 256 bit này vì số khối trọng số dương chẵn nên kết thúc ở D = 0, đồng thời luôn có chuyển mức. "
            "Đáng chú ý, 2B1Q sinh tới 100% công suất DC ngay cả trên chuỗi xen kẽ 0101 vì mỗi cặp 01 đều ánh xạ về -1 V."
        ),
        "transition": "Thành phần DC lớn gây ra trôi đường nền nghiêm trọng thế nào trên kênh ghép tụ? Ta xem kết quả EXP-06.",
    },
    {
        "num": 12,
        "title": "Mô phỏng Baseline Wandering",
        "duration_min": 1.0,
        "demo_params": "EXP-06: 64 bit toàn 1, τ/Tb = 8.0, Rb = 1000 bit/s, A = 1.0 V (mô hình RC bậc nhất nhân quả).",
        "expected": "NRZ-L: b(T) = +0.9997 V, y(T) tụt còn +0.000335 V (khớp e^-8); Manchester max|b|=0.061 V, 8B6T 0.154 V.",
        "notes": (
            "Khi đưa chuỗi 64 bit toàn 1 qua bộ lọc thông cao RC bậc nhất với hằng số thời gian tau bằng 8 Tb, đường nền b(t) "
            "của NRZ-L dâng mũ lên +0.9997 V, kéo tín hiệu thu tụt xuống chỉ còn 0.000335 V — khớp nghiệm giải tích e mũ trừ 8. "
            "Ngược lại, Manchester, MLT-3 và 8B6T giữ độ lệch đường nền nhỏ dưới 0.154 V, bảo toàn tốt biên độ tín hiệu thu. "
            "Về mặt cài đặt, hệ thống dùng kỹ thuật quét khối 256 mẫu O(N) và hàm math.expm1 để giữ độ chính xác số học cao."
        ),
        "transition": "Suy giảm kênh truyền thứ hai là mô phỏng lệch xung nhịp thu vòng hở ở slide tiếp theo.",
    },
    {
        "num": 13,
        "title": "Mô phỏng Clock Desynchronization",
        "duration_min": 1.0,
        "demo_params": "EXP-07: 128 bit NRZ-L (alternating vs all_ones), ppm = ±30,000, pha = 0, nguồn lý tưởng.",
        "expected": "+30,000 ppm: cả hai đều 111 slips, nhưng alternating 69 mismatch (53.91%) còn all_ones 0 mismatch (0.00%); -30,000 ppm có 4 điểm invalid.",
        "notes": (
            "Thí nghiệm lệch xung nhịp vòng hở minh họa sự khác biệt căn bản giữa trượt ô thời gian và sai khác mức quyết định. "
            "Tại +30,000 ppm trên 128 bit NRZ-L, cả chuỗi xen kẽ lẫn chuỗi toàn 1 đều trượt đúng 111 ô, nhưng chuỗi toàn 1 cho "
            "0% mismatch vì mọi ô đều có điện áp +1 V. Tại -30,000 ppm, 4 điểm cuối vượt ngoài cửa sổ quan sát và được đánh dấu "
            "ngoài miền mà không cắt ép. Em nhấn mạnh đây là mô hình vòng hở không PLL, nên mismatch rate không phải BER."
        ),
        "transition": "Tiếp theo là phần kiểm chứng chuyên sâu cho thuật toán 8B6T và quỹ đạo running disparity.",
    },
    {
        "num": 14,
        "title": "Kiểm chứng thuật toán 8B6T",
        "duration_min": 0.75,
        "demo_params": "EXP-08: 4x byte 0x40, chuỗi 9 bit `101100101`, chuỗi ngẫu nhiên 4096 bit (512 octet, seed=42).",
        "expected": "256 mục (134 w=0, 122 w=+1, 378 từ mã phát duy nhất); lặp 0x40 tự đảo cực cho DC=0%; 512 octet giữ D in {0,1}.",
        "notes": (
            "Bảng mã 8B6T 256 mục của dự án được trích xuất và đối chiếu độc lập ba nguồn từ IEEE 802.3 Annex 23A và sách "
            "Gilbert Held với 0 sai khác trên toàn bộ 1,536 ký hiệu tam phân, khóa bằng mã băm SHA-256. Thực nghiệm xác nhận "
            "khi lặp 4 lần byte 0x40 trọng số dương, khối 2 và 4 tự động đảo cực đưa DC về 0%, và trên 512 octet ngẫu nhiên "
            "quỹ đạo running disparity tại mọi biên khối luôn bị chặn tuyệt đối trong {0, 1}."
        ),
        "transition": "Toàn bộ thuật toán này được kiểm chứng tự động và đo hiệu năng ra sao? Ta sang slide tiếp theo.",
    },
    {
        "num": 15,
        "title": "Kiểm thử phần mềm và hiệu năng",
        "duration_min": 0.75,
        "demo_params": "EXP-09 & EXP-10: pytest -q, ruff check, benchmark 480..491,520 mẫu trên 8B6T & NRZ-L.",
        "expected": "207 passed, 0 failed/warnings; 8/8 audit resolved; lõi 120.07 ms @ 491,520 mẫu; Lazy CSV tránh trễ 2.91 s.",
        "notes": (
            "Bộ kiểm thử tự động gồm 207 ca pytest trên 10 tệp đạt 100% không lỗi hay cảnh báo, kết hợp Ruff và pip check sạch. "
            "Tất cả 8 vấn đề kiểm toán độc lập từ AUD-01 đến AUD-08 đã được khắc phục triệt để, tiêu biểu là số học hữu tỷ "
            "Fraction cho xung nhịp và cơ chế Lazy CSV Export. Đo hiệu năng cho thấy lõi tính toán tại tải cực đại 491,520 mẫu "
            "chỉ mất trung vị 120.07 mili-giây, nhanh hơn mục tiêu 2 giây hơn 16 lần."
        ),
        "transition": "Sau đây em xin giới thiệu giao diện thực tế và tiến hành trình diễn trực tiếp trên trình duyệt.",
    },
    {
        "num": 16,
        "title": "Dashboard và trình diễn thực tế",
        "duration_min": 1.0,
        "demo_params": (
            "Demo trực tiếp tại http://127.0.0.1:8501: (1) `10110010` 7 mã & `101100101` 8B6T đệm +7 bit & `0x40 0x40`; "
            "(2) `All Ones 64b` NRZ-L vs Manchester trên Tab 2 & Tab 3 (τ/Tb=8); "
            "(3) `Alternating 128b` vs `All Ones 128b` ở +30,000 ppm trên Tab 4; "
            "(4) Tab 5 so sánh đa mã, bấm `Chuẩn bị tệp CSV` & thử nhập lỗi `10102A`."
        ),
        "expected": "5 tab một hàng mượt mà, không ngoại lệ, xóa trạng thái cũ ngay khi nhập `10102A`.",
        "notes": (
            "Đây là ảnh chụp thực tế giao diện bảng điều khiển tiếng Việt 5 tab, đã được kiểm thử trực tiếp trên trình duyệt "
            "ở cả độ phân giải 1280x800 và 768x900 đạt 10/10 kịch bản. Trong phần demo trực tiếp, em thao tác nhanh 4 tình huống: "
            "chuyển đổi 7 mã và đệm bit 8B6T trên Tab 1; đối chiếu phổ FFT/PSD và trôi nền RC giữa NRZ-L với Manchester trên "
            "Tab 2-3; chứng minh Slips khác Mismatch trên Tab 4; và so sánh đa mã cùng Lazy CSV Export ở Tab 5."
        ),
        "transition": "Sau phần trình diễn trực tiếp, em xin tổng kết kết quả đạt được và các giới hạn phạm vi.",
    },
    {
        "num": 17,
        "title": "Kết quả đạt được và giới hạn phạm vi",
        "duration_min": 0.5,
        "demo_params": "Không thao tác demo.",
        "expected": "Tóm tắt đối chiếu 18/18 FR, v1.0.0 di động và 4 giới hạn khoa học minh bạch.",
        "notes": (
            "Đồ án đã hoàn thiện đầy đủ 18/18 yêu cầu chức năng, đóng gói phiên bản 1.0.0 di động với bộ kịch bản cài đặt "
            "setup.bat, run.bat, test.bat đã kiểm chứng trên môi trường sạch. Đồng thời, báo cáo công khai minh bạch bốn "
            "giới hạn khoa học về Periodogram hữu hạn, 8B6T đơn luồng, bộ lọc RC bậc nhất và lệch xung nhịp vòng hở."
        ),
        "transition": "Cuối cùng, em xin trình bày kết luận và hướng phát triển của đề tài.",
    },
    {
        "num": 18,
        "title": "Kết luận và cảm ơn",
        "duration_min": 0.5,
        "demo_params": "Giữ sẵn ứng dụng chạy nền nếu hội đồng yêu cầu thử nghiệm thêm khi hỏi đáp.",
        "expected": "Kết thúc đúng khung 14 phút, mời hội đồng đặt câu hỏi (sẵn sàng 5 slide backup).",
        "notes": (
            "Hệ thống Digital Line Coding & Signal Visualizer v1.0.0 đã đáp ứng trọn vẹn mục tiêu khoa học và kỹ thuật đề ra, "
            "sẵn sàng phục vụ giảng dạy và tự học. Trong tương lai, hệ thống có thể mở rộng thêm kênh nhiễu AWGN, bộ lọc "
            "raised-cosine kèm biểu đồ mắt, mạch khôi phục xung nhịp vòng kín và bộ giải mã đo BER. Em xin chân thành cảm ơn "
            "quý thầy cô trong hội đồng và sẵn sàng trả lời các câu hỏi phản biện."
        ),
        "transition": "(Chuyển sang phần hỏi đáp — sử dụng Slide Backup 19–23 khi cần minh họa sâu.)",
    },
]


def export_presentation_script_docx(force: bool) -> Path:
    """Generate deliverables/KICH_BAN_THUYET_TRINH.docx aligned 1-to-1 with PPTX and DEMO_SCRIPT.md."""
    out_docx = DELIV_DIR / "KICH_BAN_THUYET_TRINH.docx"
    if not _check_overwrite(out_docx, force):
        return out_docx

    total_min = sum(s["duration_min"] for s in SLIDE_SCRIPTS)
    lines = [
        "# KỊCH BẢN THUYẾT TRÌNH VÀ TRÌNH DIỄN ĐỒ ÁN",
        "",
        "**Đề tài:** Xây dựng hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu (*Digital Line Coding & Signal Visualizer*, `v1.0.0`).",
        "",
        f"**Tổng số slide chính:** `18` slide (+ `5` slide phụ lục phản biện không tính vào thời lượng trình bày).  ",
        f"**Tổng thời lượng dự kiến:** **`{total_min:.1f} phút`** (nằm trong khung mục tiêu `13–15 phút`, đồng bộ 100% với ghi chú người trình bày trong `THUYET_TRINH_DO_AN.pptx` và `docs/DEMO_SCRIPT.md`).",
        "",
        "## 1. Bảng phân bổ thời gian theo 18 slide chính",
        "",
        "| Slide | Nội dung chính | Thời lượng (phút) | Tích lũy (phút) |",
        "|---:|---|---:|---:|",
    ]
    cum = 0.0
    for s in SLIDE_SCRIPTS:
        cum += s["duration_min"]
        lines.append(f"| {s['num']:02d} | {s['title']} | {s['duration_min']:.2f} | {cum:.2f} |")
    lines.append(f"| **Tổng** | **Toàn bộ bài trình bày & trình diễn** | **{total_min:.2f}** | **{total_min:.2f}** |")
    lines.append("")
    lines.append("## 2. Kịch bản chi tiết từng slide và thao tác trình diễn")
    lines.append("")

    for s in SLIDE_SCRIPTS:
        lines.append(f"### Slide {s['num']:02d} — {s['title']} ({s['duration_min']:.2f} phút)")
        lines.append("")
        lines.append(f"- **Lời thuyết minh:** {s['notes']}")
        lines.append(f"- **Tham số / Thao tác trình diễn:** {s['demo_params']}")
        lines.append(f"- **Kết quả quan sát kỳ vọng:** {s['expected']}")
        lines.append(f"- **Câu chuyển tiếp:** {s['transition']}")
        lines.append("")

    lines.append("## 3. Danh mục 5 slide phụ lục phản biện (Backup Slides — Không tính vào thời lượng chính)")
    lines.append("")
    lines.append("- **Backup 1 (Slide 19):** Công thức toán học và chuẩn hóa phổ (FFT, Periodogram PSD, Parseval có trọng số Hann, `math.expm1`).")
    lines.append("- **Backup 2 (Slide 20):** Bảng mã 8B6T đối chiếu 3 nguồn (IEEE 802.3 Annex 23A, SHA-256) và vector hóa Running Disparity.")
    lines.append("- **Backup 3 (Slide 21):** Lấy mẫu xung nhịp bằng số học hữu tỷ chính xác `fractions.Fraction` (khắc phục `AUD-02`).")
    lines.append("- **Backup 4 (Slide 22):** Kiến trúc kiểm thử 207 ca `pytest` và tổng hợp khắc phục `8/8` vấn đề kiểm toán (`AUD-01..AUD-08`).")
    lines.append("- **Backup 5 (Slide 23):** Giới hạn khoa học, khả năng ứng dụng thực tế và lộ trình mở rộng tương lai.")
    lines.append("")

    tmp_md = SOURCE_DIR / "_KICH_BAN_SRC.md"
    tmp_md.write_text("\n".join(lines), encoding="utf-8")

    ref_docx = TEMPLATES_DIR / "reference_script.docx"
    build_reference_docx(ref_docx, "Digital Line Coding & Signal Visualizer — Kịch bản thuyết trình")
    dref = Document(str(ref_docx))
    dref.styles["Heading 1"].paragraph_format.page_break_before = False
    dref.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    dref.styles["Heading 3"].font.color.rgb = RGBColor.from_string(HEX_BLUE)
    dref.save(str(ref_docx))

    _run_pandoc(tmp_md, ref_docx, out_docx)
    doc = Document(str(out_docx))
    _style_word_tables(doc)
    _enable_update_fields_on_open(doc)
    doc.save(str(out_docx))
    print(f"[OK] Generated {out_docx.relative_to(ROOT)} ({out_docx.stat().st_size // 1024} KB)")
    return out_docx


# ---------------------------------------------------------------------------
# PowerPoint Presentation Generator (16:9, 18 Main + 5 Backup = 23 Slides)
# ---------------------------------------------------------------------------


def _ppt_set_bg(slide: Any, rgb: PptxRGB) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = rgb


def _ppt_add_rect(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_rgb: PptxRGB,
    line_rgb: PptxRGB | None = None,
    line_pt: float = 0.75,
    rounded: bool = False,
) -> Any:
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(
        shape_type, PptxInches(left), PptxInches(top), PptxInches(width), PptxInches(height)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    if line_rgb is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_rgb
        shp.line.width = PptxPt(line_pt)
    if rounded and shp.adjustments:
        shp.adjustments[0] = 0.06
    return shp


def _ppt_add_textbox(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str = "",
    font_size: float = 16,
    bold: bool = False,
    italic: bool = False,
    color: PptxRGB = PPT_DARK,
    align: Any = PP_ALIGN.LEFT,
    font_name: str = "Arial",
    valign: Any = MSO_ANCHOR.TOP,
) -> Any:
    tb = slide.shapes.add_textbox(PptxInches(left), PptxInches(top), PptxInches(width), PptxInches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = PptxInches(0.05)
    tf.margin_right = PptxInches(0.05)
    tf.margin_top = PptxInches(0.03)
    tf.margin_bottom = PptxInches(0.03)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = PptxPt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def _ppt_add_bullets(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_size: float = 15.5,
    text_color: PptxRGB = PPT_SLATE,
    lead_color: PptxRGB = PPT_NAVY,
    space_after: float = 8,
) -> Any:
    """Add formatted bullet points where each item is (bold_lead, rest_text)."""
    tb = _ppt_add_textbox(slide, left, top, width, height)
    tf = tb.text_frame
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = PptxPt(space_after)
        p.line_spacing = 1.2
        r_dot = p.add_run()
        r_dot.text = "▪  "
        r_dot.font.name = "Arial"
        r_dot.font.size = PptxPt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = PPT_BLUE
        if lead:
            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = "Arial"
            r_lead.font.size = PptxPt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = lead_color
        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = "Arial"
        r_body.font.size = PptxPt(font_size)
        r_body.font.color.rgb = text_color
    return tb


def _ppt_add_picture_fit(
    slide: Any,
    img_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    add_frame: bool = True,
) -> Any:
    """Embed an image preserving exact aspect ratio, centered inside (left, top, max_w, max_h)."""
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    ratio = w_px / h_px
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        draw_w = max_w
        draw_h = max_w / ratio
    else:
        draw_h = max_h
        draw_w = max_h * ratio
    x = left + (max_w - draw_w) / 2.0
    y = top + (max_h - draw_h) / 2.0
    if add_frame:
        _ppt_add_rect(slide, x - 0.04, y - 0.04, draw_w + 0.08, draw_h + 0.08, PPT_PURE_WHITE, PPT_CARD_BORDER, 0.75)
    return slide.shapes.add_picture(str(img_path), PptxInches(x), PptxInches(y), PptxInches(draw_w), PptxInches(draw_h))


def _ppt_add_header_footer(
    slide: Any,
    title: str,
    subtitle: str,
    slide_num: int,
    total_main: int = 18,
    is_backup: bool = False,
) -> None:
    """Render consistent top bar, title, accent strip, and bottom footer."""
    _ppt_set_bg(slide, PPT_WHITE)
    # Top navy accent line
    _ppt_add_rect(slide, 0, 0, 13.333, 0.12, PPT_TEAL if is_backup else PPT_BLUE)
    # Section badge if backup
    badge_text = f"PHỤ LỤC PHẢN BIỆN {slide_num - total_main}" if is_backup else f"SLIDE {slide_num:02d} / {total_main:02d}"
    badge_bg = PPT_TEAL if is_backup else PPT_NAVY
    b = _ppt_add_rect(slide, 10.65, 0.25, 2.25, 0.34, badge_bg, rounded=True)
    tf = b.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = badge_text
    r.font.name = "Arial"
    r.font.size = PptxPt(10.5)
    r.font.bold = True
    r.font.color.rgb = PPT_PURE_WHITE

    # Title (auto-scale for long Vietnamese headings so it never wraps onto subtitle)
    title_pt = 23.5 if len(title) > 46 else 26
    _ppt_add_textbox(slide, 0.55, 0.22, 10.0, 0.52, title, font_size=title_pt, bold=True, color=PPT_NAVY)
    if subtitle:
        _ppt_add_textbox(slide, 0.55, 0.74, 12.2, 0.34, subtitle, font_size=13.5, italic=False, color=PPT_MUTED)
    # Thin divider
    _ppt_add_rect(slide, 0.55, 1.12, 12.23, 0.02, PPT_CARD_BORDER)

    # Footer
    _ppt_add_rect(slide, 0, 7.12, 13.333, 0.38, PPT_PURE_WHITE, PPT_CARD_BORDER, 0.5)
    _ppt_add_textbox(
        slide,
        0.55,
        7.17,
        9.5,
        0.28,
        "Digital Line Coding & Signal Visualizer (v1.0.0) — Báo cáo Đồ án Kỹ thuật",
        font_size=10.5,
        color=PPT_MUTED,
    )
    _ppt_add_textbox(
        slide,
        11.2,
        7.17,
        1.6,
        0.28,
        f"{slide_num} / 23",
        font_size=10.5,
        bold=True,
        color=PPT_NAVY,
        align=PP_ALIGN.RIGHT,
    )


def _ppt_set_notes(slide: Any, text: str) -> None:
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.text = text


def _ppt_add_table(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_size: float = 12.5,
) -> Any:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(
        n_rows, n_cols, PptxInches(left), PptxInches(top), PptxInches(width), PptxInches(height)
    )
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = PptxInches(cw)

    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = PPT_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name = "Arial"
        r.font.size = PptxPt(font_size)
        r.font.bold = True
        r.font.color.rgb = PPT_PURE_WHITE

    for r_idx, row_vals in enumerate(rows, start=1):
        bg = PPT_PURE_WHITE if r_idx % 2 == 1 else PPT_SOFT_BLUE
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx <= 1 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = "Arial"
            r.font.size = PptxPt(font_size)
            r.font.bold = c_idx == 0
            r.font.color.rgb = PPT_NAVY if c_idx == 0 else PPT_SLATE
    return tbl_shape


def _ppt_add_kpi_card(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    value: str,
    label: str,
    accent: PptxRGB = PPT_BLUE,
) -> None:
    _ppt_add_rect(slide, left, top, width, height, PPT_CARD_BG, PPT_CARD_BORDER, 0.75, rounded=True)
    _ppt_add_rect(slide, left, top, 0.09, height, accent)
    _ppt_add_textbox(slide, left + 0.18, top + 0.10, width - 0.25, 0.45, value, font_size=20, bold=True, color=accent)
    _ppt_add_textbox(slide, left + 0.18, top + 0.56, width - 0.25, height - 0.62, label, font_size=12, color=PPT_SLATE)


def export_pptx(force: bool) -> Path:
    """Generate deliverables/THUYET_TRINH_DO_AN.pptx (16:9, 18 main + 5 backup slides)."""
    out_pptx = DELIV_DIR / "THUYET_TRINH_DO_AN.pptx"
    if not _check_overwrite(out_pptx, force):
        return out_pptx

    prs = Presentation()
    prs.slide_width = PptxInches(13.333)
    prs.slide_height = PptxInches(7.5)
    blank_layout = prs.slide_layouts[6]

    def new_slide() -> Any:
        return prs.slides.add_slide(blank_layout)

    def notes_for(num: int) -> str:
        s = SLIDE_SCRIPTS[num - 1]
        return (
            f"[Slide {num:02d} — Thời lượng: {s['duration_min']:.2f} phút]\n"
            f"Lời thuyết minh: {s['notes']}\n\n"
            f"Thao tác / Tham số: {s['demo_params']}\n"
            f"Chuyển tiếp: {s['transition']}"
        )

    # ------------------------------------------------------------------
    # SLIDE 01 — Cover (Dark Navy)
    # ------------------------------------------------------------------
    s1 = new_slide()
    _ppt_set_bg(s1, PPT_NAVY)
    _ppt_add_rect(s1, 0, 0, 0.35, 7.5, PPT_BLUE)
    _ppt_add_rect(s1, 0.35, 0, 0.10, 7.5, PPT_CYAN)
    _ppt_add_textbox(
        s1, 0.9, 0.55, 11.8, 0.45, "[TÊN TRƯỜNG ĐẠI HỌC]  |  [TÊN KHOA / BỘ MÔN]", font_size=15, bold=True, color=PPT_CYAN
    )
    _ppt_add_rect(s1, 0.9, 1.05, 3.2, 0.05, PPT_TEAL)
    _ppt_add_textbox(s1, 0.9, 1.35, 11.8, 0.45, "BÁO CÁO ĐỒ ÁN KỸ THUẬT", font_size=16, bold=True, color=PPT_TEAL)
    _ppt_add_textbox(
        s1,
        0.9,
        1.85,
        11.8,
        1.65,
        "XÂY DỰNG HỆ THỐNG MÔ PHỎNG\nMÃ HÓA ĐƯỜNG TRUYỀN SỐ VÀ TRỰC QUAN HÓA TÍN HIỆU",
        font_size=33,
        bold=True,
        color=PPT_PURE_WHITE,
    )
    _ppt_add_textbox(
        s1,
        0.9,
        3.55,
        11.8,
        0.55,
        "Digital Line Coding & Signal Visualizer  —  Phiên bản v1.0.0",
        font_size=21,
        italic=True,
        color=PPT_CYAN,
    )
    # Info box
    _ppt_add_rect(s1, 0.9, 4.45, 11.6, 2.25, PPT_NAVY_MID, PPT_BLUE, 1.0, rounded=True)
    _ppt_add_textbox(
        s1,
        1.2,
        4.65,
        11.0,
        1.85,
        "Sinh viên thực hiện:  [HỌ VÀ TÊN SINH VIÊN]   —   MSSV: [MÃ SỐ SINH VIÊN]   —   Lớp: [LỚP]\n"
        "Giảng viên hướng dẫn:  [HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN]\n"
        "Công nghệ:  Python 3.12  •  NumPy  •  Matplotlib  •  Streamlit  (207 Automated Tests Passed)\n"
        "Thời gian bảo vệ:  [NĂM HỌC / NGÀY BẢO VỆ]",
        font_size=15.5,
        color=PPT_WHITE,
    )
    _ppt_set_notes(s1, notes_for(1))

    # ------------------------------------------------------------------
    # SLIDE 02 — Lý do chọn đề tài
    # ------------------------------------------------------------------
    s2 = new_slide()
    _ppt_add_header_footer(s2, "Lý do chọn đề tài", "Khoảng trống giữa giáo trình tĩnh và yêu cầu mô phỏng khoa học", 2)
    # Left card: Vấn đề thực tế
    _ppt_add_rect(slide=s2, left=0.55, top=1.35, width=5.9, height=5.45, fill_rgb=PPT_CARD_BG, line_rgb=PPT_CARD_BORDER, rounded=True)
    _ppt_add_rect(s2, 0.55, 1.35, 5.9, 0.55, PPT_NAVY)
    _ppt_add_textbox(s2, 0.75, 1.44, 5.5, 0.38, "Hạn chế của công cụ hiện có", font_size=18, bold=True, color=PPT_PURE_WHITE)
    _ppt_add_bullets(
        s2,
        0.75,
        2.1,
        5.5,
        4.5,
        [
            ("Hình vẽ tĩnh giáo trình:", "Chỉ minh họa vài bit mẫu, không kiểm chứng được phổ FFT/PSD hay suy giảm kênh trên chuỗi tùy ý."),
            ("Sai lệch chuẩn hóa phổ:", "Nhiều mô phỏng trực tuyến chuẩn hóa sai bin DC/Nyquist hoặc tự khử DC (detrend) khi tính PSD."),
            ("Giả lập 8B6T không chuẩn:", "Thường tự chế quy tắc thay vì dùng bảng mã 256 mục chuẩn IEEE Std 802.3 Annex 23A."),
            ("Thiếu minh bạch khoa học:", "Dễ đánh đồng Periodogram hữu hạn với ensemble PSD hoặc gọi sai lệch xung nhịp vòng hở là BER."),
        ],
        font_size=15.5,
        space_after=12,
    )
    # Right card: Giải pháp đề xuất
    _ppt_add_rect(slide=s2, left=6.85, top=1.35, width=5.93, height=5.45, fill_rgb=PPT_SOFT_BLUE, line_rgb=PPT_BLUE, rounded=True)
    _ppt_add_rect(s2, 6.85, 1.35, 5.93, 0.55, PPT_BLUE)
    _ppt_add_textbox(s2, 7.05, 1.44, 5.5, 0.38, "Giải pháp Digital Line Coding Visualizer", font_size=18, bold=True, color=PPT_PURE_WHITE)
    _ppt_add_bullets(
        s2,
        7.05,
        2.1,
        5.5,
        4.5,
        [
            ("Chuẩn xác toán học:", "7 bộ mã hóa vector hóa thuần NumPy, bảng mã 8B6T kiểm chứng độc lập 3 nguồn, thỏa Parseval <= 4.44e-16."),
            ("Trực quan & tương tác:", "Dashboard Streamlit tiếng Việt 5 tab, chạy hoàn toàn ngoại tuyến, hỗ trợ so sánh đa mã công bằng."),
            ("Mô phỏng kênh tường minh:", "Trôi đường nền RC bậc nhất nhân quả và lệch xung nhịp vòng hở bằng số học hữu tỷ Fraction."),
            ("Kiểm chứng tái lập:", "10 nhóm thực nghiệm tự động, 207 ca kiểm thử hồi quy và 8/8 vấn đề kiểm toán đã xử lý."),
        ],
        font_size=15.5,
        space_after=12,
    )
    _ppt_set_notes(s2, notes_for(2))

    # ------------------------------------------------------------------
    # SLIDE 03 — Mục tiêu và phạm vi nghiên cứu
    # ------------------------------------------------------------------
    s3 = new_slide()
    _ppt_add_header_footer(s3, "Mục tiêu và phạm vi nghiên cứu", "Bốn mục tiêu cốt lõi, miền tham số và ranh giới phạm vi công khai", 3)
    # 4 KPI cards on top
    _ppt_add_kpi_card(s3, 0.55, 1.32, 2.85, 1.15, "7 Mã hóa", "NRZ-L/I, Manchester/Diff, 2B1Q, 8B6T, MLT-3", PPT_BLUE)
    _ppt_add_kpi_card(s3, 3.68, 1.32, 2.85, 1.15, "18 / 18 FR", "Đáp ứng đủ FR-01..FR-18 kể cả So sánh & Xuất", PPT_TEAL)
    _ppt_add_kpi_card(s3, 6.81, 1.32, 2.85, 1.15, "207 Tests PASS", "0 lỗi, 0 xfail, 0 cảnh báo, 8/8 Audit Resolved", PPT_NAVY)
    _ppt_add_kpi_card(s3, 9.94, 1.32, 2.85, 1.15, "10 Thực nghiệm", "12 đồ thị PNG + 9 bảng CSV tái lập tự động", PPT_BLUE)

    # Bottom 2 cards
    _ppt_add_rect(s3, 0.55, 2.7, 6.1, 4.15, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s3, 0.78, 2.85, 5.6, 0.4, "Mục tiêu & Miền tham số hệ thống", font_size=17.5, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s3,
        0.78,
        3.35,
        5.6,
        3.3,
        [
            ("Chuỗi bit đầu vào:", "1 – 4,096 bit (nhập thủ công ASCII hoặc sinh tái lập với seed 0..2³²−1)."),
            ("Tham số tín hiệu:", "Rb ∈ [10, 100,000] bit/s; A ∈ [0.1, 5.0] V; SPB ∈ {24, 60, 120} (trần 600,000 mẫu)."),
            ("Phân tích & Kênh:", "FFT một phía (V), PSD bảo toàn DC (V²/Hz), RC τ/Tb ∈ [0.25, 128], Clock ±50,000 ppm."),
            ("Kiến trúc & Xuất:", "Lõi thuần NumPy bất biến, xuất Lazy CSV và PNG 150 DPI hoàn toàn trên bộ nhớ."),
        ],
        font_size=14.5,
        space_after=9,
    )

    _ppt_add_rect(s3, 6.9, 2.7, 5.88, 4.15, PPT_SOFT_AMBER, PPT_AMBER, rounded=True)
    _ppt_add_textbox(s3, 7.12, 2.85, 5.4, 0.4, "Phạm vi loại trừ (Công khai minh bạch)", font_size=17.5, bold=True, color=PPT_AMBER)
    _ppt_add_bullets(
        s3,
        7.12,
        3.35,
        5.4,
        3.3,
        [
            ("Không phần cứng / mạng thực:", "Ứng dụng mô phỏng giáo dục cục bộ chạy ngoại tuyến sau khi cài đặt."),
            ("Không 100BASE-T4 PHY đầy đủ:", "8B6T chỉ mô phỏng ánh xạ octet đơn luồng, không gồm phân kênh 3 đôi dây xoắn & từ mã điều khiển."),
            ("Không PLL/CDR vòng kín:", "Lệch xung nhịp là thí nghiệm vòng hở; mismatch rate không phải BER đầu-cuối."),
            ("Không AWGN / Equalizer:", "Tập trung vào đặc tính mã hóa, phổ, RC baseline và trượt mẫu xung nhịp."),
        ],
        font_size=14.5,
        space_after=9,
    )
    _ppt_set_notes(s3, notes_for(3))

    # ------------------------------------------------------------------
    # SLIDE 04 — Cơ sở lý thuyết mã hóa đường truyền
    # ------------------------------------------------------------------
    s4 = new_slide()
    _ppt_add_header_footer(s4, "Cơ sở lý thuyết mã hóa đường truyền", "Quan hệ tốc độ ký hiệu, lấy mẫu nguyên và bốn tiêu chí đánh đổi kỹ thuật", 4)
    # Formula banner
    _ppt_add_rect(s4, 0.55, 1.32, 12.23, 1.35, PPT_NAVY, rounded=True)
    _ppt_add_textbox(
        s4,
        0.85,
        1.42,
        11.6,
        0.4,
        "QUAN HỆ THỜI GIAN & LẤY MẪU RỜI RẠC (Nhóm g bit thành l khoảng mức)",
        font_size=13,
        bold=True,
        color=PPT_CYAN,
    )
    _ppt_add_textbox(
        s4,
        0.85,
        1.85,
        11.6,
        0.68,
        "Rs = (l / g) · Rb  (baud)     |     Ts = (g / l) · Tb  (s)     |     Fs = Rb · SPB  (Hz)     |     Nsps = SPB · (g / l)",
        font_size=16.5,
        bold=True,
        color=PPT_PURE_WHITE,
        align=PP_ALIGN.CENTER,
    )

    # 4 Pillars
    pillars = [
        ("1. Cân bằng DC", "Tương thích kênh ghép xoay chiều (tụ/biến áp), hạn chế trôi đường nền.\nTốt nhất: Manchester, Diff. Manchester, 8B6T.", PPT_BLUE),
        ("2. Tự đồng bộ", "Mật độ chuyển mức cao và giới hạn đoạn điện áp phẳng giúp CDR/PLL bám pha.\nTốt nhất: Manchester (≤ 1 Tb), 8B6T.", PPT_TEAL),
        ("3. Hiệu quả băng thông", "Giảm tốc độ baud hoặc tần số cơ bản để tiết kiệm phổ và giảm EMI.\nTốt nhất: 2B1Q (0.5 Rb), MLT-3, 8B6T.", PPT_NAVY),
        ("4. Độ phức tạp & SNR", "Mã nhiều mức (2B1Q: ±A, ±3A) nén phổ tốt nhưng yêu cầu công suất/SNR cao hơn gấp ~5 lần.", PPT_BLUE),
    ]
    for i, (ptitle, pbody, col) in enumerate(pillars):
        px = 0.55 + i * 3.12
        _ppt_add_rect(s4, px, 2.95, 2.92, 2.55, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
        _ppt_add_rect(s4, px, 2.95, 2.92, 0.45, col)
        _ppt_add_textbox(s4, px + 0.12, 3.02, 2.68, 0.35, ptitle, font_size=14.5, bold=True, color=PPT_PURE_WHITE)
        _ppt_add_textbox(s4, px + 0.14, 3.52, 2.64, 1.85, pbody, font_size=13.5, color=PPT_SLATE)

    # Bottom technical note
    _ppt_add_rect(s4, 0.55, 5.72, 12.23, 1.15, PPT_SOFT_BLUE, PPT_BLUE, rounded=True)
    _ppt_add_textbox(
        s4,
        0.8,
        5.84,
        11.7,
        0.92,
        "Tại sao SPB bắt buộc chia hết cho 6 (24, 60, 120)?  Manchester có g/l = 1/2 (cần chia hết cho 2) và 8B6T có g/l = 4/3 (cần chia hết cho 3) → BCNN(2, 3) = 6 đảm bảo Nsps là số nguyên chính xác cho cả 7 mã.\n"
        "Lưu ý mô phỏng hữu hạn: Bản ghi dài N = Kp · SPB mẫu có thời lượng Tobs = N / Fs; cần phân biệt Periodogram hữu hạn với ensemble PSD lý thuyết.",
        font_size=13.5,
        color=PPT_NAVY,
    )
    _ppt_set_notes(s4, notes_for(4))

    # ------------------------------------------------------------------
    # SLIDE 05 — Kiến trúc tổng thể hệ thống
    # ------------------------------------------------------------------
    s5 = new_slide()
    _ppt_add_header_footer(s5, "Kiến trúc tổng thể hệ thống", "Phân tầng một chiều: Lõi tính toán thuần NumPy tách rời hoàn toàn giao diện", 5)
    _ppt_add_picture_fit(s5, DIAGRAMS_DIR / "diag01_architecture.png", 0.55, 1.32, 7.65, 5.55)
    _ppt_add_rect(s5, 8.45, 1.32, 4.33, 5.55, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s5, 8.68, 1.48, 3.9, 0.4, "Nguyên tắc thiết kế cốt lõi", font_size=17, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s5,
        8.68,
        2.0,
        3.9,
        4.7,
        [
            ("Tách biệt tầng:", "6 module lõi không import Streamlit hay Matplotlib pyplot."),
            ("Bất biến dữ liệu:", "Mọi kết quả là @dataclass(frozen=True, slots=True) + mảng NumPy read-only."),
            ("Kiểm soát tài nguyên:", "Kiểm tra trần 600,000 mẫu trước khi cấp phát; đóng Figure trong finally."),
            ("Chống kết quả cũ:", "Đầu vào sai lập tức xóa active_bundle và bộ đệm CSV."),
        ],
        font_size=14,
        space_after=12,
    )
    _ppt_set_notes(s5, notes_for(5))

    # ------------------------------------------------------------------
    # SLIDE 06 — Công nghệ sử dụng và cấu trúc phần mềm
    # ------------------------------------------------------------------
    s6 = new_slide()
    _ppt_add_header_footer(s6, "Công nghệ sử dụng và cấu trúc phần mềm", "Ngăn xếp Python 3.12 tối giản (v1.0.0) và 8 module sản phẩm trong src/linecoding/", 6)
    _ppt_add_kpi_card(s6, 0.55, 1.30, 2.85, 1.05, "Python 3.12.10", "Đóng gói chuẩn pyproject.toml, chạy ngoại tuyến", PPT_NAVY)
    _ppt_add_kpi_card(s6, 3.68, 1.30, 2.85, 1.05, "NumPy 2.5.5", "100% lõi DSP & 7 bộ mã hóa vector hóa O(N)", PPT_BLUE)
    _ppt_add_kpi_card(s6, 6.81, 1.30, 2.85, 1.05, "Matplotlib 3.11.2", "Pure Figure API (không trạng thái toàn cục)", PPT_TEAL)
    _ppt_add_kpi_card(s6, 9.94, 1.30, 2.85, 1.05, "Streamlit 1.68.0", "Dashboard 5 tab + AppTest + SciPy oracle (dev)", PPT_BLUE)

    _ppt_add_table(
        s6,
        0.55,
        2.55,
        12.23,
        4.35,
        headers=["Module", "Trách nhiệm chính", "Phụ thuộc ngoài"],
        rows=[
            ["models.py", "Hằng số đặc tả, 5 StrEnum, validators, SCHEME_SPECS, 6 frozen dataclass", "numpy"],
            ["bitstream.py", "parse_bits (ASCII nghiêm ngặt), generate_bits (local RNG), pad_bits_right", "numpy"],
            ["encoders.py", "Nạp/kiểm chứng codebook_8b6t.csv (importlib.resources), 7 bộ mã hóa", "numpy"],
            ["waveform.py", "encode() kiểm tra ngân sách mẫu <= 600,000, build_waveform()", "numpy"],
            ["spectrum.py", "amplitude_spectrum (FFT 1 phía), periodogram (PSD bảo toàn DC), dc_metrics", "numpy"],
            ["channel.py", "simulate_baseline (quét khối RC O(N)), simulate_clock (số học Fraction)", "numpy"],
            ["plots.py", "5 hàm dựng Figure thuần túy + figure_to_png_bytes (150 DPI BytesIO)", "numpy, matplotlib"],
            ["ui.py & app.py", "execute_simulation, compare_schemes (đệm bội 8), Lazy CSV, Dashboard 5 tab", "streamlit, pandas, ..."],
        ],
        col_widths=[2.1, 7.63, 2.5],
        font_size=12.5,
    )
    _ppt_set_notes(s6, notes_for(6))

    # ------------------------------------------------------------------
    # SLIDE 07 — Nguyên lý bảy phương pháp mã hóa
    # ------------------------------------------------------------------
    s7 = new_slide()
    _ppt_add_header_footer(s7, "Nguyên lý bảy phương pháp mã hóa", "Quy ước chuẩn hóa (biên độ danh định A > 0 V) và vector hóa O(Kp)", 7)
    _ppt_add_table(
        s7,
        0.55,
        1.32,
        12.23,
        5.05,
        headers=["Kỹ thuật", "Quy tắc ánh xạ & Trạng thái khởi tạo", "Tập mức (V)", "Rs / Rb", "Đệm bit"],
        rows=[
            ["NRZ-L", "Không nhớ: 0 -> -A,  1 -> +A", "{-A, +A}", "1.00", "Không"],
            ["NRZ-I", "Khởi tạo a[-1] = -A; đảo cực khi gặp 1, giữ khi gặp 0 (cumsum & 1)", "{-A, +A}", "1.00", "Không"],
            ["Manchester", "Quy ước IEEE 802.3: 0 -> (+A, -A),  1 -> (-A, +A) (đảo giữa bit)", "{-A, +A}", "2.00", "Không"],
            ["Diff. Manchester", "Khởi tạo e[-1] = -A; đảo đầu bit khi 0, giữ khi 1, luôn đảo giữa bit", "{-A, +A}", "2.00", "Không"],
            ["2B1Q", "Mã Gray MSB trước: 00->-3A, 01->-A, 11->+A, 10->+3A (P kỳ vọng 5A²)", "{±A, ±3A}", "0.50", "Bội 2"],
            ["8B6T", "Bảng 256 mục IEEE 802.3 Annex 23A; D0 = 0; khối +1 luân phiên đảo cực", "{-A, 0, +A}", "0.75", "Bội 8"],
            ["MLT-3", "Chu trình [0, +A, 0, -A] từ chỉ số 0; tiến mod 4 khi gặp 1, giữ khi 0", "{-A, 0, +A}", "1.00", "Không"],
        ],
        col_widths=[2.0, 5.93, 1.6, 1.25, 1.45],
        font_size=13,
    )
    _ppt_add_rect(s7, 0.55, 6.48, 12.23, 0.52, PPT_SOFT_TEAL, PPT_TEAL, rounded=True)
    _ppt_add_textbox(
        s7,
        0.75,
        6.56,
        11.8,
        0.36,
        "Bảo toàn dữ liệu: Mọi bit đệm phải (0p) cho 2B1Q/8B6T đều được lưu siêu dữ liệu, hiển thị hộp thông báo và tô gạch chéo trên đồ thị.",
        font_size=13,
        bold=True,
        color=PPT_NAVY,
    )
    _ppt_set_notes(s7, notes_for(7))

    # ------------------------------------------------------------------
    # SLIDE 08 — Kết quả mô phỏng dạng sóng
    # ------------------------------------------------------------------
    s8 = new_slide()
    _ppt_add_header_footer(s8, "Kết quả mô phỏng dạng sóng (EXP-01)", "Chuỗi 16 bit 1011001001101001 | Rb = 1000 bit/s, A = 1.0 V, SPB = 60, Tobs = 16 ms", 8)
    _ppt_add_picture_fit(s8, ASSETS_DIR / "waveforms" / "exp01_waveforms_16bit.png", 0.55, 1.30, 7.25, 5.62)
    _ppt_add_rect(s8, 8.05, 1.30, 4.73, 5.62, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s8, 8.28, 1.46, 4.3, 0.4, "Phân tích số liệu thực đo", font_size=17, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s8,
        8.28,
        1.98,
        4.3,
        4.75,
        [
            ("Manchester / Diff:", "2000 baud (32 chip), mật độ chuyển mức cao nhất (1.31 & 1.50 chuyển/bit), DC = 0.000 V."),
            ("2B1Q (500 baud):", "Giảm một nửa số ký hiệu (8 symbol), nhưng công suất đo đạt 6.000 V² do biên độ ±3 V."),
            ("8B6T (750 baud):", "12 ký hiệu tam phân, công suất thấp (0.583 V²); kết thúc ở D = 1 nên còn DC dư +0.083 V."),
            ("MLT-3 (1000 baud):", "Công suất thấp nhất (0.5625 V²) nhờ có mức 0 V; chuyển mức 0.4375 / bit."),
        ],
        font_size=14,
        space_after=12,
    )
    _ppt_set_notes(s8, notes_for(8))

    # ------------------------------------------------------------------
    # SLIDE 09 — Phân tích phổ FFT
    # ------------------------------------------------------------------
    s9 = new_slide()
    _ppt_add_header_footer(s9, "Phân tích phổ biên độ FFT một phía (EXP-02)", "Chuỗi 16 bit | N = 960 mẫu, Fs = 60 kHz, Δf = 62.5 Hz (không cửa sổ, không zero-padding)", 9)
    _ppt_add_picture_fit(s9, ASSETS_DIR / "spectra" / "exp02_fft_16bit.png", 0.55, 1.30, 7.55, 5.62)
    _ppt_add_rect(s9, 8.35, 1.30, 4.43, 1.25, PPT_NAVY, rounded=True)
    _ppt_add_textbox(s9, 8.55, 1.40, 4.0, 0.35, "Chuẩn hóa phổ một phía (V)", font_size=13.5, bold=True, color=PPT_CYAN)
    _ppt_add_textbox(
        s9,
        8.55,
        1.78,
        4.0,
        0.65,
        "A1-sided[k] = c[k] · |X[k]| / N\nc[0]=1, c[N/2]=1 (N chẵn), c[k]=2",
        font_size=14,
        bold=True,
        color=PPT_PURE_WHITE,
    )
    _ppt_add_rect(s9, 8.35, 2.75, 4.43, 4.17, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_bullets(
        s9,
        8.55,
        2.95,
        4.05,
        3.8,
        [
            ("Khớp tuyệt đối bin DC:", "Biên độ tại f = 0 Hz bằng đúng |mean_v| (2B1Q = 1.000 V, MLT-3 = 0.1875 V, Manchester = 0.000 V)."),
            ("Nén tần số thấp:", "Đỉnh phổ của 2B1Q, 8B6T và MLT-3 nằm ở vùng 0.125 – 0.1875 Rb."),
            ("Trải rộng cao tần:", "Manchester & Diff. Manchester dịch đỉnh lên 0.688 – 0.750 Rb và mở rộng quá 2 Rb."),
        ],
        font_size=14,
        space_after=12,
    )
    _ppt_set_notes(s9, notes_for(9))

    # ------------------------------------------------------------------
    # SLIDE 10 — Phân tích và so sánh PSD (với biểu đồ PowerPoint chỉnh sửa được!)
    # ------------------------------------------------------------------
    s10 = new_slide()
    _ppt_add_header_footer(
        s10,
        "Phân tích và so sánh PSD (EXP-03)",
        "Ngẫu nhiên 4096 bit (seed=42) | N = 245,760, Δf = 0.244 Hz | Parseval <= 4.44e-16 (14/14 tổ hợp)",
        10,
    )
    _ppt_add_picture_fit(s10, ASSETS_DIR / "spectra" / "exp03_psd_random_4096_boxcar.png", 0.55, 1.30, 7.15, 4.75)
    # Editable PowerPoint horizontal bar chart for BW90 / Rb
    chart_data = CategoryChartData()
    chart_data.categories = ["2B1Q", "MLT-3", "NRZ-L", "NRZ-I", "8B6T", "Diff. Man.", "Manchester"]
    chart_data.add_series("BW90% / Rb (Boxcar, 4096b)", (0.421, 0.496, 0.832, 0.834, 0.976, 3.039, 3.040))
    chart_shape = s10.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, PptxInches(7.92), PptxInches(1.30), PptxInches(4.86), PptxInches(4.75), chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = False
    chart.chart_title.text_frame.text = "Băng thông 90% công suất (BW90% / Rb)"
    chart.chart_title.text_frame.paragraphs[0].font.size = PptxPt(13)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.chart_title.text_frame.paragraphs[0].font.name = "Arial"
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.number_format = "0.000"
    plot.data_labels.font.size = PptxPt(10.5)
    plot.data_labels.font.name = "Arial"
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = PPT_BLUE
    chart.category_axis.tick_labels.font.size = PptxPt(10.5)
    chart.value_axis.tick_labels.font.size = PptxPt(10)

    # Scientific accuracy strip at bottom
    _ppt_add_rect(s10, 0.55, 6.20, 12.23, 0.78, PPT_SOFT_BLUE, PPT_BLUE, rounded=True)
    _ppt_add_textbox(
        s10,
        0.75,
        6.28,
        11.85,
        0.62,
        "Kiểm chứng khoa học: Periodogram bảo toàn DC (detrend=False), khớp SciPy oracle và thỏa Parseval có trọng số cửa sổ (sai số <= 4.44e-16). "
        "Lưu ý: Periodogram trên bản ghi hữu hạn 4096 bit không phải ensemble PSD lý thuyết.",
        font_size=13,
        color=PPT_NAVY,
    )
    _ppt_set_notes(s10, notes_for(10))

    # ------------------------------------------------------------------
    # SLIDE 11 — Thành phần DC và đặc tính chuyển mức
    # ------------------------------------------------------------------
    s11 = new_slide()
    _ppt_add_header_footer(
        s11,
        "Thành phần DC và mật độ chuyển mức (EXP-04 & 05)",
        "Khảo sát trên các mẫu chuỗi 256 bit (all_zeros, all_ones, alternating, long_runs L=16, random)",
        11,
    )
    _ppt_add_picture_fit(s11, ASSETS_DIR / "experiments" / "exp04_dc_analysis.png", 0.55, 1.30, 6.0, 3.25)
    _ppt_add_picture_fit(s11, ASSETS_DIR / "experiments" / "exp05_transitions.png", 6.78, 1.30, 6.0, 3.25)

    _ppt_add_rect(s11, 0.55, 4.75, 6.0, 2.2, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s11, 0.75, 4.86, 5.6, 0.35, "Kết luận thành phần DC (ngưỡng 1%)", font_size=15, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s11,
        0.75,
        5.25,
        5.6,
        1.6,
        [
            ("Manchester / Diff:", "0.00% DC tuyệt đối trên mọi chuỗi hữu hạn."),
            ("8B6T:", "Đo 0.00% trên 4 mẫu 256b này (do kết thúc D=0); tổng quát D ∈ {0,1} bị chặn."),
            ("2B1Q:", "100.00% DC ngay trên chuỗi xen kẽ 0101 (mọi cặp 01 -> -1 V)."),
        ],
        font_size=13,
        space_after=5,
    )

    _ppt_add_rect(s11, 6.78, 4.75, 6.0, 2.2, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s11, 6.98, 4.86, 5.6, 0.35, "Kết luận mật độ chuyển mức", font_size=15, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s11,
        6.98,
        5.25,
        5.6,
        1.6,
        [
            ("Manchester / Diff:", "1.48–1.56 chuyển/bit (ngẫu nhiên), max hằng <= 1.0 ms (= Tb)."),
            ("8B6T:", "Luôn có chuyển mức (max hằng 2.67 ms trên toàn 0/1, 6.67 ms ngẫu nhiên)."),
            ("NRZ / 2B1Q / MLT-3:", "Có thể đạt 0 chuyển mức suốt 256 ms trên chuỗi lặp bất lợi."),
        ],
        font_size=13,
        space_after=5,
    )
    _ppt_set_notes(s11, notes_for(11))

    # ------------------------------------------------------------------
    # SLIDE 12 — Mô phỏng Baseline Wandering
    # ------------------------------------------------------------------
    s12 = new_slide()
    _ppt_add_header_footer(
        s12,
        "Mô phỏng Baseline Wandering (EXP-06)",
        "Mạch thông cao RC bậc nhất nhân quả | 64 bit toàn 1, τ/Tb = 8.0, Rb = 1000 bit/s, A = 1.0 V",
        12,
    )
    _ppt_add_picture_fit(s12, ASSETS_DIR / "experiments" / "exp06_baseline_scheme_comparison.png", 0.55, 1.30, 7.6, 5.62)
    _ppt_add_rect(s12, 8.38, 1.30, 4.4, 1.3, PPT_NAVY, rounded=True)
    _ppt_add_textbox(s12, 8.56, 1.40, 4.05, 0.32, "Phương trình RC nhân quả", font_size=13.5, bold=True, color=PPT_CYAN)
    _ppt_add_textbox(
        s12,
        8.56,
        1.76,
        4.05,
        0.74,
        "b[n] = α·b[n-1] + (1-α)·x[n]\ny[n] = x[n] - b[n],  α = exp(-1/(Fs·τ))",
        font_size=13.5,
        bold=True,
        color=PPT_PURE_WHITE,
    )
    _ppt_add_rect(s12, 8.38, 2.80, 4.4, 4.12, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_bullets(
        s12,
        8.56,
        2.98,
        4.05,
        3.8,
        [
            ("NRZ-L droop nghiêm trọng:", "b(T) = +0.9997 V, tín hiệu thu y(T) tụt còn +0.000335 V (khớp e^-8)."),
            ("Manchester:", "max|b| = 0.0606 V — bảo toàn gần nguyên vẹn biên độ ±1 V."),
            ("MLT-3 & 8B6T:", "max|b| = 0.118 V và 0.154 V — chống trôi nền tốt."),
            ("Tối ưu số học:", "Dùng math.expm1 và quét khối 256 mẫu O(N), khớp tuần tự đến 1e-12."),
        ],
        font_size=13.8,
        space_after=10,
    )
    _ppt_set_notes(s12, notes_for(12))

    # ------------------------------------------------------------------
    # SLIDE 13 — Mô phỏng Clock Desynchronization
    # ------------------------------------------------------------------
    s13 = new_slide()
    _ppt_add_header_footer(
        s13,
        "Mô phỏng Clock Desynchronization (EXP-07)",
        "Lấy mẫu vòng hở (không PLL/CDR) dùng số học hữu tỷ Fraction | 128 bit NRZ-L, φ = 0",
        13,
    )
    _ppt_add_picture_fit(s13, ASSETS_DIR / "experiments" / "exp07_clock_ppm_sweep.png", 0.55, 1.30, 12.23, 3.35)
    # 3 summary cards below
    _ppt_add_rect(s13, 0.55, 4.85, 3.9, 2.08, PPT_SOFT_BLUE, PPT_BLUE, rounded=True)
    _ppt_add_textbox(s13, 0.75, 4.96, 3.5, 0.35, "Slips ≠ Mismatch", font_size=16, bold=True, color=PPT_BLUE)
    _ppt_add_textbox(
        s13,
        0.75,
        5.36,
        3.5,
        1.45,
        "Ở +30,000 ppm, cả alternating và all_ones đều chịu đúng 111 slips.\n• alternating: 69 mismatch (53.91%)\n• all_ones: 0 mismatch (0.00%)",
        font_size=13.5,
        color=PPT_NAVY,
    )

    _ppt_add_rect(s13, 4.72, 4.85, 3.9, 2.08, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s13, 4.92, 4.96, 3.5, 0.35, "Hướng dịch dấu ppm", font_size=16, bold=True, color=PPT_NAVY)
    _ppt_add_textbox(
        s13,
        4.92,
        5.36,
        3.5,
        1.45,
        "• ppm > 0 (thu nhanh, Tr < Ts): mẫu co vào trong, 0 điểm ngoài miền.\n• ppm < 0 (-30,000 ppm): 4 điểm cuối vượt Tobs, đánh dấu invalid (không cắt ép).",
        font_size=13.5,
        color=PPT_SLATE,
    )

    _ppt_add_rect(s13, 8.88, 4.85, 3.9, 2.08, PPT_SOFT_AMBER, PPT_AMBER, rounded=True)
    _ppt_add_textbox(s13, 9.08, 4.96, 3.5, 0.35, "Lưu ý khoa học quan trọng", font_size=16, bold=True, color=PPT_AMBER)
    _ppt_add_textbox(
        s13,
        9.08,
        5.36,
        3.5,
        1.45,
        "• mismatch_rate đo sai khác mức quyết định chip/symbol, KHÔNG PHẢI BER.\n• Số học Fraction đảm bảo 195/195 biên nguyên chính xác tuyệt đối.",
        font_size=13.5,
        color=PPT_DARK,
    )
    _ppt_set_notes(s13, notes_for(13))

    # ------------------------------------------------------------------
    # SLIDE 14 — Kiểm chứng thuật toán 8B6T
    # ------------------------------------------------------------------
    s14 = new_slide()
    _ppt_add_header_footer(
        s14,
        "Kiểm chứng thuật toán 8B6T (EXP-08)",
        "Bảng mã chuẩn 256 mục IEEE Std 802.3 Annex 23A (đối chiếu 3 nguồn, 0 sai khác) & Running Disparity",
        14,
    )
    _ppt_add_picture_fit(s14, ASSETS_DIR / "experiments" / "exp08_8b6t_disparity.png", 0.55, 1.30, 7.65, 5.62)
    _ppt_add_rect(s14, 8.42, 1.30, 4.36, 5.62, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s14, 8.62, 1.46, 3.95, 0.4, "Kết quả kiểm chứng định lượng", font_size=16.5, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s14,
        8.62,
        1.98,
        3.95,
        4.75,
        [
            ("Cấu trúc chuẩn:", "134 từ mã trọng số 0 + 122 từ mã trọng số +1 -> 378 từ mã phát hợp lệ không xung đột."),
            ("Lặp 4× byte 0x40:", "Khối 2 và 4 tự động đảo cực -> DC mean = +0.000000 V (0.00%)."),
            ("Đệm bit 9 -> 16 bit:", "Chuỗi 101100101 đệm +7 bit 0 thành (0xB2, 0x80), 12 mức tam phân."),
            ("512 octet ngẫu nhiên:", "Quỹ đạo D tại mọi biên khối bị chặn chặt trong {0, 1}; tổng nội khối [-2, +3]."),
        ],
        font_size=13.8,
        space_after=11,
    )
    _ppt_set_notes(s14, notes_for(14))

    # ------------------------------------------------------------------
    # SLIDE 15 — Kiểm thử phần mềm và hiệu năng
    # ------------------------------------------------------------------
    s15 = new_slide()
    _ppt_add_header_footer(
        s15,
        "Kiểm thử phần mềm và hiệu năng (EXP-09 & EXP-10)",
        "Windows 11, Intel64 Family 6 Model 141, Python 3.12.10, NumPy 2.5.5 | 207/207 Tests PASS",
        15,
    )
    _ppt_add_kpi_card(s15, 0.55, 1.30, 2.85, 1.05, "207 / 207 PASS", "0 failed, 0 xfailed, 0 warnings (10 tệp test)", PPT_TEAL)
    _ppt_add_kpi_card(s15, 3.68, 1.30, 2.85, 1.05, "8 / 8 RESOLVED", "AUD-01..AUD-08 khắc phục hoàn toàn", PPT_BLUE)
    _ppt_add_kpi_card(s15, 6.81, 1.30, 2.85, 1.05, "120.07 ms", "Trung vị lõi @ 491,520 mẫu (>16× nhanh hơn 2s)", PPT_NAVY)
    _ppt_add_kpi_card(s15, 9.94, 1.30, 2.85, 1.05, "Lazy CSV", "Tránh trễ 2.91 s (32.1 MiB) mỗi rerun UI", PPT_BLUE)

    _ppt_add_picture_fit(s15, ASSETS_DIR / "experiments" / "exp09_performance.png", 0.55, 2.55, 8.1, 4.35)
    _ppt_add_rect(s15, 8.85, 2.55, 3.93, 4.35, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(s15, 9.05, 2.70, 3.55, 0.38, "Điểm nhấn kiểm chứng", font_size=16, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        s15,
        9.05,
        3.16,
        3.55,
        3.6,
        [
            ("Oracle độc lập:", "SciPy periodogram, nghiệm giải tích RC, Fraction oracle, SHA-256 8B6T."),
            ("Kiểm thử giao diện:", "12 ca Streamlit AppTest + 10/10 kịch bản trình duyệt thực tế."),
            ("PNG hằng số:", "~650–904 ms nhờ cửa sổ vẽ mặc định 64 bit."),
        ],
        font_size=13.5,
        space_after=10,
    )
    _ppt_set_notes(s15, notes_for(15))

    # ------------------------------------------------------------------
    # SLIDE 16 — Dashboard và trình diễn thực tế
    # ------------------------------------------------------------------
    s16 = new_slide()
    _ppt_add_header_footer(
        s16,
        "Dashboard tương tác và trình diễn thực tế",
        "Ảnh chụp thực tế ứng dụng Streamlit v1.0.0 (http://127.0.0.1:8501) — 5 tab tiếng Việt",
        16,
    )
    _ppt_add_picture_fit(s16, ASSETS_DIR / "screenshots" / "dashboard_tab1_waveform.png", 0.55, 1.30, 4.2, 5.15)
    _ppt_add_textbox(s16, 0.55, 6.50, 4.2, 0.35, "Tab 1: Dạng sóng bậc thang & chỉ số tóm tắt", font_size=12, italic=True, color=PPT_SLATE, align=PP_ALIGN.CENTER)
    _ppt_add_picture_fit(s16, ASSETS_DIR / "screenshots" / "dashboard_tab2_spectrum.png", 4.95, 1.30, 4.2, 5.15)
    _ppt_add_textbox(s16, 4.95, 6.50, 4.2, 0.35, "Tab 2: Phổ biên độ FFT, PSD & bảng DC", font_size=12, italic=True, color=PPT_SLATE, align=PP_ALIGN.CENTER)

    _ppt_add_rect(s16, 9.35, 1.30, 3.43, 5.55, PPT_SOFT_BLUE, PPT_BLUE, rounded=True)
    _ppt_add_textbox(s16, 9.52, 1.46, 3.1, 0.4, "Luồng Demo trực tiếp", font_size=16.5, bold=True, color=PPT_BLUE)
    _ppt_add_bullets(
        s16,
        9.52,
        1.98,
        3.1,
        4.7,
        [
            ("Bước 1:", "10110010 -> 7 mã; 101100101 (8B6T) đệm +7 bit & 0x40 0x40 đảo cực."),
            ("Bước 2:", "All Ones 64b -> NRZ-L (100% DC, droop) vs Manchester (0% DC)."),
            ("Bước 3:", "Alternating vs All Ones 128b @ +30,000 ppm -> Slips ≠ Mismatch."),
            ("Bước 4:", "Tab 5 so sánh đa mã đệm bội 8, Lazy CSV & nhập lỗi 10102A."),
        ],
        font_size=13.5,
        space_after=12,
    )
    _ppt_set_notes(s16, notes_for(16))

    # ------------------------------------------------------------------
    # SLIDE 17 — Kết quả đạt được và giới hạn phạm vi
    # ------------------------------------------------------------------
    s17 = new_slide()
    _ppt_add_header_footer(s17, "Kết quả đạt được và giới hạn phạm vi", "Đối chiếu mức độ hoàn thành yêu cầu và các giới hạn khoa học minh bạch", 17)
    _ppt_add_rect(s17, 0.55, 1.35, 6.0, 5.5, PPT_SOFT_TEAL, PPT_TEAL, rounded=True)
    _ppt_add_rect(s17, 0.55, 1.35, 6.0, 0.52, PPT_TEAL)
    _ppt_add_textbox(s17, 0.75, 1.43, 5.6, 0.36, "Kết quả đạt được (Phiên bản v1.0.0)", font_size=17, bold=True, color=PPT_PURE_WHITE)
    _ppt_add_bullets(
        s17,
        0.75,
        2.05,
        5.6,
        4.6,
        [
            ("Đầy đủ chức năng:", "18/18 FR (FR-01..FR-18), 7 mã hóa đường truyền vector hóa chuẩn xác."),
            ("Bảng mã 8B6T xác thực:", "256 mục IEEE 802.3 Annex 23A đối chiếu 3 nguồn, khóa SHA-256."),
            ("Độ chính xác toán học:", "Parseval <= 4.44e-16, RC khớp giải tích, Clock hữu tỷ 195/195 biên."),
            ("Chất lượng & Đóng gói:", "207/207 tests PASS, 8/8 audit resolved, gói ZIP di động + setup/run/test.bat."),
        ],
        font_size=14.5,
        space_after=12,
    )

    _ppt_add_rect(s17, 6.78, 1.35, 6.0, 5.5, PPT_SOFT_AMBER, PPT_AMBER, rounded=True)
    _ppt_add_rect(s17, 6.78, 1.35, 6.0, 0.52, PPT_AMBER)
    _ppt_add_textbox(s17, 6.98, 1.43, 5.6, 0.36, "Giới hạn phạm vi khoa học", font_size=17, bold=True, color=PPT_PURE_WHITE)
    _ppt_add_bullets(
        s17,
        6.98,
        2.05,
        5.6,
        4.6,
        [
            ("Phổ hữu hạn:", "Periodogram 1 bản ghi hữu hạn không phải ensemble PSD lý thuyết."),
            ("Phạm vi 8B6T:", "Đơn luồng octet (không gồm 3 đôi dây 100BASE-T4 PHY); D ∈ {0,1} không ép DC=0 cho mọi chuỗi hữu hạn."),
            ("Mô hình kênh:", "RC bậc nhất nhân quả; lệch xung nhịp vòng hở không PLL/CDR (mismatch ≠ BER)."),
            ("Hiệu năng đo:", "Phụ thuộc phần cứng và cấu hình thử nghiệm đã công bố."),
        ],
        font_size=14.5,
        space_after=12,
    )
    _ppt_set_notes(s17, notes_for(17))

    # ------------------------------------------------------------------
    # SLIDE 18 — Kết luận và cảm ơn (Dark Navy)
    # ------------------------------------------------------------------
    s18 = new_slide()
    _ppt_set_bg(s18, PPT_NAVY)
    _ppt_add_rect(s18, 0, 0, 13.333, 0.14, PPT_CYAN)
    _ppt_add_textbox(s18, 0.85, 0.65, 11.6, 0.65, "KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", font_size=30, bold=True, color=PPT_PURE_WHITE)
    _ppt_add_rect(s18, 0.85, 1.35, 3.0, 0.06, PPT_TEAL)

    _ppt_add_rect(s18, 0.85, 1.75, 5.6, 3.35, PPT_NAVY_MID, PPT_BLUE, 1.0, rounded=True)
    _ppt_add_textbox(s18, 1.1, 1.92, 5.1, 0.4, "Tổng kết đóng góp", font_size=18, bold=True, color=PPT_CYAN)
    _ppt_add_textbox(
        s18,
        1.1,
        2.42,
        5.1,
        2.5,
        "• Xây dựng hoàn chỉnh hệ thống mô phỏng mã hóa đường truyền số chuẩn xác toán học & trực quan.\n"
        "• 18/18 FR, 207 tests xanh, lõi 120 ms ở tải 491,520 mẫu.\n"
        "• Bộ tài liệu học thuật, thực nghiệm tái lập và gói cài đặt v1.0.0 sẵn sàng phục vụ giảng dạy.",
        font_size=14.5,
        color=PPT_WHITE,
    )

    _ppt_add_rect(s18, 6.85, 1.75, 5.6, 3.35, PPT_NAVY_MID, PPT_TEAL, 1.0, rounded=True)
    _ppt_add_textbox(s18, 7.1, 1.92, 5.1, 0.4, "Hướng phát triển tương lai", font_size=18, bold=True, color=PPT_TEAL)
    _ppt_add_textbox(
        s18,
        7.1,
        2.42,
        5.1,
        2.5,
        "• Kênh nhiễu AWGN + lọc định dạng xung Raised-Cosine & biểu đồ mắt (Eye Diagram).\n"
        "• Mạch khôi phục xung nhịp vòng kín (Gardner / Early-Late CDR).\n"
        "• Bộ giải mã hoàn chỉnh đo đường cong BER theo Eb/N0.\n"
        "• Mở rộng 4B/5B + MLT-3 (100BASE-TX) và AMI / HDB3.",
        font_size=14.5,
        color=PPT_WHITE,
    )

    _ppt_add_textbox(
        s18,
        0.85,
        5.55,
        11.6,
        0.7,
        "TRÂN TRỌNG CẢM ƠN QUÝ THẦY CÔ TRONG HỘI ĐỒNG!",
        font_size=26,
        bold=True,
        color=PPT_CYAN,
        align=PP_ALIGN.CENTER,
    )
    _ppt_add_textbox(
        s18,
        0.85,
        6.28,
        11.6,
        0.45,
        "Sẵn sàng lắng nghe câu hỏi phản biện và góp ý (có sẵn 5 slide phụ lục chuyên sâu)",
        font_size=15,
        italic=True,
        color=PPT_WHITE,
        align=PP_ALIGN.CENTER,
    )
    _ppt_set_notes(s18, notes_for(18))

    # ==================================================================
    # 5 BACKUP SLIDES (19–23)
    # ==================================================================

    # Backup 1 (Slide 19) — Mathematical formulas and normalization
    b1 = new_slide()
    _ppt_add_header_footer(b1, "Phụ lục 1: Công thức toán học và chuẩn hóa phổ", "Đối chiếu FFT một phía, Periodogram PSD, Parseval có trọng số Hann và lọc RC", 19, is_backup=True)
    _ppt_add_table(
        b1,
        0.55,
        1.35,
        12.23,
        4.65,
        headers=["Đại lượng", "Công thức chuẩn hóa trong hệ thống", "Ghi chú & Xử lý biên"],
        rows=[
            ["FFT một phía (V)", "A1-sided[k] = c[k] · |rfft(x)[k]| / N", "c[0]=1; c[N/2]=1 nếu N chẵn; c[k]=2 còn lại (N=1 -> c=[1])"],
            ["Periodogram PSD (V²/Hz)", "Pxx[k] = c[k] · |rfft(x·w)[k]|² / (Fs · Σ w²[n])", "detrend=False (bảo toàn DC); hỗ trợ boxcar & periodic hann"],
            ["Parseval rời rạc", "Σ Pxx[k] · (Fs/N) = Σ (x[n]w[n])² / Σ w²[n]", "Khớp đến <= 4.44e-16; Hann dùng công suất có trọng số w²"],
            ["Thành phần DC", "mean = (1/N)Σx[n]; ηDC = mean² / Ptotal", "Tính trên x[n] chưa cửa sổ; Ptotal=0 -> ηDC=0 (không cảnh báo)"],
            ["Lọc RC bậc nhất", "α = exp(-1/(Fs·τ)); β = -expm1(-1/(Fs·τ))", "b[n] = α·b[n-1] + β·x[n], y = x - b; quét khối 256 mẫu O(N)"],
        ],
        col_widths=[2.6, 5.1, 4.53],
        font_size=13,
    )
    _ppt_add_rect(b1, 0.55, 6.12, 12.23, 0.85, PPT_SOFT_BLUE, PPT_BLUE, rounded=True)
    _ppt_add_textbox(
        b1,
        0.75,
        6.20,
        11.85,
        0.70,
        "Đối chiếu độc lập: periodogram() khớp scipy.signal.periodogram(..., detrend=False, scaling='density') và Parseval có trọng số cửa sổ.\n"
        "Ví dụ 2B1Q (4096 bit): Boxcar = 4.99609375 V² (err 1.78e-16) | Hann = 4.91913518 V² (khớp công suất có trọng số w², err 0.00e+00).",
        font_size=13,
        color=PPT_NAVY,
    )
    _ppt_set_notes(b1, "Slide phụ lục phản biện về công thức toán học (Câu 17–28 trong CAU_HOI_PHAN_BIEN.docx).")

    # Backup 2 (Slide 20) — 8B6T codebook and running disparity
    b2 = new_slide()
    _ppt_add_header_footer(b2, "Phụ lục 2: Bảng mã 8B6T và kiểm soát Running Disparity", "Xác thực 3 nguồn độc lập IEEE Std 802.3 Clause 23 / Annex 23A & vector hóa NumPy", 20, is_backup=True)
    _ppt_add_rect(b2, 0.55, 1.35, 6.0, 5.45, PPT_CARD_BG, PPT_CARD_BORDER, rounded=True)
    _ppt_add_textbox(b2, 0.78, 1.50, 5.5, 0.4, "Hồ sơ nguồn gốc (Provenance)", font_size=17, bold=True, color=PPT_NAVY)
    _ppt_add_bullets(
        b2,
        0.78,
        2.02,
        5.5,
        4.6,
        [
            ("3 nguồn đối chiếu:", "IEEE Std 802.3-2012 Annex 23A, IEEE 802.3-2005 Clause 23, Gilbert Held (4th ed., Table 6.3)."),
            ("Kết quả đối chiếu:", "0 sai khác trên toàn bộ 256 mục (1,536 ký hiệu tam phân)."),
            ("Khóa toàn vẹn:", "SHA-256 = 1b757bb618cc345e...44c9ce32089992b7 kiểm tra tự động trong test_codebook.py."),
            ("Phân bố trọng số:", "134 từ mã trọng số 0 + 122 từ mã trọng số +1 -> 378 từ mã phát duy nhất (loại 000000)."),
        ],
        font_size=14,
        space_after=12,
    )
    _ppt_add_rect(b2, 6.78, 1.35, 6.0, 5.45, PPT_NAVY, rounded=True)
    _ppt_add_textbox(b2, 7.0, 1.50, 5.5, 0.4, "Vector hóa Running Disparity (encoders.py)", font_size=17, bold=True, color=PPT_CYAN)
    _ppt_add_textbox(
        b2,
        7.0,
        2.05,
        5.55,
        4.45,
        "octets = padded_bits.reshape(-1, 8).astype(np.int64)\n"
        "byte_idx = octets @ _MSB_OCTET_WEIGHTS\n"
        "canonical = codebook[byte_idx]       # (M, 6)\n"
        "weights = np.sum(canonical, axis=1)  # in {0, +1}\n"
        "pos_occ = np.cumsum(weights)\n"
        "negate = (weights == 1) & ((pos_occ & 1) == 0)\n"
        "scales = np.where(negate, -A, A)\n"
        "levels = (canonical * scales[:, None]).reshape(-1)\n\n"
        "-> Độ phức tạp O(Kp), D luôn bị chặn trong {0, 1} tại mọi biên khối 6T.",
        font_size=13.5,
        font_name="Consolas",
        color=PPT_WHITE,
    )
    _ppt_set_notes(b2, "Slide phụ lục phản biện về bảng mã 8B6T và Running Disparity (Câu 13–16 trong CAU_HOI_PHAN_BIEN.docx).")

    # Backup 3 (Slide 21) — Exact rational clock sampling
    b3 = new_slide()
    _ppt_add_header_footer(b3, "Phụ lục 3: Số học hữu tỷ cho lệch xung nhịp", "Khắc phục triệt để sai số biên dấu phẩy động ở chỉ số lớn (Kiểm toán AUD-02)", 21, is_backup=True)
    _ppt_add_picture_fit(b3, DIAGRAMS_DIR / "diag06_clock_flow.png", 0.55, 1.32, 4.35, 5.58)
    _ppt_add_rect(b3, 5.15, 1.32, 7.63, 2.55, PPT_SOFT_AMBER, PPT_AMBER, rounded=True)
    _ppt_add_textbox(b3, 5.38, 1.44, 7.2, 0.36, "Vấn đề phát hiện trong kiểm toán AUD-02", font_size=16, bold=True, color=PPT_AMBER)
    _ppt_add_textbox(
        b3,
        5.38,
        1.86,
        7.2,
        1.85,
        "• Trước khắc phục: Làm tròn gần số nguyên với dung sai float cố định 1e-12.\n"
        "• Tại cấu hình cực trị (ppm = +50,000, SPB = 120, 4096 bit), sai số float ở j >= 115 vượt quá 1e-12,\n"
        "  làm 71 / 195 điểm biên nguyên bị lệch -1 mẫu và gây mâu thuẫn giữa slip_mask với sample_indices.",
        font_size=14,
        color=PPT_DARK,
    )
    _ppt_add_rect(b3, 5.15, 4.05, 7.63, 2.85, PPT_SOFT_TEAL, PPT_TEAL, rounded=True)
    _ppt_add_textbox(b3, 5.38, 4.17, 7.2, 0.36, "Giải pháp số học hữu tỷ fractions.Fraction", font_size=16, bold=True, color=PPT_NAVY)
    _ppt_add_textbox(
        b3,
        5.38,
        4.60,
        7.2,
        2.15,
        "• Biểu diễn chính xác u_j = t_j · Fs = (p_a · j + p_b) / q với q = lcm(den_a, den_b).\n"
        "• Kiểm tra miền hợp lệ 0 <= p_a·j + p_b < N·q và chia nguyên // q hoàn toàn trên số nguyên.\n"
        "• Đồng nhất thức floor((t_j·Fs)/sps) == floor(t_j·Fs) // sps -> slip_mask nhất quán 100%.\n"
        "• Kết quả sau khắc phục: 195 / 195 điểm biên chính xác tuyệt đối, khớp Fraction oracle.",
        font_size=14,
        color=PPT_NAVY,
    )
    _ppt_set_notes(b3, "Slide phụ lục phản biện về số học hữu tỷ Fraction và AUD-02 (Câu 29–31 trong CAU_HOI_PHAN_BIEN.docx).")

    # Backup 4 (Slide 22) — Software architecture and testing
    b4 = new_slide()
    _ppt_add_header_footer(b4, "Phụ lục 4: Kiến trúc kiểm thử và khắc phục kiểm toán", "207 ca pytest trên 10 tệp test & 8/8 phát hiện kiểm toán AUD-01..AUD-08 đã xử lý", 22, is_backup=True)
    _ppt_add_table(
        b4,
        0.55,
        1.32,
        12.23,
        5.55,
        headers=["Mã", "Mức độ", "Vấn đề phát hiện (P8)", "Giải pháp khắc phục (P8.1) & Trạng thái"],
        rows=[
            ["AUD-01", "High", "Gọi signal_to_csv_bytes (~2.9 s) trên mọi rerun UI", "Lazy CSV Export có nút Chuẩn bị & tự hủy khi đổi cấu hình (RESOLVED)"],
            ["AUD-02", "Medium", "Dung sai float 1e-12 lệch 71/195 biên xung nhịp", "Chuyển sang số học hữu tỷ fractions.Fraction 195/195 đúng (RESOLVED)"],
            ["AUD-03", "Medium", "Chấp nhận mảng số phức kèm ComplexWarning", "Kiểm tra np.complexfloating -> ném TypeError, 0 cảnh báo (RESOLVED)"],
            ["AUD-04", "Low", "Tràn ngầm uint8 ở alternating khi n > 256", "Cấp phát zeros(n) + out[1::2] = 1 chính xác mọi n (RESOLVED)"],
            ["AUD-05", "Low", "UserWarning xlim trên PSD 1 bin ở plot_psd_comparison", "Thêm điều kiện bảo vệ x_limit > 0.0 (RESOLVED)"],
            ["AUD-06", "Low", "encode() gọi đệm bit trước khi kiểm tra chia hết", "Kiểm tra pad_to_bits % group_bits == 0 trước khi đệm 1 lần (RESOLVED)"],
            ["AUD-07", "Low", "requirements-lock.txt có UTF-8 BOM", "Chuẩn hóa UTF-8 no BOM & test tự động (RESOLVED)"],
            ["AUD-08", "Low", "Tràn nhãn tab 1280×800, cắt chữ Tab 4, step plot", "Rút gọn 5 tab 1 hàng, lưới 2+2, ax.step where='post' (RESOLVED)"],
        ],
        col_widths=[1.1, 1.1, 4.45, 5.58],
        font_size=12,
    )
    _ppt_set_notes(b4, "Slide phụ lục phản biện về kiểm thử và kiểm toán (Câu 32–36 trong CAU_HOI_PHAN_BIEN.docx).")

    # Backup 5 (Slide 23) — Scientific limitations and practical applicability
    b5 = new_slide()
    _ppt_add_header_footer(b5, "Phụ lục 5: Giới hạn khoa học và ứng dụng thực tế", "Phân biệt mô phỏng giáo dục với tầng vật lý PHY và lộ trình mở rộng", 23, is_backup=True)
    _ppt_add_table(
        b5,
        0.55,
        1.35,
        12.23,
        4.25,
        headers=["Khía cạnh", "Hệ thống hiện tại (v1.0.0)", "Hệ thống PHY thực tế / Hướng mở rộng"],
        rows=[
            ["Phân tích PSD", "Periodogram 1 bản ghi hữu hạn (có phương sai & rò rỉ biên)", "Welch / Bartlett averaging trên nhiều bản ghi ngẫu nhiên dài"],
            ["Mã hóa 8B6T", "Ánh xạ octet đơn luồng + running disparity D ∈ {0, 1}", "Phân luồng 3 đôi dây (TX_D1, BI_D3, BI_D4) + từ mã điều khiển khung"],
            ["Kênh truyền", "Lọc thông cao RC bậc nhất nhân quả rời rạc", "Kênh hạn băng có ISI, nhiễu AWGN, lọc Raised-Cosine & Eye Diagram"],
            ["Đồng bộ thu", "Lấy mẫu vòng hở (Slips vs Decision Mismatch)", "Vòng khóa pha PLL/CDR vòng kín (Gardner / Early-Late)"],
            ["Đánh giá lỗi", "Tỷ lệ sai khác mức quyết định chip/symbol (không phải BER)", "Bộ giải mã đầy đủ cho 7 mã + đường cong BER theo Eb/N0"],
        ],
        col_widths=[2.2, 4.9, 5.13],
        font_size=13,
    )
    _ppt_add_rect(b5, 0.55, 5.82, 12.23, 1.05, PPT_SOFT_BLUE, PPT_BLUE, rounded=True)
    _ppt_add_textbox(
        b5,
        0.78,
        5.94,
        11.75,
        0.82,
        "Giá trị ứng dụng hiện tại: Phục vụ trực tiếp giảng dạy, thực hành phòng thí nghiệm và tự học môn Truyền số liệu / DSP — "
        "cài đặt một chạm (setup.bat), chạy hoàn toàn ngoại tuyến, tái lập 100% số liệu bằng seed và xuất CSV/PNG trực tiếp.",
        font_size=13.5,
        bold=True,
        color=PPT_NAVY,
    )
    _ppt_set_notes(b5, "Slide phụ lục phản biện về giới hạn khoa học và ứng dụng thực tế (Câu 37–38 trong CAU_HOI_PHAN_BIEN.docx).")

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    print(f"[OK] Generated {out_pptx.relative_to(ROOT)} ({out_pptx.stat().st_size // 1024} KB)")
    return out_pptx


# ---------------------------------------------------------------------------
# Verification & Validation
# ---------------------------------------------------------------------------


def verify_inputs_and_diagrams(render_diagrams: bool = False) -> None:
    """Verify source files, scientific assets, and rendered Mermaid diagrams."""
    missing = [p for p in REQUIRED_ASSETS if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing required scientific assets:\n" + "\n".join(str(p) for p in missing))

    DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    missing_diags = [DIAGRAMS_DIR / f"{name}.png" for name in DIAGRAM_NAMES if not (DIAGRAMS_DIR / f"{name}.png").exists()]
    if render_diagrams or missing_diags:
        npx = shutil.which("npx")
        if not npx:
            raise RuntimeError("Missing rendered diagrams and `npx` not found to run Mermaid CLI.")
        cfg = TEMPLATES_DIR / "mermaid-config.json"
        for name in DIAGRAM_NAMES:
            mmd = DIAGRAMS_DIR / f"{name}.mmd"
            png = DIAGRAMS_DIR / f"{name}.png"
            if not mmd.exists():
                raise FileNotFoundError(f"Missing Mermaid source: {mmd}")
            if render_diagrams or not png.exists():
                cmd = [npx, "--yes", "@mermaid-js/mermaid-cli", "-i", str(mmd), "-o", str(png), "-b", "white", "-s", "3", "-q"]
                if cfg.exists():
                    cmd.extend(["-c", str(cfg)])
                subprocess.run(cmd, check=True)
    print(f"[OK] Verified {len(REQUIRED_ASSETS)} project PNG assets and {len(DIAGRAM_NAMES)} Mermaid diagrams.")


def validate_ooxml_deliverables() -> dict[str, Any]:
    """Perform structural OOXML package integrity & content validation on all deliverables."""
    report: dict[str, Any] = {}

    for docx_name in ("BAO_CAO_DO_AN.docx", "CAU_HOI_PHAN_BIEN.docx", "KICH_BAN_THUYET_TRINH.docx"):
        p = DELIV_DIR / docx_name
        with zipfile.ZipFile(p, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                raise RuntimeError(f"Corrupt ZIP entry in {docx_name}: {bad}")
            doc_xml = zf.read("word/document.xml").decode("utf-8", errors="replace")
            omml_count = doc_xml.count("<m:oMath")
            media_files = [n for n in zf.namelist() if n.startswith("word/media/")]
        d = Document(str(p))
        full_text = "\n".join(par.text for par in d.paragraphs)
        raw_latex_hits = re.findall(r"\$\$|\\frac\{|\\sum_|\\begin\{cases\}", full_text)
        raw_mermaid_hits = re.findall(r"```mermaid|flowchart TD|flowchart LR|stateDiagram-v2", full_text)
        report[docx_name] = {
            "size_kb": round(p.stat().st_size / 1024, 1),
            "paragraphs": len(d.paragraphs),
            "tables": len(d.tables),
            "images": len(media_files),
            "omml_equations": omml_count,
            "raw_latex_leaks": len(raw_latex_hits),
            "raw_mermaid_leaks": len(raw_mermaid_hits),
        }

    pptx_path = DELIV_DIR / "THUYET_TRINH_DO_AN.pptx"
    with zipfile.ZipFile(pptx_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupt ZIP entry in THUYET_TRINH_DO_AN.pptx: {bad}")
        media_files = [n for n in zf.namelist() if n.startswith("ppt/media/")]
    prs = Presentation(str(pptx_path))
    notes_present = sum(1 for sl in prs.slides if sl.has_notes_slide and sl.notes_slide.notes_text_frame.text.strip())
    report["THUYET_TRINH_DO_AN.pptx"] = {
        "size_kb": round(pptx_path.stat().st_size / 1024, 1),
        "slides": len(prs.slides),
        "width_in": round(prs.slide_width.inches, 3),
        "height_in": round(prs.slide_height.inches, 3),
        "images": len(media_files),
        "slides_with_notes": notes_present,
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Export academic Word and PowerPoint deliverables.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing deliverable files (default preserves manually edited files).",
    )
    parser.add_argument(
        "--render-diagrams",
        action="store_true",
        help="Force re-rendering of Mermaid diagrams via Mermaid CLI.",
    )
    args = parser.parse_args()

    verify_inputs_and_diagrams(render_diagrams=args.render_diagrams)
    export_word_report(force=args.force)
    export_pptx(force=args.force)
    export_defense_qa_docx(force=args.force)
    export_presentation_script_docx(force=args.force)

    summary = validate_ooxml_deliverables()
    print("\n=== OOXML STRUCTURAL VALIDATION SUMMARY ===")
    for name, info in summary.items():
        print(f"  {name}: {info}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
