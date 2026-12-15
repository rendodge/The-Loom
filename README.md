# The Loom

Future timelines woven together.

An interactive explorer for *A Brief History of the Future*: the 250-year-timeline sheet laid out as a loom, with decades running down and strands running across.

- Click a cell to open its detail panel: the entries, its era, its connections, and one featured image, figure or passage from the book.
- Use the arrow buttons in the panel, or the arrow keys, to step between decades (up and down) and strands (left and right).
- **Follow a thread** (Strand, Mensah, Varga, Gaia, the Seed and others) to trace it through the centuries, or search by keyword.
- On phones, the header folds into a menu and the loom and panel resize with the bronze handle between them.

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole page: markup, styles and script |
| `data.json` | Snapshot of the timeline: 28 decades, 27 strands, 708 cells, their links and featured items |
| `img/` | 80 book images and figures, 1000 px JPEG |
| `tools/` | The Python scripts that built `data.json` from the sheet and the chapter docs |

## Connections

- **Cross-references** written in the sheet, such as "(Military 2080)".
- **Threads**: named people, firms and places linked decade to decade.
- **Echoes**: each cell's two closest matches by content in another strand (dashed lines).

## Running it

The page fetches `data.json`, so serve the folder rather than opening the file directly:

```
python3 -m http.server
```

Then open http://localhost:8000.

## Updating

`data.json` is a snapshot of the sheet and chapters taken 14–15 December 2026. The scripts in `tools/` show how it was built; they expect the sheet export and chapter JSON from the Google connectors, so they are a record rather than a one-command rebuild.
