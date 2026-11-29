# Build tools for the Media Library site

`index.html` at the top of the repo is the live site (Netlify serves this repo as-is, no build step).

- `index.src.html`: the page template (`__COVERS__` and `__SNAP__` get filled in)
- `coverdata.json`: cover images, embedded as data URLs, keyed by item id
- `snap/<collection>.json`: the library itself, one file per shelf
- `pwa-head.html`: home-screen app tags added to the page
- `sync.py`: turns database dumps from the Claude page into `snap/`, then rebuilds `index.html`

Manual sync (when Hayden asks): dump each collection of Claude artifact 1485ddec-9543-4ff5-b916-8c605cee20c0
(records, cds, movies, tv, games, books) to `<dir>/<collection>.jsonl` (one document per line,
as db_list prints them), run `python3 -I _build/sync.py <dir>`, commit and push if `index.html` changed.
