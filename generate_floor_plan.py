from pathlib import Path
import math

import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm


ROOT = Path(__file__).resolve().parent
DELIVERABLES = ROOT / "deliverables"
DELIVERABLES.mkdir(exist_ok=True)

DOC = ezdxf.new("R2018")
DOC.units = ezdxf.units.MM
MSP = DOC.modelspace()

LAYERS = {
    "A-WALL-EXT": (7, "CONTINUOUS"),
    "A-WALL-INT": (3, "CONTINUOUS"),
    "A-DOOR": (1, "CONTINUOUS"),
    "A-WINDOW": (5, "CONTINUOUS"),
    "A-DIM": (2, "CONTINUOUS"),
    "A-TEXT": (7, "CONTINUOUS"),
    "A-FURN": (8, "CONTINUOUS"),
    "A-TITLE": (6, "CONTINUOUS"),
}
for name, (color, linetype) in LAYERS.items():
    if linetype not in DOC.linetypes:
        DOC.linetypes.add(linetype)
    DOC.layers.add(name, color=color, linetype=linetype)


def solid(points, layer):
    return MSP.add_lwpolyline(points, close=True, dxfattribs={"layer": layer})


def line(p1, p2, layer):
    return MSP.add_line(p1, p2, dxfattribs={"layer": layer})


def text(pos, value, height, layer="A-TEXT", rotation=0):
    MSP.add_text(
        value,
        dxfattribs={
            "layer": layer,
            "height": height,
            "rotation": rotation,
            "insert": pos,
        },
    )


# Dimensions are in millimetres. Overall building: 9000 x 12000.
W, D = 9000, 12000
EXT, INT = 150, 114

# Exterior walls represented as 150 mm wide solid strips.
solid([(0, 0), (W, 0), (W, EXT), (0, EXT)], "A-WALL-EXT")
solid([(0, D - EXT), (W, D - EXT), (W, D), (0, D)], "A-WALL-EXT")
solid([(0, 0), (EXT, 0), (EXT, D), (0, D)], "A-WALL-EXT")
solid([(W - EXT, 0), (W, 0), (W, D), (W - EXT, D)], "A-WALL-EXT")

# Interior partitions:
# Lower: living left and kitchen right.
solid([(4500 - INT / 2, 150), (4500 + INT / 2, 150),
       (4500 + INT / 2, 4000), (4500 - INT / 2, 4000)], "A-WALL-INT")
# Upper: bedrooms separated vertically and bath/kitchen zone separated.
solid([(150, 4000), (4500 - 900, 4000),
       (4500 - 900, 4000 + INT), (150, 4000 + INT)], "A-WALL-INT")
solid([(4500 + 900, 4000), (8850, 4000),
       (8850, 4000 + INT), (4500 + 900, 4000 + INT)], "A-WALL-INT")
solid([(4500 - INT / 2, 4000), (4500 + INT / 2, 4000),
       (4500 + INT / 2, 11850), (4500 - INT / 2, 11850)], "A-WALL-INT")
solid([(4500, 8000 - INT / 2), (8850, 8000 - INT / 2),
       (8850, 8000 + INT / 2), (4500, 8000 + INT / 2)], "A-WALL-INT")

# Door symbols: threshold, leaf, and swing arc.
def door(x1, y1, x2, y2, radius, layer="A-DOOR"):
    line((x1, y1), (x2, y2), layer)
    center = (x1, y1)
    end = (x2, y2)
    dx, dy = end[0] - center[0], end[1] - center[1]
    length = math.hypot(dx, dy)
    if length:
        angle = math.degrees(math.atan2(dy, dx))
        MSP.add_arc(center=center, radius=radius, start_angle=angle,
                    end_angle=angle + 90, dxfattribs={"layer": layer})


# Doors (openings are schematic representations).
door(3300, 4000, 3300, 4900, 900)
door(4500, 4000, 5400, 4000, 900)
door(4500, 8000, 5400, 8000, 900)
# Main entrance in south exterior wall.
line((3900, 0), (4800, 0), "A-DOOR")
door(3900, 150, 3900, 1050, 900)

# Window symbols on exterior walls.
def window_horizontal(x1, x2, y):
    line((x1, y - 75), (x2, y - 75), "A-WINDOW")
    line((x1, y + 75), (x2, y + 75), "A-WINDOW")
    line((x1, y), (x2, y), "A-WINDOW")


def window_vertical(x, y1, y2):
    line((x - 75, y1), (x - 75, y2), "A-WINDOW")
    line((x + 75, y1), (x + 75, y2), "A-WINDOW")
    line((x, y1), (x, y2), "A-WINDOW")


window_horizontal(900, 2400, 75)
window_horizontal(6000, 7500, 75)
window_horizontal(900, 2400, 11925)
window_horizontal(6000, 7500, 11925)
window_vertical(75, 5500, 7000)
window_vertical(8925, 5500, 7000)

# Room labels.
text((2250, 2300), "LIVING AREA", 300)
text((6750, 2300), "KITCHEN", 300)
text((2250, 5900), "BEDROOM 1", 300)
text((6750, 9900), "BEDROOM 2", 300)
text((6750, 5900), "BATHROOM", 300)
text((6750, 3900), "HALL", 240)

# Simple furniture/layout representations.
def rect(cx, cy, w, h, layer="A-FURN"):
    solid([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
           (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], layer)


# Living sofa/table, kitchen counter, beds, bath fixtures.
rect(2250, 1500, 1800, 600)
line((1350, 1200), (3150, 1200), "A-FURN")
rect(2250, 3200, 900, 500)
rect(6750, 3000, 250, 2200)
rect(2250, 10000, 2600, 1800)
rect(6750, 10300, 2600, 1800)
rect(6750, 5800, 1400, 900)
rect(6750, 4400, 1200, 600)

# Overall and room dimensions.
for y in (-900, -1500):
    line((0, y), (W, y), "A-DIM")
    line((0, y - 150), (0, y + 150), "A-DIM")
    line((W, y - 150), (W, y + 150), "A-DIM")
text((4000, -1150), "9000", 220, "A-DIM")
text((4000, -1750), "9.00 m overall", 220, "A-DIM")
for x in (-900, -1500):
    line((x, 0), (x, D), "A-DIM")
    line((x - 150, 0), (x + 150, 0), "A-DIM")
    line((x - 150, D), (x + 150, D), "A-DIM")
text((-1150, 5600), "12000", 220, "A-DIM", 90)

DOC.saveas(DELIVERABLES / "Residential_House_Floor_Plan.dxf")


# PDF layout (A3 landscape), plan at 1:100.
PDF_PATH = DELIVERABLES / "Residential_House_Floor_Plan.pdf"
PAGE_W, PAGE_H = A3
c = canvas.Canvas(str(PDF_PATH), pagesize=A3)
c.setTitle("Residential House Floor Plan")


def pdf_line(x1, y1, x2, y2, width=0.25):
    c.setLineWidth(width)
    c.line(x1 * mm, y1 * mm, x2 * mm, y2 * mm)


def pdf_rect(x1, y1, x2, y2, width=0.25):
    c.setLineWidth(width)
    c.rect(x1 * mm, y1 * mm, (x2 - x1) * mm, (y2 - y1) * mm)


def pdf_text(x, y, value, size=3):
    c.setFont("Helvetica", size)
    c.drawString(x * mm, y * mm, value)


# 1:100 plan = 90 mm x 120 mm.
px, py = 25, 115
c.setStrokeColorRGB(0, 0, 0)

# Exterior and partitions (scale 100:1).
for x1, y1, x2, y2 in [
    (0, 0, 9, 0.15), (0, 11.85, 9, 12),
    (0, 0, 0.15, 12), (8.85, 0, 9, 12),
    (4.443, 0.15, 4.557, 4), (0.15, 4, 3.6, 4.114),
    (5.4, 4, 8.85, 4.114), (4.443, 4, 4.557, 11.85),
    (4.5, 7.943, 8.85, 8.057),
]:
    pdf_rect(px + x1, py + y1, px + x2, py + y2)

# Doors and windows shown as simplified symbols.
for x1, y1, x2, y2 in [
    (3.9, 0.15, 4.8, 0.15), (4.5, 4.0, 5.4, 4.0),
    (4.5, 8.0, 5.4, 8.0),
]:
    pdf_line(px + x1, py + y1, px + x2, py + y2)

for x in (0.9, 6.0):
    pdf_line(px + x, py + 0.075, px + x + 1.5, py + 0.075)
    pdf_line(px + x, py + 11.925, px + x + 1.5, py + 11.925)

# Room labels.
for x, y, label in [
    (2.25, 2.3, "LIVING AREA"), (6.75, 2.3, "KITCHEN"),
    (2.25, 5.9, "BEDROOM 1"), (6.75, 9.9, "BEDROOM 2"),
    (6.75, 5.9, "BATHROOM"), (6.75, 3.9, "HALL"),
]:
    c.setFont("Helvetica-Bold", 3)
    c.drawCentredString((px + x) * mm, (py + y) * mm, label)

# Overall dimensions.
pdf_line(px, py - 8, px + 9, py - 8)
pdf_line(px, py - 8.6, px + 9, py - 8.6)
pdf_text(px + 3.7, py - 9.7, "9000  (9.00 m)")
pdf_line(px - 8, py, px - 8, py + 12)
pdf_text(px - 12, py + 5.2, "12000  (12.00 m)", 3)

# Title block.
tx, ty, tw, th = 140, 25, 245, 55
pdf_rect(tx, ty, tx + tw, ty + th)
pdf_line(tx, ty + 18, tx + tw, ty + 18)
pdf_line(tx, ty + 36, tx + tw, ty + 36)
pdf_line(tx + 170, ty, tx + 170, ty + th)
c.setFont("Helvetica-Bold", 10)
c.drawString((tx + 8) * mm, (ty + 41) * mm, "RESIDENTIAL HOUSE - FLOOR PLAN")
c.setFont("Helvetica", 6)
pdf_text(tx + 8, ty + 28, "Project: CodeAlpha 2D Floor Planner")
pdf_text(tx + 8, ty + 10, "Drawing: A-101")
pdf_text(tx + 178, ty + 41, "SCALE")
c.setFont("Helvetica-Bold", 8)
c.drawCentredString((tx + 207) * mm, (ty + 30) * mm, "1:100")
c.setFont("Helvetica", 6)
pdf_text(tx + 178, ty + 20, "Date: 2026-12-23")
pdf_text(tx + 178, ty + 10, "Drawn by: __________")

c.setFont("Helvetica", 7)
c.drawString(25 * mm, 15 * mm, "Notes: DXF units are millimetres. Verify wall openings, egress, structure, and code compliance before construction.")
c.save()

print(f"Created {DELIVERABLES / 'Residential_House_Floor_Plan.dxf'}")
print(f"Created {PDF_PATH}")
