"""Microsoft Word renderer for Project BEACON."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from docx import Document as WordDocument
from docx.document import Document as WordDocumentType
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from beacon.core.document import (
    ApprovalWorkflow,
    CheckboxField,
    DateField,
    Document,
    DropdownField,
    Field,
    InfoCard,
    MultilineField,
    Section,
    SignatureField,
)

AVC_BLUE = "003B71"
AVC_LIGHT_BLUE = "EAF2F8"
BEACON_MAROON = "A50034"
DARK_TEXT = "24313D"
MEDIUM_TEXT = "52616E"
LIGHT_BORDER = "C9D3DC"
PANEL_FILL = "EEF3F8"
WHITE = "FFFFFF"


@dataclass(frozen=True, slots=True)
class WordRendererOptions:
    """Configuration values for Word output."""

    page_width_inches: float = 8.5
    page_height_inches: float = 11.0
    margin_top_inches: float = 0.45
    margin_right_inches: float = 0.55
    margin_bottom_inches: float = 0.55
    margin_left_inches: float = 0.55
    font_name: str = "Aptos"
    body_font_size: float = 9.0
    header_image_path: str | None = None


class WordRenderer:
    """Render a BEACON document model into a DOCX file."""

    def __init__(self, options: WordRendererOptions | None = None) -> None:
        self.options = options or WordRendererOptions()

    def render(self, document: Document, output_path: str | Path) -> Path:
        """Render a structured BEACON document and save it."""

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        word = WordDocument()
        self._configure_page(word)
        self._configure_styles(word)

        self._render_brand_header(word)
        self._render_title(word, document)
        self._render_metadata(word, document)

        if document.info_cards:
            self._render_info_cards(word, document.info_cards)

        for section in document.ordered_sections:
            self._render_section(word, section)

        if document.approval_workflow:
            self._render_approval_workflow(word, document.approval_workflow)

        self._render_footer(word, document)
        word.save(output)
        return output

    def _configure_page(self, word: WordDocumentType) -> None:
        section = word.sections[0]
        section.page_width = Inches(self.options.page_width_inches)
        section.page_height = Inches(self.options.page_height_inches)
        section.top_margin = Inches(self.options.margin_top_inches)
        section.right_margin = Inches(self.options.margin_right_inches)
        section.bottom_margin = Inches(self.options.margin_bottom_inches)
        section.left_margin = Inches(self.options.margin_left_inches)
        section.header_distance = Inches(0.2)
        section.footer_distance = Inches(0.25)

    def _configure_styles(self, word: WordDocumentType) -> None:
        normal = word.styles["Normal"]
        normal.font.name = self.options.font_name
        normal.font.size = Pt(self.options.body_font_size)
        normal.font.color.rgb = RGBColor.from_string(DARK_TEXT)
        normal.paragraph_format.space_after = Pt(0)
        normal.paragraph_format.line_spacing = 1.0

    def _render_brand_header(self, word: WordDocumentType) -> None:
        """Render the approved Version 0.3 BEACON brand masthead."""

        configured = (
            Path(self.options.header_image_path)
            if self.options.header_image_path
            else Path(__file__).resolve().parents[1] / "assets" / "beacon_header.png"
        )

        if configured.exists():
            p = word.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run()
            run.add_picture(str(configured), width=Inches(7.35))
            return

        # Safe fallback for source-only installations that omit packaged assets.
        table = word.add_table(rows=1, cols=3)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        self._set_table_widths(table, [2.0, 3.35, 2.0])
        self._remove_table_borders(table)
        labels = (
            ("ANTELOPE VALLEY\nCOLLEGE", AVC_BLUE),
            ("INFORMATION TECHNOLOGY SERVICES", DARK_TEXT),
            ("PROJECT BEACON", AVC_BLUE),
        )
        for cell, (label, color) in zip(table.rows[0].cells, labels):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(label)
            run.bold = True
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor.from_string(color)

    def _render_title(self, word: WordDocumentType, document: Document) -> None:
        p = word.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(document.title)
        run.bold = True
        run.font.size = Pt(15.5)
        run.font.color.rgb = RGBColor.from_string(AVC_BLUE)

        p = word.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(document.subtitle)
        run.bold = True
        run.font.size = Pt(8.8)
        run.font.color.rgb = RGBColor.from_string(AVC_BLUE)

    def _render_metadata(self, word: WordDocumentType, document: Document) -> None:
        metadata = document.metadata
        values = (
            ("FORM ID", metadata.document_id),
            ("VERSION", metadata.version),
            ("CLASSIFICATION", metadata.classification),
            ("OWNER", metadata.owner),
            ("STATUS", metadata.status),
        )

        table = word.add_table(rows=1, cols=len(values))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        self._set_table_widths(table, [1.2, 0.75, 1.35, 2.8, 1.05])
        self._set_table_outer_border(table, LIGHT_BORDER, 8)

        for index, (label, value) in enumerate(values):
            cell = table.cell(0, index)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            self._set_cell_shading(cell, WHITE)
            self._set_cell_margins(cell, top=55, start=70, bottom=55, end=70)

            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(label)
            run.bold = True
            run.font.size = Pt(6.2)
            run.font.color.rgb = RGBColor.from_string(MEDIUM_TEXT)

            p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(value)
            run.bold = True
            run.font.size = Pt(7.1)
            run.font.color.rgb = RGBColor.from_string(DARK_TEXT)

        self._add_spacer(word, 5)

    def _render_info_cards(
        self,
        word: WordDocumentType,
        cards: tuple[InfoCard, ...],
    ) -> None:
        table = word.add_table(rows=1, cols=len(cards))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        self._set_table_widths(table, [7.35 / len(cards)] * len(cards))

        for index, card in enumerate(cards):
            cell = table.cell(0, index)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            self._set_cell_shading(cell, AVC_LIGHT_BLUE)
            self._set_cell_border(cell, LIGHT_BORDER, 8)
            self._set_cell_margins(cell, top=90, start=95, bottom=90, end=95)

            p = cell.paragraphs[0]
            run = p.add_run(card.title.upper())
            run.bold = True
            run.font.size = Pt(7.7)
            run.font.color.rgb = RGBColor.from_string(AVC_BLUE)

            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            run = p.add_run(card.body)
            run.font.size = Pt(7.2)
            run.font.color.rgb = RGBColor.from_string(DARK_TEXT)

        self._add_spacer(word, 6)

    def _render_section(self, word: WordDocumentType, section: Section) -> None:
        self._render_section_heading(word, section)

        if section.description:
            p = word.add_paragraph()
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(section.description)
            run.italic = True
            run.font.size = Pt(7.5)
            run.font.color.rgb = RGBColor.from_string(MEDIUM_TEXT)

        for fields in self._pack_fields(section.fields):
            table = word.add_table(rows=1, cols=len(fields))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            self._set_table_widths(
                table,
                [7.35 * document_field.span / 12 for document_field in fields],
            )
            self._remove_table_borders(table)

            for index, document_field in enumerate(fields):
                self._render_field(table.cell(0, index), document_field)

        self._add_spacer(word, 3)

    def _render_section_heading(
        self,
        word: WordDocumentType,
        section: Section,
    ) -> None:
        table = word.add_table(rows=1, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        self._set_table_widths(table, [0.5, 6.85])
        self._remove_table_borders(table)

        number_cell, title_cell = table.rows[0].cells
        self._set_cell_shading(number_cell, BEACON_MAROON)
        self._set_cell_shading(title_cell, BEACON_MAROON)
        self._set_cell_margins(number_cell, top=55, start=35, bottom=55, end=35)
        self._set_cell_margins(title_cell, top=55, start=90, bottom=55, end=90)

        p = number_cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(str(section.number))
        run.bold = True
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor.from_string(WHITE)

        p = title_cell.paragraphs[0]
        run = p.add_run(section.title.upper())
        run.bold = True
        run.font.size = Pt(8.1)
        run.font.color.rgb = RGBColor.from_string(WHITE)

    def _render_field(self, cell, document_field: Field) -> None:
        self._set_cell_margins(cell, top=55, start=40, bottom=65, end=40)

        label = document_field.label + (" *" if document_field.required else "")
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(label)
        run.bold = True
        run.font.size = Pt(6.5)
        run.font.color.rgb = RGBColor.from_string(DARK_TEXT)

        if isinstance(document_field, CheckboxField):
            value = "   ".join(f"☐ {option}" for option in document_field.options)
            height = 0.30
        elif isinstance(document_field, DropdownField):
            value = "Select: " + " / ".join(document_field.options)
            height = 0.31
        elif isinstance(document_field, SignatureField):
            value = f"Signature - {document_field.signer_role}"
            height = 0.42
        elif isinstance(document_field, DateField):
            value = "MM / DD / YYYY"
            height = 0.31
        elif isinstance(document_field, MultilineField):
            value = document_field.placeholder or ""
            height = max(0.58, document_field.rows * 0.14)
        else:
            value = document_field.placeholder or ""
            height = 0.31

        input_table = cell.add_table(rows=1, cols=1)
        input_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        input_table.autofit = False
        row = input_table.rows[0]
        row.height = Inches(height)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST

        input_cell = row.cells[0]
        input_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        self._set_cell_border(input_cell, LIGHT_BORDER, 8)
        self._set_cell_shading(input_cell, PANEL_FILL)
        self._set_cell_margins(input_cell, top=55, start=80, bottom=55, end=80)

        p = input_cell.paragraphs[0]
        run = p.add_run(value)
        run.font.size = Pt(7.1)
        run.font.color.rgb = RGBColor.from_string(MEDIUM_TEXT)

        if document_field.help_text:
            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            run = p.add_run(document_field.help_text)
            run.italic = True
            run.font.size = Pt(6.2)
            run.font.color.rgb = RGBColor.from_string(MEDIUM_TEXT)

    def _render_approval_workflow(
        self,
        word: WordDocumentType,
        workflow: ApprovalWorkflow,
    ) -> None:
        p = word.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(workflow.title.upper())
        run.bold = True
        run.font.size = Pt(8.2)
        run.font.color.rgb = RGBColor.from_string(BEACON_MAROON)

        steps = workflow.ordered_steps
        table = word.add_table(rows=1, cols=len(steps))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        self._set_table_widths(table, [7.35 / len(steps)] * len(steps))

        for index, step in enumerate(steps):
            cell = table.cell(0, index)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            self._set_cell_shading(cell, PANEL_FILL)
            self._set_cell_border(cell, LIGHT_BORDER, 8)
            self._set_cell_margins(cell, top=70, start=70, bottom=70, end=70)

            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(step.order))
            run.bold = True
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor.from_string(BEACON_MAROON)

            p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(step.role.upper())
            run.bold = True
            run.font.size = Pt(7.1)
            run.font.color.rgb = RGBColor.from_string(AVC_BLUE)

            p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(step.action)
            run.font.size = Pt(6.7)
            run.font.color.rgb = RGBColor.from_string(MEDIUM_TEXT)

    def _render_footer(
        self,
        word: WordDocumentType,
        document: Document,
    ) -> None:
        footer = word.sections[0].footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._set_paragraph_top_border(p, AVC_BLUE, 8)
        run = p.add_run(
            "Project BEACON  |  Information Technology Services  |  "
            "Antelope Valley College  |  "
            f"{document.metadata.document_id}  |  "
            f"Version {document.metadata.version}  |  "
            f"{document.metadata.classification}  |  Page 1 of 1"
        )
        run.bold = True
        run.font.size = Pt(5.7)
        run.font.color.rgb = RGBColor.from_string(AVC_BLUE)

    @staticmethod
    def _pack_fields(fields: tuple[Field, ...]) -> list[list[Field]]:
        rows: list[list[Field]] = []
        current: list[Field] = []
        used = 0

        for document_field in fields:
            if current and used + document_field.span > 12:
                rows.append(current)
                current = []
                used = 0

            current.append(document_field)
            used += document_field.span

        if current:
            rows.append(current)

        return rows

    @staticmethod
    def _add_spacer(word: WordDocumentType, points: float) -> None:
        p = word.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(points)
        p.add_run("")

    @staticmethod
    def _set_table_widths(table, widths_inches: Iterable[float]) -> None:
        for row in table.rows:
            for index, width in enumerate(widths_inches):
                if index < len(row.cells):
                    row.cells[index].width = Inches(width)

    @staticmethod
    def _remove_table_borders(table) -> None:
        table_properties = table._tbl.tblPr
        borders = table_properties.first_child_found_in("w:tblBorders")
        if borders is None:
            borders = OxmlElement("w:tblBorders")
            table_properties.append(borders)

        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            element = OxmlElement(f"w:{edge}")
            element.set(qn("w:val"), "nil")
            borders.append(element)

    @staticmethod
    def _set_table_outer_border(table, color: str, size: int) -> None:
        table_properties = table._tbl.tblPr
        borders = table_properties.first_child_found_in("w:tblBorders")
        if borders is None:
            borders = OxmlElement("w:tblBorders")
            table_properties.append(borders)

        for edge in ("top", "left", "bottom", "right", "insideV"):
            element = OxmlElement(f"w:{edge}")
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), str(size))
            element.set(qn("w:color"), color)
            borders.append(element)

    @staticmethod
    def _set_cell_shading(cell, fill: str) -> None:
        properties = cell._tc.get_or_add_tcPr()
        shading = properties.find(qn("w:shd"))
        if shading is None:
            shading = OxmlElement("w:shd")
            properties.append(shading)
        shading.set(qn("w:fill"), fill)

    @staticmethod
    def _set_cell_border(cell, color: str, size: int) -> None:
        properties = cell._tc.get_or_add_tcPr()
        borders = properties.first_child_found_in("w:tcBorders")
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            properties.append(borders)

        for edge in ("top", "left", "bottom", "right"):
            element = OxmlElement(f"w:{edge}")
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), str(size))
            element.set(qn("w:color"), color)
            borders.append(element)

    @staticmethod
    def _set_cell_bottom_border(cell, color: str, size: int) -> None:
        properties = cell._tc.get_or_add_tcPr()
        borders = properties.first_child_found_in("w:tcBorders")
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            properties.append(borders)

        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), str(size))
        bottom.set(qn("w:color"), color)
        borders.append(bottom)

    @staticmethod
    def _set_paragraph_top_border(paragraph, color: str, size: int) -> None:
        properties = paragraph._p.get_or_add_pPr()
        borders = properties.find(qn("w:pBdr"))
        if borders is None:
            borders = OxmlElement("w:pBdr")
            properties.append(borders)
        top = OxmlElement("w:top")
        top.set(qn("w:val"), "single")
        top.set(qn("w:sz"), str(size))
        top.set(qn("w:color"), color)
        top.set(qn("w:space"), "3")
        borders.append(top)

    @staticmethod
    def _set_cell_margins(
        cell,
        *,
        top: int = 80,
        start: int = 80,
        bottom: int = 80,
        end: int = 80,
    ) -> None:
        properties = cell._tc.get_or_add_tcPr()
        margins = properties.first_child_found_in("w:tcMar")
        if margins is None:
            margins = OxmlElement("w:tcMar")
            properties.append(margins)

        for margin_name, value in (
            ("top", top),
            ("start", start),
            ("bottom", bottom),
            ("end", end),
        ):
            node = OxmlElement(f"w:{margin_name}")
            node.set(qn("w:w"), str(value))
            node.set(qn("w:type"), "dxa")
            margins.append(node)
