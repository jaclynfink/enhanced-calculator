class CalculatorError(Exception):
    """
    Base class for all calculator-related errors.
    """
    pass


class InvalidNumberError(CalculatorError, ValueError):
    """
    Raised when user input cannot be converted to a number.
    
    Examples that would raise this:
    - "abc"
    - "5.3.2"
    - ""
    """
    pass


class InvalidOperationError(CalculatorError, ValueError):
    """
    Raised when the user types an operation that isn't recognized.
    
    Examples that would raise this:
    - "modulo"
    - "%"
    - "xyz"
    """
    pass


class ConfigError(CalculatorError):
    """
    Raised when there's a problem with config settings.
    
    Examples that would raise this:
    - Invalid strategy name
    - Missing required config values
    """
    pass


class HistoryError(CalculatorError):
    """
    Raised when there's a problem saving or loading history.
    
    Examples that would raise this:
    - Can't write to the CSV file
    - CSV file is corrupted or has wrong format
    """
    pass


class UndoRedoError(CalculatorError):
    """
    Raised when undo or redo operations cannot be performed.
    
    Examples that would raise this:
    - Trying to undo when there's nothing to undo
    - Trying to redo when there's nothing to redo
    """
    pass
