"""Exporte le rapport Markdown vers DOCX sans dépendance externe à python-docx."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor

DOCS_DIR = Path(__file__).resolve().parent
SOURCE = DOCS_DIR / "rapport.md"
DESTINATION = DOCS_DIR / "rapport.docx"


def _clean_inline(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "").replace("*", "")


def _table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def export_markdown(source: Path = SOURCE, destination: Path = DESTINATION) -> Path:
    lines = source.read_text(encoding="utf-8").splitlines()
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    document.core_properties.title = "Rapport — Automatisation intelligente des tests SauceDemo"
    document.core_properties.subject = "Projet universitaire QA / ISTQB"
    document.core_properties.language = "fr-FR"

    index = 0
    in_code = False
    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            index += 1
            continue
        if in_code:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(raw or " ")
            run.font.name = "Consolas"
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(45, 55, 72)
            index += 1
            continue
        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index].strip())
                index += 1
            rows = [_table_cells(line) for line in table_lines]
            rows = [row for row in rows if not all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in row)]
            if rows:
                columns = max(len(row) for row in rows)
                table = document.add_table(rows=1, cols=columns)
                table.style = "Table Grid"
                for col_index, cell_text in enumerate(rows[0]):
                    cell = table.rows[0].cells[col_index]
                    cell.text = _clean_inline(cell_text)
                    for run in cell.paragraphs[0].runs:
                        run.bold = True
                for row_values in rows[1:]:
                    cells = table.add_row().cells
                    for col_index in range(columns):
                        cells[col_index].text = _clean_inline(row_values[col_index]) if col_index < len(row_values) else ""
            continue
        if not stripped or stripped == "---":
            index += 1
            continue
        if stripped.startswith("#"):
            level = min(len(stripped) - len(stripped.lstrip("#")), 3)
            document.add_heading(_clean_inline(stripped[level:].strip()), level=level)
        elif stripped.startswith(">"):
            document.add_paragraph(_clean_inline(stripped.lstrip("> ")), style="Quote")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            document.add_paragraph(_clean_inline(stripped[2:]), style="List Bullet")
        elif re.match(r"^\d+\.\s", stripped):
            document.add_paragraph(_clean_inline(re.sub(r"^\d+\.\s", "", stripped)), style="List Number")
        else:
            document.add_paragraph(_clean_inline(stripped))
        index += 1

    destination.parent.mkdir(parents=True, exist_ok=True)
    document.save(destination)
    return destination


if __name__ == "__main__":
    print(f"DOCX généré : {export_markdown()}")
