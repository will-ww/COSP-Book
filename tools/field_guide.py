"""校验《开源游学记》离线课件，重建九页教学样册和教材素材包。"""
import argparse
import csv
import os
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree, html
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / 'brand/mascot/field-guide'
OUT = ROOT / 'build/field-guide'
INDEX = GUIDE / 'index.html'


def check():
    doc = html.parse(str(INDEX))
    pages = doc.xpath('//section')
    assert len(pages) == 9
    ids = [page.get('id') for page in pages]
    assert len(set(ids)) == 9
    assert all(link[1:] in ids for link in doc.xpath('//a[starts-with(@href,"#")]/@href'))
    with (GUIDE / '教材插图索引.csv').open(encoding='utf-8-sig', newline='') as file:
        names = [row['素材名'] for row in csv.DictReader(file)]
    assert len(set(names)) == len(names) == 7
    assert doc.xpath('//div[@class="hero"]/img/@src') == [f'PNG/{n}.png' for n in names]

    # 只打包课件所需的文件，跳过仓库导览和本地临时文件。
    files = {'index.html', 'layout.css', 'mark.svg', '使用说明与资料来源.md', '教材插图索引.csv'}
    for name in ['00-Gallery', *names, '08-Overview']:
        image = f'Cards/{name}.png'
        with Image.open(GUIDE / image) as im:
            assert im.size == (2400, 1350), image
            im.verify()
        files.add(image)
    pairs = doc.xpath('//section[@id="relations"]//main//img/@src')
    assert len(set(pairs)) == len(pairs) == 3
    for source in [*(f'SVG/{n}.svg' for n in names), *pairs]:
        path = Path(source)
        scene = path.parent == Path('SVG')
        assert path.parent == Path('Pairing') or scene, source
        preview = f'PNG/{path.stem}.png' if scene else path.with_suffix('.png').as_posix()
        with Image.open(GUIDE / preview) as im:
            assert im.size == ((1536, 1024) if scene else (2420, 350)), preview
            assert im.mode == 'RGBA' and im.getchannel('A').getextrema() == (0, 255), preview
        svg = etree.parse(str(GUIDE / source))
        layers = svg.xpath('/*/*[@*[local-name()="groupmode"]="layer"]/@id')
        if scene:
            assert layers == ['scene', 'book', 'brand'], source
        else:
            assert {'character', 'institution', 'explain'} <= set(layers), source
        for href in svg.xpath('//*[local-name()="image"]/@*[local-name()="href"]'):
            assert href.startswith('data:image/'), source
        files.update((source, preview))
    assert set(doc.xpath('//img/@src|//link/@href')) <= files
    assert len(files) == 34 and all((GUIDE / file).is_file() for file in files)
    print('已核对 7 幅场景、3 组关系图及 9 张课件图，共 34 个文件。')
    return doc, sorted(files)


def export_pdf(doc):
    import fitz
    from playwright.sync_api import sync_playwright

    with sync_playwright() as w:
        browser = w.chromium.launch(executable_path=os.getenv('CHROMIUM') or None)
        page = browser.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1.5)
        page.goto(INDEX.as_uri())
        page.emulate_media(media='print')
        page.evaluate('Promise.all([document.fonts.ready, ...Array.from(document.images, i => i.decode())])')
        data = page.pdf(prefer_css_page_size=True, print_background=True, tagged=True)
        browser.close()

    titles = ['开源游学记 · 七幅场景总览']
    for card in doc.xpath('//section[@class="card"]'):
        topic = card.xpath('.//div[@class="classification"]/text()')[0]
        titles.append(topic + ' · ' + card.findtext('.//div[@class="caption"]'))
    titles.append('三组基金会与项目关系')
    with fitz.open(stream=data, filetype='pdf') as pdf:
        assert len(pdf) == len(titles) == 9
        assert [link['page'] for link in pdf[0].get_links()] == list(range(1, 8))
        urls = {link['uri'] for p in pdf for link in p.get_links() if 'uri' in link}
        assert urls == set(doc.xpath('//a[starts-with(@href,"https:")]/@href'))
        pdf.set_toc([[1, title, n] for n, title in enumerate(titles, 1)])
        pdf.set_pagelayout('SinglePage')
        pdf.set_metadata({'title': '开源游学记 · 源小白与源小榕｜基金会与项目',
                          'author': '《开源通识读本》编写组', 'subject': '大榕书 · 七幅场景与三组关系图　教学试样'})
        pdf.save(OUT / '大榕书_开源游学记_基金会与项目.pdf', deflate=True, garbage=4)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只校验源文件，无需启动浏览器')
    args = parser.parse_args()
    guide, assets = check()
    if not args.check:
        OUT.mkdir(parents=True, exist_ok=True)
        export_pdf(guide)
        with ZipFile(OUT / '大榕书_开源游学记_教材素材包.zip', 'w', ZIP_DEFLATED) as archive:
            for item in assets:
                archive.write(GUIDE / item, 'COSP-Field-Guide/' + item)
        print('已导出至', OUT)
