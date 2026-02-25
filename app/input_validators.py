import re
from .exceptions import InvalidNumberError


# Regex to match valid numbers
NUMBER_PATTERN = re.compile(r"^[+-]?(\d+)(\.\d+)?$")


def parse_number_lbyl(value):
    """
    LBYL: Check if text is a valid number before converting.
    
    Args:
        value: Text to convert to a number
        
    Returns:
        Number (int or float)
    """
    text = value.strip()
    
    if not text or not NUMBER_PATTERN.match(text):
        raise InvalidNumberError("ERROR invalid number")
    
    # Convert to float
    number = float(text)
    
    # Return as int if it's not a decimal
    if number.is_integer():
        return int(number)
    return number


def parse_number_eafp(value):
    """
    EAFP: Try to convert to number
    
    Args:
        value: Text to convert to a number
        
    Returns:
        Number (int or float)

    """
    try:
        number = float(value.strip())
    except Exception as e:
        raise InvalidNumberError("ERROR invalid number") from e
    
    # Return as int if it's not a decimal
    if number.is_integer():
        return int(number)
    return number


class ParsedLine:
    """
    Stores the result of parsing a line.
    """
    
    def __init__(self, kind, command=None, args=None, op=None, a=None, b=None):
        """
        Args:
            kind: "command" or "calc"
            command: Command name
            args: Command arguments
            op: Operation symbol
            a: First number as string
            b: Second number as string
        """
        self.kind = kind
        self.command = command
        self.args = args or ()
        self.op = op
        self.a = a
        self.b = b


def parse_repl_line(line):
    """
    Parse a line of user input.
    
    Args:
        line: User input string
        
    Returns:
        ParsedLine object with parsed information
    """
    text = line.strip()
    
    if not text:
        return ParsedLine(kind="command", command="noop")
    
    parts = text.split()
    
    first_word = parts[0].lower()
    
    valid_commands = {"help", "history", "exit", "quit", "clear", "undo", "redo", "save", "load"}
    if first_word in valid_commands:
        return ParsedLine(kind="command", command=first_word, args=tuple(parts[1:]))
    
    if len(parts) == 3:
        operations = {"+", "-", "*", "/", "^", "**", "root", "rt", "pow"}
        
        if parts[1] in operations:
            return ParsedLine(kind="calc", op=parts[1], a=parts[0], b=parts[2])
        
        return ParsedLine(kind="calc", op=parts[0], a=parts[1], b=parts[2])
    
    # Invalid input
    return ParsedLine(kind="command", command="invalid", args=(text,))
