"""Offline archive. Store the work directory outside the public repository."""
import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from convert import body_text, html_body, markdown_blocks, pdf_pages, pagetext, version_markdown, web_blocks

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / 'archive.json'
INDEX = 'COSP.jsonl'
META = 'id key title type state scope date url origin sha256'.split()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def ensure(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def private(root):
    path = root.resolve()
    ensure(path != HERE.parents[2] and HERE.parents[2] not in path.parents,
           '请选择公开仓库之外的本地工作目录')
    return path


def key_ok(key):
    return bool(re.fullmatch(r'[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*', key))


def store(root, meta, blocks, original=None):
    """Write a new version. Never silently replace existing source files."""
    root = private(root)
    item = {k: meta[k] for k in META}
    key = item['key']
    ensure(key_ok(key) and (key == item['id'] or key.startswith(item['id'] + '-')), '编号不匹配')
    ensure(blocks and sum(len(t.strip()) for _, t, _ in blocks) >= 60, '正文不足，需核查')
    md = version_markdown(item, blocks).encode()
    item['review'] = bool(meta.get('review', False))
    item['mdHash'] = digest(md)
    item['parts'] = [[loc, body_text(t), method] for loc, t, method in blocks]
    if original is not None:
        ensure(item['type'] == 'pdf' and digest(original) == item['sha256'], 'PDF 校验失败')
        p = root / 'PDF' / (key + '.pdf')
        p.parent.mkdir(exist_ok=True, parents=True)
        with p.open('xb') as fp:
            fp.write(original)
    mdfile = root / 'Markdown' / (key + '.md')
    mdfile.parent.mkdir(exist_ok=True, parents=True)
    with mdfile.open('xb') as fp:
        fp.write(md)
    with (root / INDEX).open('ab') as fp:
        fp.write((compact(item) + '\n').encode())


def entries(root):
    known = set()
    with (root / INDEX).open('rb') as fp:
        for line in fp:
            doc = json.loads(line)
            k = doc['key']
            ensure(key_ok(k) and k not in known, '文档编号重复或格式错误')
            known.add(k)
            yield doc


def manifest(root, date, originals=False):
    """Only these fields may leave the private workspace. Never publish extracted text."""
    root = private(root)
    docs = []
    for x in entries(root):
        k = x['key']
        pdf = x['type'] == 'pdf'
        md = (root / 'Markdown' / (k + '.md')).read_bytes()
        ensure(digest(md) == x['mdHash'], 'Markdown 版本不符 ' + k)
        markers = re.findall(r'(?m)^<!-- ' + re.escape(k) + r'#([BP]\d{4,}) -->$', md.decode())
        parts = x['parts']
        ensure(len(markers) == len(parts) > 0, '定位数不符 ' + k)
        for i, (loc, text, method) in enumerate(parts, 1):
            ensure(loc == markers[i - 1] == ('P' if pdf else 'B') + f'{i:04}' and
                   method in ('ocr', 'text'), '定位不连续 ' + k)
        if pdf:
            p = root / 'PDF' / (k + '.pdf')
            if originals or p.exists():
                ensure(digest(p.read_bytes()) == x['sha256'], 'PDF 版本不符 ' + k)
        card = {f: x[f] for f in ('id', 'key', 'type', 'state', 'sha256', 'mdHash', 'review')}
        card.update(units=len(parts), chars=sum(len(b) for _, b, _ in parts),
                    ocr=sum(m == 'ocr' for _, _, m in parts),
                    thin=sum(len(''.join(b.split())) < 50 for _, b, _ in parts) if pdf else 0)
        if x['origin'] != x['url']:
            card['origin'] = x['origin']
        docs.append(card)
    return dict(date=date, hash=digest((root / INDEX).read_bytes()), docs=docs)


def encode(m):
    return ('{\n  "date":' + compact(m['date']) + ',\n  "hash":' + compact(m['hash']) +
            ',\n  "docs":[\n    ' + ',\n    '.join(map(compact, m['docs'])) + '\n  ]\n}\n')


def stage(args):
    root = private(args.root)
    source = args.file.resolve(strict=True)
    rows = []
    for name, group in [('catalog.json', 'records'), ('news.json', 'issues')]:
        rows.extend(json.loads((HERE.parent / name).read_text('utf8'))[group])
    row = next((r for r in rows if r['id'] == args.id), None)
    ensure(row, '请先登记书目或刊期编号')
    key = args.key or args.id
    ensure(key not in {x['key'] for x in entries(root)} if (root / INDEX).exists() else True,
           '已有同名版本，可指定带版本后缀的 --key')
    origin = args.origin or row['url']
    url = urlsplit(origin)
    ensure(url.scheme == 'https' and url.hostname and not url.username and not url.password,
           '来源应为公开 HTTPS 原站，不要填写内部共享地址')
    raw = source.read_bytes()
    typ = source.suffix.lower().lstrip('.')
    if typ == 'pdf':
        ensure(raw.startswith(b'%PDF-'), '文件头不符')
        parts = [pagetext(t) for t in pdf_pages(source)]
    elif typ in ('html', 'htm'):
        typ = 'html'
        ensure(args.xpath, '网页须明确指定原文容器 --xpath')
        parts = web_blocks(html_body(raw, [args.xpath])[0], origin)
    elif typ in ('txt', 'md'):
        parts = markdown_blocks(raw.decode('utf-8-sig'))
    else:
        raise ValueError('仅支持 PDF、HTML、Markdown 或 UTF-8 纯文本')
    blocks = [(('P' if typ == 'pdf' else 'B') + f'{i:04}', t, 'text') for i, t in enumerate(parts, 1)]
    meta = dict(id=args.id, key=key, title=row['title'], url=row['url'], origin=origin,
                date=today(), scope=args.scope, type=typ, sha256=digest(raw),
                state=('pdf' if typ == 'pdf' else 'text') if args.complete else 'part',
                review=args.review)
    store(root, meta, blocks, raw if typ == 'pdf' else None)
    print('仅保存到本地。核对原件与提取范围后，再生成公开清单。')


def locate(root, public, ref, quote):
    """Check the supplied passage against the pinned extract, never certify a factual claim."""
    key, _, loc = ref.partition('#')
    ensure(digest((root / INDEX).read_bytes()) == public['hash'], '本地索引与公开版本不同')
    d = next((x for x in entries(root) if x['key'] == key), None)
    ensure(d and d['state'] != 'part' and not d['review'], '原件或范围待核，不能作为已核引文')
    ensure(digest((root / 'Markdown' / (key + '.md')).read_bytes()) == d['mdHash'], '译录版本不符')
    if d['type'] == 'pdf':
        ensure(digest((root / 'PDF' / (key + '.pdf')).read_bytes()) == d['sha256'], '原件版本不符')
    passage = next((p for p in d['parts'] if p[0] == loc), None)
    ensure(passage and passage[2] != 'ocr' and quote.strip() and quote in passage[1],
           '页段、OCR 状态或逐字引文不符')
    return dict(id=d['id'], ref=ref, sha256=d['sha256'], mdHash=d['mdHash'], url=d['origin'],
                status='文字匹配。须由编写者核对原件、语境、权利和事实边界。')


def today():
    return datetime.now(timezone(timedelta(hours=8))).date().isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    add = sub.add_parser('add')
    add.add_argument('root', type=Path)
    add.add_argument('id')
    add.add_argument('file', type=Path)
    for opt in ['origin', 'key', 'xpath']:
        add.add_argument('--' + opt)
    add.add_argument('--scope', required=True)
    add.add_argument('--complete', action='store_true', help='已确认该版本覆盖所列原件')
    add.add_argument('--review', action='store_true', help='版式或识别有疑点')
    for cmd in ['check', 'manifest', 'locate']:
        p = sub.add_parser(cmd)
        p.add_argument('root', type=Path)
        if cmd == 'manifest':
            p.add_argument('output', type=Path)
        else:
            p.add_argument('--public', type=Path, default=PUBLIC)
        if cmd == 'locate':
            p.add_argument('ref')
            p.add_argument('quote')
        if cmd == 'check':
            p.add_argument('--originals', action='store_true')
    args = parser.parse_args()
    if args.cmd == 'add':
        stage(args)
    elif args.cmd == 'manifest':
        with args.output.open('x', encoding='utf8') as fp:
            fp.write(encode(manifest(args.root, today(), True)))
    else:
        m = json.loads(args.public.read_text('utf8'))
        if args.cmd == 'check':
            ensure(manifest(args.root, m['date'], args.originals) == m, '校验清单不一致')
            print(len(m['docs']), '份文档版本和定位一致', '已校验全部 PDF' if args.originals else '只核对已解压的 PDF')
        else:
            print(compact(locate(private(args.root), m, args.ref, args.quote)))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(str(exc))
