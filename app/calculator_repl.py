import logging
from datetime import datetime
from .calculator_config import CalculatorConfig
from .calculation import Calculation, EAFPStrategy, LBYLStrategy
from .calculator_memento import HistoryCaretaker, HistoryMemento
from .exceptions import InvalidOperationError, InvalidNumberError
from .history import History
from .input_validators import parse_number_eafp, parse_number_lbyl, parse_repl_line
from .operations import OperationFactory


class CalculationObserver:
    """
    Class for Observers that watch calculation events.
    """
    
    def on_calculation(self, calculation, result, calculator):
        """
        Called when a calculation is performed.
        
        Override this in subclasses to define what the observer does.
        
        Args:
            calculation: The Calculation object
            result: The calculation result
            calculator: The Calculator that performed the calculation
        """
        raise NotImplementedError("ERROR: Subclasses must implement on_calculation()")  # pragma: no cover


class LoggingObserver(CalculationObserver):
    """
    Observer that logs calculations to a file or console.
    """
    
    def __init__(self, logger):
        """
        Create a logging observer.
        
        Args:
            logger: A Python logging.Logger object
        """
        self._logger = logger
    
    def on_calculation(self, calculation, result, calculator):
        """Log the calculation to the logger."""
        self._logger.info("%s = %s", str(calculation), result)


class AutoSaveObserver(CalculationObserver):
    """
    Observer that automatically saves history to a CSV file after each calculation.
    """
    
    def on_calculation(self, calculation, result, calculator):
        if calculator.config.autosave:
            calculator.save()


class Calculator:
    """
    Uses Facade pattern.
    
    Call simple methods like calculate(), undo(), save(), etc.
    """
    
    def __init__(self, config=None):
        """
        Create a new Calculator.
        
        Args:
            config: Optional CalculatorConfig (loads from .env if None)
        """
        # Load configuration
        self.config = config or CalculatorConfig.load()
        
        # Load history
        self.history = History.load_csv(self.config.history_file)
        
        # Set up undo/redo system
        self._caretaker = HistoryCaretaker()
        # Save initial states for undo
        self._caretaker.push(HistoryMemento(History.empty().df.copy(deep=True)))
        self._caretaker.push(HistoryMemento(self.history.df.copy(deep=True)))
        
        # Get strategy from config
        if self.config.strategy == "EAFP":
            self._strategy = EAFPStrategy()
        else:
            self._strategy = LBYLStrategy()
        
        self._logger = logging.getLogger("calculator")
        self._logger.setLevel(logging.INFO)
        
        # Set up observers
        self._observers = [
            LoggingObserver(self._logger),
            AutoSaveObserver()
        ]
    
    def add_observer(self, observer):
        """
        Add a new observer to watch for calculation events.
        
        Args:
            observer: A CalculationObserver object
        """
        self._observers.append(observer)
    
    def _notify_observers(self, calculation, result):
        """
        Notify observers that a calculation happened.
        
        Args:
            calculation: The Calculation object
            result: The result
        """
        for observer in self._observers:
            observer.on_calculation(calculation, result, self)
    
    def parse_number(self, value):
        """
        Convert text to a number.
        
        Args:
            value: Text to convert
            
        Returns:
            The number
        """
        text = value.strip()

        if len(text) <= 12:
            return parse_number_lbyl(text)
        return parse_number_eafp(text)
    
    def calculate(self, operation_symbol, a, b):
        """
        Perform a calculation.
        
        Args:
            operation_symbol: '+', 'pow', 'root', etc.
            a: First number
            b: Second number
            
        Returns:
            The calculation result
        """
        # Create operation using Factory Pattern
        operation = OperationFactory.create(operation_symbol)
        
        calc = Calculation(
            operation=operation,
            operand1=a,
            operand2=b
        )
        
        # Perform calculation using Strategy Pattern
        result = calc.perform(self._strategy)
        
        # Add to history
        self.history.add(
            calc.created_at.isoformat(),
            str(calc),
            result
        )
        
        # Save state for undo
        self._caretaker.push(HistoryMemento(self.history.df.copy(deep=True)))
        
        # Notify all observers
        self._notify_observers(calc, result)
        
        return result
    
    def clear(self):
        """Clear all history."""
        self.history.clear()
        # Save state for undo
        self._caretaker.push(HistoryMemento(self.history.df.copy(deep=True)))
    
    def undo(self):
        """Undo the last change to history."""
        memento = self._caretaker.undo()
        self.history.df = memento.df.copy(deep=True)
    
    def redo(self):
        """Redo the last undone change."""
        memento = self._caretaker.redo()
        self.history.df = memento.df.copy(deep=True)
    
    def save(self, path=None):
        """
        Save history to a CSV file.
        
        Args:
            path: File path (uses config as default)
        """
        self.history.save_csv(path or self.config.history_file)
    
    def load(self, path=None):
        """
        Load history from a CSV file.
        
        Args:
            path: File path (uses config as default)
        """
        self.history = History.load_csv(path or self.config.history_file)
        
        # Reset undo/redo system and history
        self._caretaker = HistoryCaretaker()
        self._caretaker.push(HistoryMemento(History.empty().df.copy(deep=True)))
        self._caretaker.push(HistoryMemento(self.history.df.copy(deep=True)))
    
    def history_text(self, n=10):
        """
        Get history as a string.
        
        Args:
            n: Number of recent calculations to show, default is 10
            
        Returns:
            Text of history
        """
        if self.history.is_empty():
            return "No history of calculations"
        
        # Build list of history
        lines = []
        for _, row in self.history.last(n).iterrows():
            lines.append(f"{row['expression']} = {row['result']}")
        
        return "\n".join(lines)
    
    def help_text(self):
        """
        Returns:
            String with help information
        """
        return (
            "Commands:\n"
            "  help                 Show this help\n"
            "  history              Show history\n"
            "  clear                Clear history\n"
            "  undo                 Undo last change\n"
            "  redo                 Redo last undone change\n"
            "  save [path]          Save history to CSV\n"
            "  load [path]          Load history from CSV\n"
            "  exit | quit          Exit\n\n"
            "Operations:\n"
            "  +  -  *  /  ^  pow  root\n"
            "Examples:\n"
            "  + 2 3\n"
            "  2 + 3\n"
            "  root 9 2\n"
        )


class CalculatorREPL:
    """
    REPL: Read-Eval-Print Loop
    """
    
    def __init__(self, calculator=None):
        """
        Create a REPL.
        
        Args:
            calculator: Optional Calculator object (creates new one if None)
        """
        self.calculator = calculator or Calculator()
    
    def process_line(self, line):
        """
        Process line of user input.
        
        Args:
            line: The user's input
            
        Returns:
            Response string to show user (or exit)
        """
        # Parse the line
        parsed = parse_repl_line(line)
        
        # Handle commands
        if parsed.kind == "command":
            cmd = parsed.command
            
            if cmd in {"exit", "quit"}:
                return "__exit__"
            
            if cmd == "help":
                return self.calculator.help_text()
            
            if cmd == "history":
                return self.calculator.history_text()
            
            if cmd == "clear":
                self.calculator.clear()
                return "History cleared"
            
            if cmd == "undo":
                self.calculator.undo()
                return "Undone"
            
            if cmd == "redo":
                self.calculator.redo()
                return "Redone"
            
            if cmd == "save":
                path = parsed.args[0] if parsed.args else None
                self.calculator.save(path)
                return "Saved"
            
            if cmd == "load":
                path = parsed.args[0] if parsed.args else None
                self.calculator.load(path)
                return "Loaded"
            
            if cmd == "noop":
                # Empty line
                return ""
            
            # Invalid command
            return "ERROR Invalid input. Type 'help' for valid commands."
        
        try:
            a = self.calculator.parse_number(parsed.a or "")
            b = self.calculator.parse_number(parsed.b or "")
            
            result = self.calculator.calculate(parsed.op or "", a, b)
            
            return f"Result: {result}"
        
        except (InvalidNumberError, InvalidOperationError, ZeroDivisionError, ValueError) as e:
            return f"ERROR: {e}"
    
    def run(self):
        """
        Run the REPL
        """
        print(self.calculator.help_text())
        
        while True:
            line = input("calc> ")
            
            output = self.process_line(line)
            
            if output == "__exit__":
                break
            
            if output:
                print(output)


def main():
    """Creates and runs the REPL."""
    CalculatorREPL().run()


if __name__ == "__main__":  # pragma: no cover
    main()