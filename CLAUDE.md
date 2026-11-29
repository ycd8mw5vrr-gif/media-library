# Hayden's Media Library

Live site: https://courageous-ganache-2d0e9e.netlify.app (Netlify deploys this repo's `main` on every push, no build step).
Claude page: artifact `1485ddec-9543-4ff5-b916-8c605cee20c0` (its database is the master copy; shelves: records, cds, movies, tv, games, books).
Build tools and data live in `_build/` (see `_build/README.md`). No automatic sync: Hayden pushes updates manually by asking in a chat (e.g. "sync my library"), which runs the daily-sync steps in `_build/README.md` once.

## Protocol for adding new media (Hayden's standing instruction)

When Hayden names a new record, CD, movie, TV show, game or book:

1. Look it up on the web (year, format, genres; tracks and contributors for music; director/creator and cast for film/TV; author for books).
   For movies/TV, also note if it's based on a book: link `basedOn.book` to the book's id if he owns it.
2. Find the artwork yourself — don't ask him to upload it. Open the item's page in his Chrome (Apple Music for albums,
   Apple TV / a store page for films, a publisher or store page for books), take a zoom screenshot of just the cover with
   `save_to_disk`, crop off any border or UI, and use that capture as the cover. Close the tab afterwards.
3. Save it everywhere in one go:
   - add the row to `_build/snap/<shelf>.json` and the cover (JPEG data URL, ~400px) to `_build/coverdata.json` under the item's id;
   - write the document to the artifact database (`db_write`, new id continuing the shelf's numbering, e.g. r181);
   - run `python3 -I _build/sync.py`, commit and push (Netlify updates in about a minute);
   - republish the Claude page so visitors there see it too (the page may need to be switched to private for publishing).
4. Tell him in a line or two what was added; ask only if the shelf is genuinely unclear (vinyl vs CD, etc.).

## Don't replace existing artwork

Covers Hayden supplied (his photos, the Apple TV screen-recording posters m101–m185, the media-covers zip) are final.
Never swap them for other artwork unless he asks for that specific item.
