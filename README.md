# religions

A Git history of religions. Each religion or tradition is a Git branch, and each commit is a historical event. A split creates a new branch, and a tradition formed from several traditions is a merge commit. Looser influences are stored as metadata, so the graph does not present them as direct descent.

This prototype starts from **animism** and follows prehistoric and ancient Near Eastern traditions to Judaism, Christianity, Islam and their major branches. Starting from animism is a simplified modelling choice, inspired by Simon E. Davies's diagram *The Evolutionary Tree of Religion*. It is not a claim that all religions descend from one original animism.

The model is easy to extend to other regions: add traditions, events and influences to `data/history.json`, then regenerate.

## Requirements

- Git 2.28 or newer
- Python 3.8 or newer (standard library only)

On Windows, the commands below work in PowerShell. `python` can be replaced with `py` if needed.

## Generate the history

```powershell
python scripts/validate.py
python scripts/generate.py
```

`generate.py` validates the data, rebuilds the generated branches and writes `preview/history-data.js` for the preview.

View the generated graph:

```powershell
git log --graph --oneline --decorate --glob="refs/heads/history/*"
```

The generated branches are named `history/<tradition>`, for example `history/animism`, `history/judaism` and `history/islam`. They are separate from `main` and are not ancestors of it. Generation never checks out a branch and never changes `main` or your working branch.

### Dates

Git rejects commit dates before 1970, and dates before the Common Era cannot be stored as Git timestamps at all. Historical dates are therefore written in each commit message, for example `[1517 CE] Martin Luther's Ninety-five Theses`, and in the event data. Commits are created in chronological order, and their Git timestamps are fixed generator dates starting at 2000-01-01 UTC, one second apart, so later events appear above earlier ones in `git log`. Because the identity and timestamps are fixed, regenerating unchanged data produces identical commit hashes.

### Remove or rebuild only the generated history

```powershell
python scripts/clean.py
python scripts/generate.py
```

`clean.py` deletes only the branches under `refs/heads/history/` that the generator created. It does not touch `main`, other branches or your files. If a `history/` branch was not created by the generator, or was moved after generation, the command stops and leaves it alone. Use `--force` only if you really want to replace such branches.

The generator records the branches it created in `.git/religions-history-manifest.json`.

PowerShell wrappers are also provided:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/generate.ps1
powershell -ExecutionPolicy Bypass -File scripts/clean.ps1
```

## Preview

The interactive preview is `index.html` on `main`.

- Open `index.html` directly in a browser. It works from a local file because the data is loaded from `preview/history-data.js`, not fetched.
- Or serve the repository root, for example `python -m http.server 8000`, and open `http://localhost:8000/`.
- For GitHub Pages, publish from the `main` branch and the repository root.

Each dot carries an inline SVG symbol for its tradition, defined in `preview/symbols.js`. Some symbols are historical emblems, such as the ankh, the menorah or the Luther rose. Others are conventional modern symbols, such as the Star of David or the crescent and star, or neutral markers where no emblem is known. The details panel says which kind each symbol is. Disputed events keep a red dashed ring. The preview shows the traditions as lanes, events in chronological order, splits, the Manichaean merge and dashed influence links. Select an event to see its date, precision, description, dispute notes, sources and commit hash. Search and the region filter dim events that do not match.

## Data

`data/history.json` contains:

- `traditions`: id, name, branch, region and summary.
- `events`: id, tradition, title, description, `parents` (event ids), date, sources, and optional `disputed`, `disputeNote`, `simplified` and `merge` fields.
- `influences`: `from`, `to`, note, sources and whether the influence is disputed. An influence whose source is outside the prototype, such as Buddhism, is marked `external`.

Dates use `display`, `start`, `end` and `precision`. Years BCE are negative, and there is no year 0. `precision` is one of `exact`, `approximate`, `range`, `disputed` or `speculative`.

`parents` lists the earlier events that this event continues from. One parent on another tradition is a split. Several parents make a merge commit.

Validation checks for a single root at animism, duplicate ids, missing references, cycles, events that are not connected to the root, missing sources, invalid dates, and events that end before their parent begins.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Historical notes

Dates and relationships are simplified. Notable uncertainties are marked in the data:

- The root date is speculative. Animism is a 19th-century scholarly term, and early evidence for ritual is interpreted in different ways.
- The date of Zarathustra is disputed, with scholarly estimates from about 1500 to 600 BCE.
- The date of the Samaritan separation from Judaism is disputed.
- The "Council of Jamnia" is widely regarded as a modern construct.
- The East-West Schism is conventionally dated to 1054, but the separation was gradual.
- The year of the crucifixion of Jesus is usually placed in 30 or 33 CE.
- Some links, such as Egyptian religion or pre-Islamic Arabian religion descending from earlier Near Eastern traditions, are marked as simplifications.

## Project layout

```
index.html                 Preview page
preview/                   Preview styles, script, symbols and generated data
data/history.json          Traditions, events, influences and sources
scripts/history_lib.py     Validation and generation
scripts/validate.py        Validate the data
scripts/generate.py        Generate history/* branches and preview data
scripts/clean.py           Remove generated history branches only
scripts/generate.ps1       PowerShell wrapper
scripts/clean.ps1          PowerShell wrapper
tests/test_history.py      Tests
```
