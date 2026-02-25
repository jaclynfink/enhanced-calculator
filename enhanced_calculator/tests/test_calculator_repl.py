import pytest
from unittest.mock import patch, MagicMock

from app.calculator_config import CalculatorConfig
from app.calculator_repl import Calculator, CalculatorREPL
from app.exceptions import UndoRedoError, InvalidOperationError

def _cfg(tmp_path, strategy="EAFP", autosave=False):
    return CalculatorConfig(
        history_file=str(tmp_path / "h.csv"),
        autosave=autosave,
        strategy=strategy,
    )

def test_calculator_calculate_and_history(tmp_path):
    c = Calculator(config=_cfg(tmp_path))
    out = c.calculate("+", 2, 3)
    assert out == 5
    assert "2 + 3" in c.history_text()

def test_calculator_clear(tmp_path):
    c = Calculator(config=_cfg(tmp_path))
    c.calculate("+", 1, 1)
    c.clear()
    assert c.history.is_empty()

def test_calculator_undo_redo(tmp_path):
    c = Calculator(config=_cfg(tmp_path))
    c.calculate("+", 1, 1)
    c.calculate("*", 2, 3)
    c.undo()
    txt = c.history_text()
    assert "2 * 3" not in txt
    c.redo()
    assert "2 * 3" in c.history_text()

def test_calculator_undo_error_after_reaching_baseline(tmp_path):
    c = Calculator(config=_cfg(tmp_path))
    # first undo results in empty
    c.undo()
    assert c.history.is_empty()
    # second undo should fail
    with pytest.raises(UndoRedoError):
        c.undo()

def test_calculator_load_resets_caretaker(tmp_path):
    c = Calculator(config=_cfg(tmp_path))
    c.calculate("+", 1, 1)
    c.save()
    c.clear()
    c.load()
    assert "1 + 1" in c.history_text()

    c.undo()
    assert c.history.is_empty()

def test_calculator_lbyl_strategy(tmp_path):
    c = Calculator(config=_cfg(tmp_path, strategy="LBYL"))
    result = c.calculate("+", 2, 3)
    assert result == 5
    assert "2 + 3" in c.history_text()

def test_repl_process_help(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    out = repl.process_line("help")
    assert "Commands" in out

def test_repl_process_noop(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    assert repl.process_line("   ") == ""

def test_repl_process_calc_success(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    out = repl.process_line("+ 2 3")
    assert out == "Result: 5"

def test_repl_process_infix_success(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    out = repl.process_line("2 + 3")
    assert out == "Result: 5"

def test_repl_process_invalid_number(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    out = repl.process_line("+ abc 3")
    assert out.startswith("ERROR:")

def test_repl_process_invalid_operation(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    out = repl.process_line("% 1 2")
    assert "Invalid operation" in out

def test_repl_commands_history_clear_save_load(tmp_path):
    cfg = _cfg(tmp_path)
    repl = CalculatorREPL(Calculator(config=cfg))
    repl.process_line("+ 1 2")
    assert "1 + 2" in repl.process_line("history")
    assert repl.process_line("save") == "Saved"
    assert repl.process_line("clear") == "History cleared"
    assert "No history" in repl.process_line("history")
    assert repl.process_line("load") == "Loaded"
    assert "1 + 2" in repl.process_line("history")

def test_repl_undo_redo_commands(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    repl.process_line("+ 1 2")
    repl.process_line("* 2 3")
    assert repl.process_line("undo") == "Undone"
    assert "2 * 3" not in repl.process_line("history")
    assert repl.process_line("redo") == "Redone"
    assert "2 * 3" in repl.process_line("history")

def test_repl_exit(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    assert repl.process_line("exit") == "__exit__"

def test_repl_invalid_input_message(tmp_path):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    out = repl.process_line("this is not valid")
    assert "ERROR Invalid input" in out

def test_repl_run_breaks_on_exit(tmp_path, capsys):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    with patch("builtins.input", side_effect=["exit"]):
        repl.run()
    captured = capsys.readouterr().out
    assert "Commands" in captured


def test_calculator_parse_number_uses_eafp_for_long_inputs(tmp_path):
    c = Calculator(config=_cfg(tmp_path))
    # length > 12 triggers EAFP branch
    assert c.parse_number("1234567890123") == 1234567890123

def test_observers_logging_and_autosave(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path, autosave=True)
    c = Calculator(config=cfg)

    # intercept logger.info
    calls = []
    def fake_info(msg, *args, **kwargs):
        calls.append((msg, args))
    monkeypatch.setattr(c._logger, "info", fake_info)

    # intercept history.save_csv via Calculator.save
    saved = {"count": 0}
    def fake_save_csv(path):
        saved["count"] += 1
    monkeypatch.setattr(c.history, "save_csv", fake_save_csv)

    c.calculate("+", 2, 3)
    assert saved["count"] == 1  # autosave observer
    assert calls, "logging observer should log at least once"


def test_calculator_add_observer_is_used(tmp_path):
    cfg = _cfg(tmp_path)
    c = Calculator(config=cfg)
    seen = {"count": 0}
    class Obs:
        def on_calculation(self, calculation, result, calculator):
            seen["count"] += 1
    c.add_observer(Obs())
    c.calculate("+", 1, 2)
    assert seen["count"] == 1

def test_repl_run_prints_output_lines(tmp_path, capsys):
    repl = CalculatorREPL(Calculator(config=_cfg(tmp_path)))
    with patch("builtins.input", side_effect=["+ 2 3", "exit"]):
        repl.run()
    out = capsys.readouterr().out
    assert "Result: 5" in out

def test_main_calls_repl_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CALC_HISTORY_FILE", str(tmp_path / "h.csv"))
    monkeypatch.setenv("CALC_AUTOSAVE", "0")
    from app import calculator_repl
    with patch("builtins.input", side_effect=["exit"]):
        calculator_repl.main()
    assert "Commands" in capsys.readouterr().out
