from datetime import datetime
from .operations import Operation


class OperationStrategy:
    """
    
    The Strategy Pattern lets us choose different ways to execute operations
    at runtime. Each strategy class must have an execute() method.
    """
    
    def execute(self, operation, a, b):
        """Execute an operation with two numbers."""
        raise NotImplementedError("Subclasses must use execute()")  # pragma: no cover


class EAFPStrategy(OperationStrategy):
    """

    This strategy tries to do the operation first, then handles any errors
    that occur.
    """
    
    def execute(self, operation, a, b):
        try:
            return operation.execute(a, b)
        except Exception:
            raise


class LBYLStrategy(OperationStrategy):
    """
    
    This strategy checks for problems before trying the operation.
    Check for common errors like dividing by zero.
    """
    
    def execute(self, operation, a, b):
        if operation.symbol == "/" and b == 0:
            raise ZeroDivisionError("ERROR: cannot divide by zero")
        
        if operation.symbol == "root" and b == 0:
            raise ZeroDivisionError("ERROR: cannot take zeroth root")
        
        return operation.execute(a, b)


class Calculation:
    """
    Represents a calculation with two numbers and an operation.
    
    Example: 5 + 3
    - operation: Addition
    - operand1: 5
    - operand2: 3
    - created_at: timestamp when created
    """
    
    def __init__(self, operation, operand1, operand2):
        """
        Create a new calculation.
        
        Args:
            operation: The operation to perform (Addition, Subtraction, Multiplication, Division, Power, Root)
            operand1: The first number
            operand2: The second number
        """
        self.operation = operation
        self.operand1 = operand1
        self.operand2 = operand2
        self.created_at = datetime.utcnow()
    
    def perform(self, strategy):
        """
        Execute the calculation using the given strategy.
        
        Args:
            strategy: An OperationStrategy (EAFP or LBYL)
            
        Returns:
            The result of the calculation
        """
        return strategy.execute(self.operation, self.operand1, self.operand2)
    
    def __str__(self):
        return f"{self.operand1} {self.operation.symbol} {self.operand2}"
