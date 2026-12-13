"""保留源小榕 v0.1 提案，另导出源小白与源小榕 v0.2 视觉手册和教材素材。"""
from base64 import b64encode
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
PAGES = ('00-cover', '00-roles', '00-duo', '01-question', '02-practice')
WIDTHS = {
    'Xiaorong-COSP': 2240, 'Xiaorong-OpenAtom': 2240,
    'Xiaobai-Leaf': 2000, 'Xiaobai-Ask': 2000, 'Xiaobai-Share': 2000,
    'Duo-COSP': 2700, 'Duo-OpenAtom': 2700,
}
LINKS = {
    '79261': 'https://gitee.com/openharmony/docs/pulls/79261',
    'github.com/will-ww/COSP-Book/issues': 'https://github.com/will-ww/COSP-Book/issues',
}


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


def scope_ids(svg, prefix):
    """同一页可能放多个角色。图层、渐变、剪切路径与无障碍标签各自独立。"""
    names = {key: prefix + key for key in svg.xpath('//@id')}

    def reference(match):
        key = match[1]
        return f'url(#{names.get(key, key)})'

    for node in svg.iter('*'):
        for key, value in node.attrib.items():
            if key == 'id':
                value = names[value]
            elif key in ('aria-labelledby', 'aria-describedby'):
                value = ' '.join(names.get(s, s) for s in value.split())
            elif key in (HREF, 'href') and value.startswith('#'):
                value = '#' + names[value[1:]]
            elif 'url(' in value:
                value = re.sub(r'url\(#([^)]+)\)', reference, value)
            else:
                continue
            node.set(key, value)


def standalone_page(stem):
    """打包的版面可脱离仓库编辑。矢量保留图层，概念图内嵌原始 PNG 字节。"""
    source = ART / 'teaching' / f'{stem}.svg'
    page = ET.parse(str(source))
    for idx, image in enumerate(page.findall('.//{*}image'), 1):
        href = HREF if HREF in image.attrib else 'href'
        path = (source.parent / image.attrib[href]).resolve()
        if not path.is_relative_to(ART.parent) or path.suffix not in ('.png', '.svg'):
            raise ValueError(f'{source.name} 的插图应引用品牌目录里的 SVG 或 PNG，收到 {path}')
        if path.suffix == '.png':
            image.set(href, 'data:image/png;base64,' + b64encode(path.read_bytes()).decode('ascii'))
            continue
        svg = ET.parse(str(path)).getroot()
        scope_ids(svg, f'asset{idx}-')
        for key, value in image.attrib.items():
            if key != href:
                svg.set(key, value)
        image.getparent().replace(image, svg)
    ids = page.xpath('//@id')
    if len(ids) != len(set(ids)):
        raise ValueError(f'{source.name} 存在重复的 SVG 标识')
    target = OUT / source.name
    page.write(str(target), encoding='utf-8')
    return target


def normalize_text(pdf):
    # 部分字体在导出时将汉字映射到部首。修复复制、检索时的“源小榕”等词。
    def replace(match):
        code = int(match[2], 16)
        radicals = {0x2EC6: '角', 0x2ED3: '长', 0x2ED8: '青', 0x2EDC: '飞'}
        if 0x2F00 <= code <= 0x2FD5 or code in radicals:
            char = radicals.get(code, unicodedata.normalize('NFKC', chr(code)))
            return match[1] + f'{ord(char):04x}>'.encode()
        return match[0]

    for i in range(1, pdf.xref_length()):
        if pdf.xref_is_stream(i):
            raw = pdf.xref_stream(i)
            if b'begincmap' in raw:
                pdf.update_stream(i, re.sub(rb'(?m)^(<[0-9a-fA-F]+> <)([0-9a-fA-F]{4})>', replace, raw))


def add_links(page):
    for label, uri in LINKS.items():
        for rect in page.search_for(label):
            page.insert_link({'kind': fitz.LINK_URI, 'from': rect, 'uri': uri})


def build_legacy(assets):
    with ZipFile(OUT / '源小榕_矢量与透明图_v0.1.zip', 'w', ZIP_DEFLATED) as kit:
        kit.write(ART / '使用说明.md', '使用说明.md')
        for name in ('Xiaorong-COSP', 'Xiaorong-OpenAtom'):
            for item in assets[name]:
                kit.write(item, item.name)
    layouts = (LAYOUT / '01-portrait.svg', design_page(), LAYOUT / '03-classroom.svg')
    with fitz.open() as pdf:
        for layout in layouts:
            with fitz.open(export(layout, '.pdf')) as page:
                pdf.insert_pdf(page)
        normalize_text(pdf)
        pdf.set_metadata({'title': '源小榕 · 《开源通识读本》吉祥物提案', 'subject': '大榕书 · 榕下共读  v0.1'})
        pdf.set_toc([[1, ET.parse(str(path)).findtext('{*}title'), i] for i, path in enumerate(layouts, 1)])
        add_links(pdf[-1])
        pdf.save(OUT / '源小榕_大榕书吉祥物提案_v0.1.pdf', garbage=4, deflate=True)


def teaching_guide(layouts):
    guide = OUT / '大榕书_源小白与源小榕_视觉手册_v0.2.pdf'
    toc = []
    with fitz.open() as pdf:
        for i, path in enumerate(layouts, 1):
            title = ET.parse(str(path)).findtext('{*}title') or path.stem
            toc.append([1, title, i])
            with fitz.open(export(path, '.pdf')) as page:
                pdf.insert_pdf(page)
        normalize_text(pdf)
        pdf.set_metadata({'title': '大榕书 · 源小白与源小榕', 'subject': '《开源通识读本》视觉手册 v0.2'})
        pdf.set_toc(toc)
        # 单页练习也保留可选择的文字和原生矢量，不通过页面截图转存。
        for i, path in enumerate(layouts):
            if path.stem.startswith('00-'):
                continue
            add_links(pdf[i])
            pdf[i].get_pixmap(matrix=fitz.Matrix(2, 2)).save(path.with_suffix('.png'))
            with fitz.open() as sheet:
                sheet.insert_pdf(pdf, from_page=i, to_page=i)
                sheet.set_metadata({'title': toc[i][1]})
                sheet.save(path.with_suffix('.pdf'), garbage=4, deflate=True)
        pdf.save(guide, garbage=4, deflate=True)
    return guide


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    assets = {}
    for stem, width in WIDTHS.items():
        source = ART / f'{stem}.svg'
        assets[stem] = source, export(source, '.png', '-w', str(width)), export(source, '.pdf')
    build_legacy(assets)
    layouts = [standalone_page(name) for name in PAGES]
    guide = teaching_guide(layouts)
    with ZipFile(OUT / '大榕书_源小白与源小榕_教材素材_v0.2.zip', 'w', ZIP_DEFLATED) as kit:
        kit.write(guide, guide.name)
        for name in ('教材使用说明.md', 'concept/Xiaobai.png', 'concept/Duo.png'):
            kit.write(ART / name, name)
        for files in assets.values():
            for item in files:
                kit.write(item, item.name)
        for path in layouts:
            kit.write(path, 'teaching/' + path.name)
            if not path.stem.startswith('00-'):
                kit.write(path.with_suffix('.pdf'), f'teaching/{path.stem}.pdf')
    print('已导出至', OUT)


if __name__ == '__main__':
    build()
