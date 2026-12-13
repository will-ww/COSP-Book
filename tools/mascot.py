"""从源小榕的两份矢量稿和三张提案版面导出 PDF 与课件素材包。"""
from pathlib import Path
import re
import subprocess
import unicodedata
from zipfile import ZIP_DEFLATED, ZipFile

import fitz
from lxml import etree as ET

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'brand/mascot'
LAYOUT = ART / 'proposal'
OUT = ROOT / 'build/mascot'
HREF = '{http://www.w3.org/1999/xlink}href'


def export(source, suffix, *options):
    target = OUT / (source.stem + suffix)
    subprocess.run(['inkscape', str(source), *options, '-o', str(target)], check=True)
    return target


def design_page():
    # 以内嵌矢量替换版面的外链角色，避免把领扣栅格化。
    page = ET.parse(str(LAYOUT / '02-design.svg'))
    image, = page.xpath('//*[@id="character"]')
    character = ET.parse(str(LAYOUT / image.get(HREF))).getroot()
    image.getparent().replace(image, character)
    target = OUT / '02-design.svg'
    page.write(str(target), encoding='utf-8')
    return target


def normalize_text(pdf):
    # 部分字体在导出时将汉字映射到部首。修复复制、检索时的“源小榕”等词。
    def replace(match):
        code = int(match[2], 16)
        if 0x2F00 <= code <= 0x2FD5 or code in (0x2EC6, 0x2ED8):
            char = {0x2EC6: '角', 0x2ED8: '青'}.get(code, unicodedata.normalize('NFKC', chr(code)))
            return match[1] + f'{ord(char):04x}>'.encode()
        return match[0]

    for i in range(1, pdf.xref_length()):
        if pdf.xref_is_stream(i):
            raw = pdf.xref_stream(i)
            if b'begincmap' in raw:
                pdf.update_stream(i, re.sub(rb'(?m)^(<[0-9a-fA-F]+> <)([0-9a-fA-F]{4})>', replace, raw))


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUT / '源小榕_矢量与透明图_v0.1.zip', 'w', ZIP_DEFLATED) as kit:
        kit.write(ART / '使用说明.md', '使用说明.md')
        for name in ('Xiaorong-COSP.svg', 'Xiaorong-OpenAtom.svg'):
            svg = ART / name
            for item in (svg, export(svg, '.png', '-w', '2240'), export(svg, '.pdf')):
                kit.write(item, item.name)
    layouts = (LAYOUT / '01-portrait.svg', design_page(), LAYOUT / '03-classroom.svg')
    with fitz.open() as pdf:
        for layout in layouts:
            with fitz.open(export(layout, '.pdf')) as page:
                pdf.insert_pdf(page)
        normalize_text(pdf)
        pdf.set_metadata({'title': '源小榕 · 《开源通识读本》吉祥物提案', 'subject': '大榕书 · 榕下共读  v0.1'})
        pdf.set_toc([[1, ET.parse(str(path)).findtext('{*}title'), i] for i, path in enumerate(layouts, 1)])
        last = pdf[-1]
        for rect in last.search_for('79261'):
            last.insert_link({'kind': fitz.LINK_URI, 'from': rect,
                              'uri': 'https://gitee.com/openharmony/docs/pulls/79261'})
        pdf.save(OUT / '源小榕_大榕书吉祥物提案_v0.1.pdf', garbage=4, deflate=True)
    print('已导出至', OUT)


if __name__ == '__main__':
    build()
