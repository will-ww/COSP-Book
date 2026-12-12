"""Render the approved COSP cover and five editable interior plates for print and repository review."""
import argparse
import re
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
PLATES = [
    ("templates/01-cover.svg", "封面"),
    ("templates/title-page.svg", "扉页"),
    ("templates/02-chapter.svg", "拍照时的三层分工"),
    ("templates/03-evidence.svg", "从开源鸿蒙到两类产品"),
    ("templates/04-policy.svg", "公共投入与成果复用"),
    ("identity/specimen.svg", "机构署名与图解规范"),
]
STYLE = re.compile(r'(<style id="cosp-style">).*?(</style>)', re.DOTALL)
SOURCE_URL = "https://github.com/will-ww/COSP-Book/blob/main/docs/sources.md"
SOURCE_ANCHORS = {2: "camera", 3: "harmony", 4: "policy"}


def sync_styles():
    css = (BRAND / "tokens.css").read_text(encoding="utf-8").strip()
    for directory in ("identity", "templates"):
        for path in sorted((BRAND / directory).glob("*.svg")):
            original = path.read_text(encoding="utf-8")
            updated, count = STYLE.subn(
                lambda match: f"{match[1]}\n{css}\n{match[2]}", original
            )
            if count != 1:
                raise ValueError(f"Expected one embedded stylesheet in {path.name}")
            if updated != original:
                path.write_text(updated, encoding="utf-8")


def normalize_reader_text(book):
    # Cairo can give an ideograph and its radical the same visible glyph but
    # emit the radical in ToUnicode. Restore the characters used by the book.
    def map_glyph(match):
        char = chr(int(match[2], 16))
        if not 0x2E80 <= ord(char) <= 0x2FD5:
            return match[0]
        fallback = unicodedata.normalize("NFKC", char)
        unified = {"⻓": "长", "⻘": "青", "⼾": "户"}.get(char, fallback)
        return f"{match[1]}<{ord(unified):04x}>"

    mappings = set()
    for page in book:
        for font in page.get_fonts():
            kind, ref = book.xref_get_key(font[0], "ToUnicode")
            if kind == "xref":
                mappings.add(int(ref.split()[0]))
    for ref in mappings:
        cmap = book.xref_stream(ref).decode("ascii")
        def normalize_block(block):
            return re.sub(r"(?m)^(<[0-9a-fA-F]+>\s+)<([0-9a-fA-F]{4})>$",
                          map_glyph, block[0])
        normalized = re.sub(r"beginbfchar.*?endbfchar", normalize_block, cmap, flags=re.DOTALL)
        if normalized != cmap:
            book.update_stream(ref, normalized.encode("ascii"))


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    thumbs = []
    with tempfile.TemporaryDirectory() as tmp, fitz.open() as book:
        for idx, (name, title) in enumerate(PLATES):
            svg = BRAND / name
            export = Path(tmp) / f"plate-{idx}.pdf"
            subprocess.run(
                ["inkscape", str(svg), "--export-area-page", f"--export-filename={export}"],
                check=True,
            )
            with fitz.open(export) as plate:
                if len(plate) != 1:
                    raise ValueError(f"Expected one printed page for {name}")
                book.insert_pdf(plate)
            page = book[-1]
            if idx in SOURCE_ANCHORS:
                url = f"{SOURCE_URL}#{SOURCE_ANCHORS[idx]}"
                if not any(link.get("uri") == url for link in page.get_links()):
                    area = fitz.Rect(47, 727 if idx != 4 else 718, 514, 747 if idx != 4 else 740)
                    page.insert_link({"kind": fitz.LINK_URI, "from": area, "uri": url})
            pix = page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False)
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            if idx == 0:
                cover = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                Image.frombytes("RGB", (cover.width, cover.height), cover.samples).save(
                    out / "cover.jpg", quality=92, optimize=True, subsampling=0
                )
            image.thumbnail((420, 594), Image.Resampling.LANCZOS)
            thumbs.append(image)
        normalize_reader_text(book)
        book.set_toc([[1, title, n] for n, (_, title) in enumerate(PLATES, 1)])
        book.set_metadata({"title": "COSP · 开源通识读本视觉样页", "author": "COSP 编写组"})
        pdf = out / "COSP-visual-proof.pdf"
        temporary_pdf = Path(tmp) / "book.pdf"
        book.save(temporary_pdf, garbage=4, deflate=True)
        pdf.write_bytes(temporary_pdf.read_bytes())

    gallery = Image.new("RGB", (1324, 1236), "#D9DFD5")
    for idx, image in enumerate(thumbs):
        x = 16 + (idx % 3) * 436
        y = 16 + (idx // 3) * 610
        gallery.paste(image, (x, y))
    gallery.save(out / "preview.jpg", quality=88, optimize=True, subsampling=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Output directory")
    parser.add_argument("--sync-style", action="store_true", help="Refresh embedded SVG styles")
    options = parser.parse_args()
    if options.sync_style:
        sync_styles()
    build(options.out)


if __name__ == "__main__":
    main()
