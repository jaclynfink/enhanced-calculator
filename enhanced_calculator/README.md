# Enhanced Calculator (CLI)

- **REPL**: interactive loop
- **Operations**: `+`, `-`, `*`, `/`, `^`/`pow`, `root`
- **Design patterns**
  - **Factory**: `OperationFactory` creates operations based on user input
  - **Strategy**: `EAFPStrategy` and `LBYLStrategy` for execution behavior
  - **Observer**: logging + autosave observers react to calculation events
  - **Memento**: undo/redo via `HistoryCaretaker` snapshots
- **History**: stored in a pandas `DataFrame` and auto-saved to CSV
- **Configuration**: environment variables and `.env`

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Environment variables

You can set these directly or in a `.env` file:

- `CALC_HISTORY_FILE` (default: `calculator_history.csv`)
- `CALC_AUTOSAVE` (default: `1`) - true/false values accepted
- `CALC_STRATEGY` (default: `EAFP`) - `EAFP` or `LBYL`

## Run

```bash
python3 -m app.calculator_repl
```

## Usage examples

```
calc> + 2 3
Result: 5
calc> 2 + 3
Result: 5
calc> root 9 2
Result: 3.0
calc> history
2 + 3 = 5
9 root 2 = 3.0
calc> undo
Undone
calc> redo
Redone
```

## Testing + coverage

```bash
pytest -q
pytest --cov=app --cov-report=term-missing --cov-fail-under=100
```
