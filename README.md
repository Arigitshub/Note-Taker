# Note-Taker

> The polished, well-tested command line companion for capturing ideas at the speed of thought.

## ✨ Features

- 📚 **Powerful organisation** — group notes with unlimited tags and sort by title or timestamps.
- 🔎 **Fast discovery** — search across both titles and content using familiar substring matching.
- 🛠️ **Productive CLI workflow** — create, list, show, update, delete and export notes with concise commands.
- 💾 **Durable storage** — your notes live in a SQLite database under `~/.local/share/note_taker/notes.db` by default.
- ✅ **Confidence inspiring** — comprehensive automated tests cover the critical behaviour.

## 🚀 Getting started

### Prerequisites

- Python **3.10** or newer.
- `pipx`, `pip`, or your favourite virtual environment tool for installing Python applications.

### Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

> Skip the `[dev]` extras if you do not need the development dependencies.

### Usage

The package exposes an entry point named `note-taker` which provides several sub-commands. Run `note-taker --help` to see the full help output.

#### Add a note

```bash
note-taker add "Project kickoff" "Capture meeting outcomes" --tag work --tag meetings
```

#### List stored notes

```bash
note-taker list --sort -updated_at
```

#### Filter by tag or keyword

```bash
note-taker list --tag work --search "kickoff"
```

#### Update and delete

```bash
note-taker update 1 --title "Revised kickoff"
note-taker delete 1
```

#### Export to JSON

```bash
note-taker export > notes.json
```

### Database location

The application stores its SQLite database in `~/.local/share/note_taker/notes.db` by default. Override this location by setting the `NOTE_TAKER_HOME` environment variable or by passing `--db path/to/notes.db` **before** the sub-command (for example `note-taker --db alt.db list`).

## 🧪 Testing

After installing the optional development dependencies run:

```bash
pytest
```

## 📝 License

This project is released under the MIT License. See the [LICENSE](LICENSE) file for details.
