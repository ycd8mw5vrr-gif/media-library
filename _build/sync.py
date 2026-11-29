"""Turn database dumps from the Claude Media Library page into the site's snapshot, then rebuild index.html.

Usage:
  python3 -I _build/sync.py DUMP_DIR   # DUMP_DIR holds <collection>.jsonl files (one db document per line)
  python3 -I _build/sync.py            # just rebuild index.html from the saved snapshot

Safety: a collection whose dump is missing, empty, or more than 25% smaller than the saved snapshot
is left unchanged and reported, so a bad read can never wipe the site.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, '_build')
KINDS = ('records', 'cds', 'movies', 'tv', 'games', 'books')


def s(v):
    return '' if v is None else str(v)


def arr(v):
    return [str(x) for x in v if s(x)] if isinstance(v, list) else []


def src(v):
    if not isinstance(v, dict) or not s(v.get('title')):
        return None
    return {'t': s(v.get('title')), 'a': s(v.get('author')), 'b': s(v.get('book')), 'k': s(v.get('kind'))}


def row(kind, i, d):
    g = arr(d.get('genres'))
    if kind in ('records', 'cds'):
        return [i, s(d.get('artist')), s(d.get('album')), s(d.get('year')), s(d.get('format')), g,
                arr(d.get('tracks')), arr(d.get('credits')), d.get('trade') is True]
    if kind in ('movies', 'tv'):
        pf = 'director' if kind == 'movies' else 'creator'
        return [i, s(d.get(pf)), s(d.get('title')), s(d.get('year')), s(d.get('format')), g,
                arr(d.get('cast')), s(d.get('notes')), src(d.get('basedOn'))]
    if kind == 'books':
        st = d.get('status')
        st = st if st in ('read', 'reading', 'started') else ('read' if d.get('read') is True else '')
        return [i, s(d.get('author')), s(d.get('title')), s(d.get('year')), s(d.get('format')), g, s(d.get('notes')), st]
    return [i, s(d.get('developer')), s(d.get('title')), s(d.get('year')), s(d.get('format')), g, s(d.get('notes')), '']


def load_dump(path):
    docs = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line.startswith('{'):
                continue
            o = json.loads(line)
            if isinstance(o.get('data'), dict) and o.get('id'):
                docs.append((s(o.get('added', o['data'].get('added', 0))), o['id'], o['data']))
    return docs


def sync(dump_dir):
    report = []
    for k in KINDS:
        snap_path = os.path.join(B, 'snap', k + '.json')
        old = json.load(open(snap_path, encoding='utf-8'))
        p = os.path.join(dump_dir, k + '.jsonl')
        if not os.path.exists(p):
            report.append(f'{k}: no dump, kept {len(old)}'); continue
        docs = load_dump(p)
        if not docs or len(docs) < len(old) * 0.75:
            report.append(f'{k}: dump has {len(docs)} vs {len(old)} saved, KEPT OLD (check this)'); continue
        def order(x):
            a = x[2].get('added', 0)
            return (a if isinstance(a, (int, float)) else 0, x[1])
        new = [row(k, i, d) for _, i, d in sorted(docs, key=order)]
        oi = {r[0]: r for r in old}; ni = {r[0]: r for r in new}
        add = [ni[i][2] for i in ni if i not in oi]
        rem = [oi[i][2] for i in oi if i not in ni]
        chg = [ni[i][2] for i in ni if i in oi and oi[i] != ni[i]]
        json.dump(new, open(snap_path, 'w', encoding='utf-8'), ensure_ascii=False)
        bits = []
        if add: bits.append('added ' + ', '.join(add[:8]) + ('…' if len(add) > 8 else ''))
        if rem: bits.append('removed ' + ', '.join(rem[:8]) + ('…' if len(rem) > 8 else ''))
        if chg: bits.append(f'{len(chg)} changed')
        report.append(f'{k}: ' + ('; '.join(bits) if bits else 'no changes'))
    return report


def build():
    s_ = open(os.path.join(B, 'index.src.html'), encoding='utf-8').read()
    snap = json.dumps({k: json.load(open(os.path.join(B, 'snap', k + '.json'), encoding='utf-8')) for k in KINDS},
                      ensure_ascii=False, separators=(',', ':'))
    covers = open(os.path.join(B, 'coverdata.json'), encoding='utf-8').read()
    s_ = s_.replace('__COVERS__', covers.replace('<', '\\u003c')).replace('__SNAP__', snap.replace('<', '\\u003c'))
    head = open(os.path.join(B, 'pwa-head.html'), encoding='utf-8').read()
    s_ = s_.replace('</head>', head + '</head>', 1)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(s_)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        print('\n'.join(sync(sys.argv[1])))
    build()
    print('built index.html')
