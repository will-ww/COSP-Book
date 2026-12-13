"""从书稿的 A 版图元生成书籍标志、共读书签和横版分享图。"""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'book/v1.0/tools'))
from cover import build as build_cover
from cover import ART, JADE, PAPER, RED, SANS, SERIF, SRC
from cover import illustration, mark, raster, seal, svg, text

IDENTITY = ROOT / 'brand/identity'
APPS = ROOT / 'brand/applications'


def save(path, body):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(body, encoding='utf-8')


def background(width, height, color=PAPER):
    return f'<rect width="{width}" height="{height}" fill="{color}"/>'


def palette(body, base, accent):
    return body.replace(JADE, base).replace(RED, accent)


def identity(previews):
    IDENTITY.mkdir(parents=True, exist_ok=True)
    for src, name in [('cosp-mark', 'mark'), ('cosp-icon', 'icon'),
                      ('cosp-seal', 'seal'), ('cosp-seal-inverse', 'seal-inverse')]:
        shutil.copyfile(SRC / (src + '.svg'), IDENTITY / (name + '.svg'))
    for stem, size, content in [
            ('mark', (401, 124), mark(10, 8)),
            ('symbol', (136, 116), mark(4, 4, symbol=True))]:
        w, h = size
        for suffix, base, accent in [('', JADE, RED), ('-mono', JADE, JADE),
                                     ('-reverse', '#FFFFFF', '#FFFFFF'),
                                     ('-dark', PAPER, '#F36B43')]:
            if stem == 'mark' and not suffix:
                continue
            title = '大榕书 · ' + ('榕树图形' if stem == 'symbol' else 'COSP 横式组合')
            save(IDENTITY / f'{stem}{suffix}.svg',
                 svg(w, h, f'0 0 {w} {h}', title, palette(content, base, accent)))
    body = (mark(8, 18, .92) + '<path d="M395 20V116" stroke="#96AFA1" stroke-width="2"/>'
            + text('开源通识读本', 436, 62, 49, 6, SERIF, 700, anchor='start')
            + text('China’s Open Source Primer', 438, 108, 29, 1, 'Liberation Serif', anchor='start'))
    save(IDENTITY / 'lockup.svg', svg(822, 136, '0 0 822 136', 'COSP · 中英文组合标志', body))
    if not previews:
        return
    for name, width in [('mark', 1200), ('symbol', 512), ('mark-dark', 1200),
                        ('icon', 64), ('lockup', 1644)]:
        if name == 'mark' and (ART / 'cosp-mark.png').exists():
            shutil.copyfile(ART / 'cosp-mark.png', IDENTITY / 'mark.png')
        else:
            raster(IDENTITY / (name+'.svg'), IDENTITY / (name+'.png'), width)


def bookmarks(previews):
    """正背共用成品尺寸 55 × 168 mm。背面留出手写空间。"""
    front = [
        background(550, 1680), mark(129, 84, .765),
        text('开源通识读本', 278, 267, 48, 5, SERIF, 700),
        illustration(24, 376, 502),
        *[text(ch, 275, 914 + 155*i, 134, 0, SERIF, 700) for i, ch in enumerate('大榕书')],
        '<path d="M205 1350H345" stroke="#B48748" stroke-width="3"/>',
        text('乘凉的人，也能', 277, 1466, 36, 3),
        text('撑起一片树荫。', 277, 1530, 36, 3)]
    back = [
        background(550, 1680), mark(55, 68, .7, symbol=True), seal(436, 56, .54),
        text('我来添一叶', 53, 313, 77, 1, SERIF, 700, anchor='start'),
        text('哪句话最难懂？', 57, 427, 41, 0, SERIF, 700, anchor='start'),
        text('记下页码，试着换个说法。', 57, 497, 34, 0, SANS, anchor='start'),
        '<path d="M57 577H493 M119 703H254" stroke="#709586" stroke-width="2"/>',
        text('第', 55, 700, 39, 0, SANS, anchor='start'),
        text('页', 277, 700, 39, 0, SANS, anchor='start'),
        text('原句', 57, 850, 40, 0, SERIF, 700, RED, 'start'),
        text('我的改法', 57, 1150, 40, 0, SERIF, 700, RED, 'start'),
        *[f'<path d="M57 {y}H493" stroke="#93ABA3" stroke-width="1.8"/>'
          for y in (943, 1035, 1243, 1335, 1427)],
        text('与同伴交换，读一读彼此的改法。', 275, 1575, 28, 0, SANS)]
    for side, label, body in [('front', '正面', front), ('back', '背面', back)]:
        target = APPS / f'bookmark-{side}.svg'
        save(target, svg('55mm', '168mm', '0 0 550 1680', '大榕书 · 共读书签' + label,
                         '\n'.join(body)))
        if previews:
            raster(target, target.with_suffix('.png'), 660)


def share():
    # 将图文排在独立区域。书印不遮挡树冠，书名保持可读。
    card = '\n'.join([
        background(1200, 630), mark(75, 76, .465),
        text('开源通识读本', 68, 265, 73, 4, SERIF, 700, anchor='start'),
        text('China’s Open Source Primer', 73, 321, 31, 1, 'Liberation Serif', anchor='start'),
        text('全球视野下的中国开源之路', 74, 385, 24, 3.2, SANS, 500, RED, 'start'),
        '<path d="M75 457H146" stroke="#B48748" stroke-width="2"/>',
        text('乘凉的人，也能撑起一片树荫。', 74, 530, 26, 1.3, SERIF, 400, JADE, 'start'),
        illustration(557, 122, 595), seal(1120, 438, .33)])
    with TemporaryDirectory() as tmp:
        src = Path(tmp) / 'share.svg'
        save(src, svg(1200, 630, '0 0 1200 630', '开源通识读本 · 大榕书', card))
        raster(src, APPS / 'share.png', 1200)


def build(previews=True):
    build_cover(previews)
    identity(previews)
    bookmarks(previews)
    if previews:
        share()


if __name__ == '__main__':
    build()
