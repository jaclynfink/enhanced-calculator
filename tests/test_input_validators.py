import pytest
from app.input_validators import (
    parse_number_lbyl, parse_number_eafp, parse_repl_line
)
from app.exceptions import InvalidNumberError

@pytest.mark.parametrize(
    "s, expected, typ",
    [
        ("5", 5, int),
        ("10.0", 10, int),
        ("-3.5", -3.5, float),
        ("0.25", 0.25, float),
    ],
)
def test_parse_number_lbyl_valid(s, expected, typ):
    out = parse_number_lbyl(s)
    assert out == expected
    assert type(out) is typ

@pytest.mark.parametrize("s", ["", "  ", "abc", "1..2", "5.5.5", "12abc"])
def test_parse_number_lbyl_invalid(s):
    with pytest.raises(InvalidNumberError):
        parse_number_lbyl(s)

@pytest.mark.parametrize(
    "s, expected, typ",
    [
        ("5", 5, int),
        ("10.0", 10, int),
        ("-3.5", -3.5, float),
    ],
)
def test_parse_number_eafp_valid(s, expected, typ):
    out = parse_number_eafp(s)
    assert out == expected
    assert type(out) is typ

@pytest.mark.parametrize("s", ["", "abc", "5.5.5"])
def test_parse_number_eafp_invalid(s):
    with pytest.raises(InvalidNumberError):
        parse_number_eafp(s)

@pytest.mark.parametrize(
    "line, kind, command",
    [
        ("help", "command", "help"),
        ("history", "command", "history"),
        ("exit", "command", "exit"),
        ("quit", "command", "quit"),
        ("clear", "command", "clear"),
        ("undo", "command", "undo"),
        ("redo", "command", "redo"),
        ("save file.csv", "command", "save"),
        ("load file.csv", "command", "load"),
        ("", "command", "noop"),
        ("   ", "command", "noop"),
    ],
)
def test_parse_repl_line_commands(line, kind, command):
    p = parse_repl_line(line)
    assert p.kind == kind
    assert p.command == command

@pytest.mark.parametrize(
    "line, op, a, b",
    [
        ("+ 2 3", "+", "2", "3"),
        ("root 9 2", "root", "9", "2"),
        ("2 + 3", "+", "2", "3"),
        ("9 root 2", "root", "9", "2"),
    ],
)
def test_parse_repl_line_calcs(line, op, a, b):
    p = parse_repl_line(line)
    assert p.kind == "calc"
    assert p.op == op and p.a == a and p.b == b

def test_parse_repl_line_invalid():
    p = parse_repl_line("this is not valid")
    assert p.kind == "command"
    assert p.command == "invalid"
