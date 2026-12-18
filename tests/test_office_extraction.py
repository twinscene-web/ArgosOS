from io import BytesIO

from openpyxl import Workbook
from pptx import Presentation
from pptx.util import Inches

from app.files.text_extractor import TextExtractor
from app.utils.validation import FileValidator

XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PPTX_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"


def test_xlsx_extraction_groups_values_by_worksheet():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Budget"
    sheet.append(["Item", "Amount"])
    sheet.append(["Optics", 1250])
    buffer = BytesIO()
    workbook.save(buffer)

    text = TextExtractor().extract_text(buffer.getvalue(), XLSX_MIME, "budget.xlsx")

    assert "Sheet: Budget" in text
    assert "Optics | 1250" in text


def test_pptx_extraction_groups_text_by_slide():
    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[5])
    textbox = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
    textbox.text = "Quarterly project update"
    buffer = BytesIO()
    presentation.save(buffer)

    text = TextExtractor().extract_text(buffer.getvalue(), PPTX_MIME, "update.pptx")

    assert "Slide 1:" in text
    assert "Quarterly project update" in text


def test_xlsx_and_pptx_are_allowed_upload_types():
    assert FileValidator.validate_filename("budget.xlsx")[0] is True
    assert FileValidator.validate_filename("update.pptx")[0] is True
    assert FileValidator.validate_mime_type(XLSX_MIME)[0] is True
    assert FileValidator.validate_mime_type(PPTX_MIME)[0] is True
