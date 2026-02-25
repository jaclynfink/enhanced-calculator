import pytest
from app import exceptions as exc

@pytest.mark.parametrize(
    "cls",
    [
        exc.CalculatorError,
        exc.InvalidNumberError,
        exc.InvalidOperationError,
        exc.ConfigError,
        exc.HistoryError,
        exc.UndoRedoError,
    ],
)
def test_exception_hierarchy(cls):
    assert issubclass(cls, Exception)

def test_invalid_number_is_valueerror():
    assert issubclass(exc.InvalidNumberError, ValueError)

def test_invalid_operation_is_valueerror():
    assert issubclass(exc.InvalidOperationError, ValueError)
