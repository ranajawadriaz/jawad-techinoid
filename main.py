# main.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from PyPDF2 import PdfReader, PdfWriter
import tempfile, os, io
from gemini import humanize_text
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

app = FastAPI(title='Jawad-Techinoid')

def write_multiline_text(c, text, x=50, y=750, max_width=500, line_height=14):
    """
    Utility: Writes multi-line text into PDF with word wrapping.
    """
    from reportlab.pdfbase.pdfmetrics import stringWidth

    words = text.split(" ")
    line = ""
    for word in words:
        test_line = f"{line} {word}".strip()
        if stringWidth(test_line, "Helvetica", 12) <= max_width:
            line = test_line
        else:
            c.drawString(x, y, line)
            y -= line_height
            line = word
    if line:
        c.drawString(x, y, line)


@app.post("/edit-pdf/")
async def edit_pdf(file: UploadFile = File(...), prompt: str = Form(...)):
    """
    Accepts a PDF and a text prompt, sends content to Gemini,
    writes humanized content into a new PDF with proper formatting.
    """

    # Save uploaded PDF temporarily
    temp_in = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    temp_in.write(await file.read())
    temp_in.close()

    reader = PdfReader(temp_in.name)
    writer = PdfWriter()

    for page in reader.pages:
        text = page.extract_text()

        if not text:
            writer.add_page(page)
            continue

        # Gemini-edited text
        new_text = humanize_text(text, prompt)

        # Write to new PDF page with wrapping
        packet = io.BytesIO()
        c = canvas.Canvas(packet, pagesize=letter)

        # Big heading if it starts with "CHAPTER"
        if new_text.startswith("CHAPTER"):
            c.setFont("Helvetica-Bold", 18)
            first_line, *rest = new_text.split("\n", 1)
            c.drawString(50, 750, first_line)
            c.setFont("Helvetica", 12)
            if rest:
                write_multiline_text(c, rest[0], x=50, y=720)
        else:
            c.setFont("Helvetica", 12)
            write_multiline_text(c, new_text, x=50, y=750)

        c.save()
        packet.seek(0)

        modified_reader = PdfReader(packet)
        writer.add_page(modified_reader.pages[0])

    # Save output
    temp_out = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    with open(temp_out.name, "wb") as f_out:
        writer.write(f_out)

    return FileResponse(
        temp_out.name,
        media_type="application/pdf",
        filename="edited_document.pdf",
    )
