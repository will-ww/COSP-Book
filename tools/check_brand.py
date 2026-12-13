"""检查 GitHub 上的图版与本地样书源是否一致。直接运行，无需先生成 PDF。"""
from base64 import b64decode
from pathlib import Path
import re
from lxml import etree as ET, html
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'book/v1.0'
ART = BOOK / 'art'
SVG = ART / 'editable'
BRAND = ROOT / 'brand'
APP = BRAND / 'applications'
ID = BRAND / 'identity'
HREF = '{http://www.w3.org/1999/xlink}href'


def root(path):
    return ET.parse(str(path)).getroot()


def check_art(path, width, height):
    doc = root(path)
    assert (doc.get('width'), doc.get('height')) == (f'{width}mm', f'{height}mm'), path
    images = doc.findall('.//{*}image')
    assert len(images) == 1, path
    prefix, payload = images[0].get(HREF).split(',', 1)
    assert prefix == 'data:image/png;base64'
    assert b64decode(payload, validate=True) == (ART / 'banyan.png').read_bytes(), path
    return doc


def check_covers():
    trim = check_art(SVG / 'cover.svg', 198, 280)
    bleed = check_art(SVG / 'cover-bleed.svg', 204, 286)
    assert trim.get('viewBox') == '0 0 1980 2800'
    assert bleed.get('viewBox') == '-30 -30 2040 2860'
    assert [ET.tostring(x) for x in trim] == [ET.tostring(x) for x in bleed]
    assert trim.xpath('//*[@id="imprint"]//*[@aria-label="大榕书"]')
    assert len(trim.xpath('//*[@id="canopy"]//*[local-name()="path"]')) == 6
    for key in ('cosp-mark', 'institutions'):
        target = 'title-block' if key == 'cosp-mark' else 'partner-marks'
        assert trim.xpath(f'//*[@id="{target}"]//@d') == root(SVG / f'{key}.svg').xpath('//@d')
    for key in ['cover', 'cover-bleed', 'half-title', 'institutions']:
        template = '01-cover' if key == 'cover' else key
        assert (SVG / f'{key}.svg').read_bytes() == (BRAND / f'templates/{template}.svg').read_bytes()
    for name in ['openatom', 'singularity']:
        source = 'cosp-openatom' if name == 'openatom' else name
        assert (SVG / f'{source}.svg').read_bytes() == (BRAND / f'partners/{name}.svg').read_bytes()


def check_applications():
    for name in ('mark', 'icon', 'seal', 'seal-inverse'):
        assert (SVG / f'cosp-{name}.svg').read_bytes() == (ID / f'{name}.svg').read_bytes()
    for name in ('mark', 'symbol'):
        original = root(ID / f'{name}.svg')
        for alt in ('mono', 'dark', 'reverse'):
            assert original.xpath('//@d') == root(ID / f'{name}-{alt}.svg').xpath('//@d')
    assert (ART / 'cosp-mark.png').read_bytes() == (ID / 'mark.png').read_bytes()
    front = check_art(APP / 'bookmark-front.svg', 55, 168)
    back = root(APP / 'bookmark-back.svg')
    assert front.get('viewBox') == back.get('viewBox') == '0 0 550 1680'
    assert '我的改法' in ''.join(back.itertext())
    with Image.open(APP / 'share.png') as img:
        assert img.size == (1200, 630)
    for path in [*BRAND.rglob('*.png'), *BRAND.glob('*.jpg'), ART / 'cover.png']:
        with Image.open(path) as img:
            img.verify()


def check_mascot():
    base = BRAND / 'mascot'
    symbol = root(ID / 'symbol.svg')
    emblem = root(BRAND / 'partners/openatom.svg').find('{*}path')
    for variant in ('COSP', 'OpenAtom'):
        stem = base / ('Xiaorong-' + variant)
        doc = root(stem.with_suffix('.svg'))
        assert doc.get('viewBox') == '0 0 1120 1400'
        assert not doc.findall('.//{*}image')
        badge, = doc.xpath('//*[@id="badge-art"]')
        paths = badge.findall('.//{*}path')
        if variant == 'OpenAtom':
            assert len(paths) == 1 and paths[0].attrib == emblem.attrib
        else:
            for attr in ('d', 'fill'):
                assert badge.xpath('.//@' + attr) == symbol.xpath('.//@' + attr)
        with Image.open(stem.with_suffix('.png')) as image:
            assert image.size == (2240, 2800)
            assert image.getchannel('A').getextrema() == (0, 255)
    layouts = sorted((base / 'proposal').glob('0*.svg'))
    assert len(layouts) == 3
    for path in layouts:
        image, = root(path).findall('.//{*}image')
        assert (path.parent / image.get(HREF)).is_file(), path


def check_companions():
    base = BRAND / 'mascot'
    for action in ('Ask', 'Leaf', 'Share'):
        stem = base / ('Xiaobai-' + action)
        bird = root(stem.with_suffix('.svg'))
        assert bird.get('viewBox') == '0 0 1000 900'
        assert bird.xpath('//*[@id="b-brow"]')
        assert bool(bird.xpath('//*[@id="b-bookmark"]')) == (action != 'Ask')
        check_character(stem, bird, (2000, 1800))
    for variant in ('COSP', 'OpenAtom'):
        stem = base / ('Duo-' + variant)
        duo = root(stem.with_suffix('.svg'))
        assert duo.get('viewBox') == '0 0 1800 1400'
        assert duo.xpath('//*[@id="visitor"]//*[@id="b-bookmark"]')
        single = root(base / f'Xiaorong-{variant}.svg')
        badge = '//*[@id="badge-art"]//*[local-name()="path"]'
        assert [p.attrib for p in single.xpath(badge)] == [p.attrib for p in duo.xpath(badge)]
        check_character(stem, duo, (2700, 2100))
    for name in ('00-cover', '00-roles', '00-duo', '01-question', '02-practice'):
        path = base / 'teaching' / f'{name}.svg'
        doc = root(path)
        assert (doc.get('width'), doc.get('height')) == ('198mm', '280mm')
        assert doc.findall('.//{*}text') and doc.findall('.//{*}image')
        for image in doc.findall('.//{*}image'):
            assert (path.parent / image.get(HREF)).is_file(), path
        if not name.startswith('00-'):
            assert path.with_suffix('.png').is_file()


def check_character(stem, doc, size):
    ids = doc.xpath('//@id')
    assert len(ids) == len(set(ids)) and not doc.findall('.//{*}image'), stem
    for ref in re.findall(r'url[(]#([^)]+)[)]', ET.tostring(doc, encoding='unicode')):
        assert ref in ids, (stem, ref)
    with Image.open(stem.with_suffix('.png')) as image:
        assert image.size == size and image.getchannel('A').getextrema() == (0, 255)
        left, top, right, bottom = image.getchannel('A').getbbox()
        assert 0 < left < right < size[0] and 0 < top < bottom < size[1], stem


def check_readers():
    for name in ('index', 'plan'):
        doc = html.parse(str(BOOK / f'{name}.html'))
        for path in doc.xpath('//img/@src|//link/@href'):
            assert (BOOK / path).is_file(), path
        assert doc.xpath('//link[@rel="icon"]/@href') == ['art/editable/cosp-icon.svg']
    for path in (BOOK / 'index.html', BOOK / '卷首与第一章.md'):
        content = path.read_text(encoding='utf-8')
        assert all(x in content for x in ['大榕书', 'art/cosp-mark.png', 'art/cover.png'])
        assert '书页和地球' not in content
    for path in (BRAND / 'README.md', BRAND / 'mascot/README.md',
                 BOOK / 'README.md', BOOK / 'rights/使用说明.md'):
        md = path.read_text(encoding='utf-8')
        for href in re.findall(r'\]\(([^)]+)\)|(?:src|href|srcset)="([^"]+)"', md):
            url = ''.join(href).split('#')[0]
            if url and not url.startswith('https://'):
                assert (path.parent / url).exists(), url


if __name__ == '__main__':
    check_covers()
    check_applications()
    check_mascot()
    check_companions()
    check_readers()
    print('大榕书 · 封面与出血、机构原标、源小白与源小榕、教学样页、书签、阅读入口检查通过')
