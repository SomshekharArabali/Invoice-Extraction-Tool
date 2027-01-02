"""Creates made-up test invoices and their correct answers in samples/."""
import io
import json
import random
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFilter

OUT = Path("samples")


def case(file, vendor, number, day, lines, tax, total, expect, shown_date=None,
         kind="pdf", discount=None):
    subtotal = sum(q * p for _, q, p in lines)
    truth = {
        "vendor": vendor, "invoice_number": number, "invoice_date": day,
        "currency": "GBP",
        "line_items": [[str(q), f"{p:.2f}", f"{q * p:.2f}"] for _, q, p in lines],
        "subtotal": f"{subtotal:.2f}", "discount": discount,
        "tax": f"{tax:.2f}", "total": f"{total:.2f}",
    }
    y, m, d = day.split("-")
    head = [vendor] + ([f"Invoice number: {number}"] if number else [])
    head += [f"Invoice date: {shown_date or f'{d}/{m}/{y}'}", "Currency: GBP", ""]
    body = [f"{name}    {q} x {p:.2f}    {q * p:.2f}" for name, q, p in lines]
    foot = ["", f"Subtotal    {subtotal:.2f}"]
    foot += [f"Discount    {discount}"] if discount else []
    foot += [f"VAT    {tax:.2f}", f"Total    {total:.2f}"]
    return dict(file=file, truth=truth, expect=expect, kind=kind,
                pages=[head + body, foot] if kind == "multipage" else [head + body + foot])


CASES = [
    case("01_clean.pdf", "Northside Office Supplies Ltd", "INV-1042", "2026-12-15",
         [("Printer paper", 10, 4.5), ("Pens", 5, 2)], 11, 66, "Checks passed"),
    case("02_wrong_total.pdf", "Harbour Cleaning Services", "HC-889", "2026-11-02",
         [("Office cleaning", 4, 80)], 64, 438, "Validation failed"),
    case("03_no_number.pdf", "Greenfield Gardening", None, "2026-10-20",
         [("Grass cutting", 3, 55)], 33, 198, "Needs review"),
    case("04_two_pages_discount.pdf", "Apex Electrical Ltd", "AE/2026/0417", "2026-09-09",
         [("Cable reel", 6, 37.5), ("Sockets", 40, 3.25), ("Labour hours", 12, 42)],
         163.8, 982.8, "Checks passed", kind="multipage", discount="40.00"),
    case("05_ambiguous_date.pdf", "Bright Print Co", "BP-3301", "2026-04-03",
         [("Leaflets", 2000, 0.06)], 24, 144, "Checks passed", shown_date="03/04/2026"),
    case("06_tilted_photo.jpg", "Riverside Catering", "RC-5567", "2026-12-01",
         [("Lunch trays", 25, 6.4)], 32, 192, "Needs review", kind="photo"),
    case("07_poor_scan.png", "Castle Security Ltd", "CS-80138", "2026-08-18",
         [("Guard hours", 38, 18.75)], 142.5, 855, "Needs review", kind="scan"),
    case("08_duplicate.pdf", "NORTHSIDE OFFICE SUPPLIES LIMITED", "inv 1042",
         "2026-12-15", [("Printer paper", 10, 4.5), ("Pens", 5, 2)], 11, 66,
         "Duplicate suspected"),
]


def build(c):
    with pymupdf.open() as pdf:
        for lines in c["pages"]:
            pdf.new_page().insert_text((72, 72), "\n".join(lines), fontsize=13)
        if c["kind"] in ("pdf", "multipage"):
            pdf.save(OUT / c["file"])
            return
        png = pdf[0].get_pixmap(dpi=150, clip=pymupdf.Rect(0, 0, 450, 400)).tobytes("png")
    image = Image.open(io.BytesIO(png)).convert("L")
    if c["kind"] == "photo":
        image = image.rotate(9, expand=True, fillcolor=110).filter(ImageFilter.GaussianBlur(1))
        image.save(OUT / c["file"], quality=45)
        return
    small = image.resize((image.width // 3, image.height // 3))
    draw = ImageDraw.Draw(small)
    random.seed(1)
    for _ in range(2500):
        draw.point((random.randrange(small.width), random.randrange(small.height)),
                   fill=random.randrange(40, 200))
    small.rotate(-2, fillcolor=255).save(OUT / c["file"])


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for c in CASES:
        build(c)
    answers = [{k: c[k] for k in ("file", "truth", "expect")} for c in CASES]
    (OUT / "expected.json").write_text(json.dumps(answers, indent=2))
    print(f"Created {len(CASES)} test invoices in {OUT}/")
