import pytest
from app.operations import (
    Operation, Add, Subtract, Multiply, Divide, Power, Root, OperationFactory
)
from app.exceptions import InvalidOperationError

@pytest.mark.parametrize(
    "cls, a, b, expected",
    [
        (Add, 2, 3, 5),
        (Subtract, 5, 3, 2),
        (Multiply, 2, 3, 6),
        (Divide, 6, 3, 2),
        (Power, 2, 3, 8),
        (Root, 9, 2, 3.0),
    ]
)
def test_operations_execute(cls, a, b, expected):
    assert cls().execute(a, b) == expected

def test_divide_by_zero_message():
    with pytest.raises(ZeroDivisionError, match="cannot divide by zero"):
        Divide().execute(10, 0)

def test_root_zeroth_root():
    with pytest.raises(ZeroDivisionError, match="zeroth root"):
        Root().execute(9, 0)

def test_root_even_negative():
    with pytest.raises(ValueError, match="even root"):
        Root().execute(-9, 2)

@pytest.mark.parametrize(
    "token, expected_cls",
    [
        ("+", Add),
        ("add", Add),
        ("-", Subtract),
        ("subtract", Subtract),
        ("*", Multiply),
        ("mul", Multiply),
        ("/", Divide),
        ("div", Divide),
        ("^", Power),
        ("**", Power),
        ("pow", Power),
        ("root", Root),
        ("rt", Root),
    ],
)
def test_factory_create(token, expected_cls):
    op = OperationFactory.create(token)
    assert isinstance(op, expected_cls)

@pytest.mark.parametrize("bad", ["", " ", "%", "sqrt", "//"])
def test_factory_invalid(bad):
    with pytest.raises(InvalidOperationError, match="Invalid operation"):
        OperationFactory.create(bad)

def test_operation_is_abstract():
    from abc import ABC
    assert issubclass(Operation, ABC)
    with pytest.raises(TypeError):
        Operation()  # can't instantiate
