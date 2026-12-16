"""Lay out US Letter visitor cards. Run in the repository root with ReportLab and Segno."""

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
import segno

url = "https://github.com/sriceumich/RoboticsBuilding"
cc = "https://creativecommons.org/licenses/by-nc/4.0/"
qr = segno.make_qr(url, error="m")
pdf = canvas.Canvas("models/print/Visitor_Cards.pdf", pagesize=letter, invariant=True, pageCompression=1)
pdf.setTitle("Ford Robotics Building | Visitor cards")
pdf.setAuthor("")
pdf.setCreator("RoboticsBuilding")
navy = "#00274C"
maize = "#ffcb05"


def line(text, x, y, size, color=navy, font="Helvetica", limit=231):
    assert pdf.stringWidth(text, font, size) <= limit, text
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font, size)
    pdf.drawString(x, y, text)


def card(title, kind, blurb):
    pdf.setFillColor(HexColor(navy))
    pdf.rect(0, 118, 252, 26, stroke=0, fill=1)
    pdf.setFillColor(HexColor(maize))
    pdf.rect(11, 127, 11, 8, stroke=0, fill=1)
    line("M I C H I G A N   R O B O T I C S", 28, 128.4, 7.6, "#ffffff", "Helvetica-Bold")
    line("ANN ARBOR", 194, 128.4, 7.2, maize, "Helvetica-Bold", 50)
    line(title, 11, 97, 13.9, navy, "Helvetica-Bold", 178)
    line(kind, 11, 84, 8.2, "#265473", "Helvetica-Bold", 174)
    for i, text in enumerate(blurb):
        line(text, 11, 70 - 10 * i, 8.3, "#233e53", limit=173)
    unit = 51 / len(qr.matrix)
    pdf.setFillColor(HexColor("#071c30"))
    for j, row in enumerate(qr.matrix):
        for i, cell in enumerate(row):
            if cell:
                pdf.rect(190 + i * unit, 106 - (j + 1) * unit, unit + 0.03, unit + 0.03, stroke=0, fill=1)
    pdf.linkURL(url, (185, 49, 247, 111), relative=1, thickness=0)
    pdf.setStrokeColor(HexColor("#c7d4e0"))
    pdf.setLineWidth(0.58)
    pdf.line(11, 44, 241, 44)
    line("Scan for the 3D models and print guide", 11, 27, 9.1, navy, "Helvetica-Bold")
    pdf.linkURL(url, (10, 24, 206, 37), relative=1, thickness=0)
    line("CC BY-NC 4.0   /   creativecommons.org/licenses/by-nc/4.0/", 11, 12, 7.55)
    pdf.linkURL(cc, (10, 9, 237, 21), relative=1, thickness=0)


for title, kind, blurb in [
    (
        "Ford Robotics Building",
        "1:600   /   NORTH CAMPUS",
        (
            "Follow the curve of the south windows.",
            "Twelve rows of sunshades wrap around",
            "the upper floors of this miniature.",
        ),
    ),
    (
        "Walk Lab Quadruped",
        "WALKING ROBOTICS   /   ROOM 1020",
        (
            "Look closely at the joints and sensors.",
            "This miniature is based on the yellow",
            "quadruped in the Ford Robotics Building Kit.",
        ),
    ),
]:
    for i in range(2):
        for j in range(5):
            pdf.saveState()
            pdf.translate(54 + 252 * i, 36 + 144 * j)
            card(title, kind, blurb)
            pdf.restoreState()
    pdf.setStrokeColor(HexColor("#7390a3"))
    pdf.setLineWidth(0.35)
    for x in (54, 306, 558):
        for y in (36, 756):
            pdf.line(x, y, x, y + (8 if y > 36 else -8))
    for y in range(36, 757, 144):
        for x in (54, 558):
            pdf.line(x, y, x + (8 if x > 54 else -8), y)
    pdf.showPage()
pdf.save()
