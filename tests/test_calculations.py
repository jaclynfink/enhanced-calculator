import pytest
from app.calculation import Calculation, EAFPStrategy, LBYLStrategy
from app.operations import Add, Divide, Root

@pytest.mark.parametrize(
    "operation, a, b, expected",
    [
        (Add(), 1, 2, 3),
        (Add(), -1, 2, 1),
        (Divide(), 10, 2, 5),
        (Root(), 9, 2, 3.0),
    ],
)
def test_calculation_perform_eafp(operation, a, b, expected):
    calc = Calculation(operation, a, b)
    assert calc.perform(EAFPStrategy()) == expected

def test_calculation_str():
    calc = Calculation(Add(), 5, 3)
    assert str(calc) == "5 + 3"

def test_lbyl_strategy_prechecks_divide_by_zero():
    calc = Calculation(Divide(), 10, 0)
    with pytest.raises(ZeroDivisionError, match="cannot divide by zero"):
        calc.perform(LBYLStrategy())

def test_lbyl_strategy_prechecks_root_zeroth():
    calc = Calculation(Root(), 9, 0)
    with pytest.raises(ZeroDivisionError, match="zeroth root"):
        calc.perform(LBYLStrategy())


def test_eafp_strategy_propagates_exceptions():
    calc = Calculation(Divide(), 10, 0)
    with pytest.raises(ZeroDivisionError):
        calc.perform(EAFPStrategy())


def test_lbyl_strategy_executes_normal_operation():
    calc = Calculation(Add(), 2, 3)
    assert calc.perform(LBYLStrategy()) == 5
