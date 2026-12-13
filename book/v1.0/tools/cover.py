"""大榕书 · 榕下共读。封一和出血版共用图版，画布每 10 个单位为 1 毫米。"""
import argparse
import base64
from pathlib import Path
import subprocess
from lxml import etree as ET

ART = Path(__file__).resolve().parents[1] / 'art'
SRC = ART / 'editable'
PAPER = '#FAF8F1'
JADE = '#103B33'
RED = '#B13424'
SERIF = 'Noto Serif CJK SC'
SANS = 'Noto Sans CJK SC'


def svg(width, height, box, title, body, desc=''):
    description = f'<desc>{desc}</desc>' if desc else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{width}" height="{height}" viewBox="{box}" role="img">\n'
            f'<title>{title}</title>{description}\n{body}\n</svg>\n')


def text(value, x, y, size, spacing=0, family=SERIF, weight=400, color=JADE, anchor='middle'):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" '
            f'text-anchor="{anchor}" font-size="{size}" letter-spacing="{spacing}" '
            f'fill="{color}">{value}</text>')


def parts(name):
    root = ET.parse(str(SRC / (name + '.svg'))).getroot()
    return [node for node in root if ET.QName(node).localname not in ('title', 'desc')]


def paths(nodes, keep_spacing=False):
    return ''.join(ET.tostring(node, encoding='unicode', with_tail=keep_spacing) for node in nodes)


def mark(x, y, scale=1, symbol=False):
    # 字标和图形共用母版。仅取组合内部的图元，略去独立文件的留白。
    group, = parts('cosp-mark')
    content = paths([g for g in group if not symbol or g.get('id') in
                     ('canopy', 'pillars', 'open-pages')])
    return f'<g transform="translate({x} {y}) scale({scale})">{content}</g>'


def seal(x, y, scale=1, inverse=False):
    group, = parts('cosp-seal-inverse' if inverse else 'cosp-seal')
    return f'<g transform="translate({x} {y}) scale({scale})">{paths(group)}</g>'


def illustration(x, y, width):
    # 嵌入原画，确保作为离线 HTML 的 img 或单独打开时显示同一棵树。
    png = base64.b64encode((ART / 'banyan.png').read_bytes()).decode('ascii')
    return (f'<image x="{x}" y="{y}" width="{width}" height="{width * 2 / 3:g}" '
            f'preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{png}"/>')


def institutions():
    def partner(name, x, y, width, vb):
        return (f'<g transform="translate({x} {y}) scale({width/vb})" fill="none">'
                + paths(parts(name), keep_spacing=True) + '</g>')
    body = (partner('cosp-openatom', 0, 0, 784, 602.03)
            + '<path d="M873 16V117" fill="none" stroke="#a7b7aa" stroke-width="2.5" stroke-linejoin="round"/>'
            + partner('singularity', 959, 19, 468, 256))
    # 保持双机构标识的原画幅、颜色和透明底。
    master = ('<svg xmlns="http://www.w3.org/2000/svg" width="1427" height="134" viewBox="0 0 1427 134">'
              '<title>开放原子国际开源基金会　奇点智能研究院</title>' + body + '</svg>')
    (SRC / 'institutions.svg').write_text(master, encoding='utf-8')
    return body


def covers():
    title = '开源通识读本 · 全球视野下的中国开源之路'
    desc = '大榕书。书页托起一棵榕树，树下两人共读。下方为开放原子国际开源基金会、奇点智能研究院标识。'
    body = '\n'.join([
        f'<rect x="-30" y="-30" width="2040" height="2860" fill="{PAPER}"/>',
        '<g id="title-block">', mark(776.64, 127.52, 1.12),
        text('开源通识读本', 1000, 574, 235, 17, SERIF, 700),
        text('China’s Open Source Primer', 991, 702, 70, 4, 'Liberation Serif'),
        text('全球视野下的中国开源之路', 997, 837, 51, 12, SANS, 500, '#945034'),
        '</g>',
        '<g id="banyan-print">' + illustration(121.5, 1060, 1737) + '</g>',
        '<g id="imprint">' + seal(1750, 1927, 0.855) + '</g>',
        '<g id="partner-marks" transform="translate(368 2520) scale(.872)">' + institutions() + '</g>',
    ])
    for name, bleed in [('cover', 0), ('cover-bleed', 3)]:
        w, h = 198 + 2 * bleed, 280 + 2 * bleed
        box = f'{-10*bleed} {-10*bleed} {w*10} {h*10}'
        (SRC / f'{name}.svg').write_text(svg(f'{w}mm', f'{h}mm', box, title, body, desc), encoding='utf-8')
    half = '\n'.join([
        mark(862, 482, 2, symbol=True),
        text('开源通识读本', 1000, 946, 120, 20, SERIF, 700),
        text('China’s Open Source Primer', 991, 1058, 47, 2, 'Liberation Serif'),
        text('全球视野下的中国开源之路', 995, 2546, 34, 7, SANS),
    ])
    (SRC / 'half-title.svg').write_text(svg('198mm', '280mm', '0 0 1980 2800',
                                           '开源通识读本 · 半扉', half), encoding='utf-8')


def raster(src, dest, width):
    subprocess.run(['inkscape', str(src), '-w', str(width), '-o', str(dest)], check=True)


def build(previews=True):
    covers()
    if previews:
        for stem, width in [('institutions', 2600), ('cover', 2500), ('cosp-mark', 1200)]:
            raster(SRC / f'{stem}.svg', ART / f'{stem}.png', width)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--art-only', action='store_true', help='只生成 SVG')
    args = parser.parse_args()
    build(previews=not args.art_only)
