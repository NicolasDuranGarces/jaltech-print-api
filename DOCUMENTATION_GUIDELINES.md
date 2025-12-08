# English Documentation Guidelines

## 📚 Overview

All code documentation in this project **MUST** be written in English. This includes:
- Docstrings (functions, classes, methods, modules)
- Inline comments
- Variable names
- Type hints
- Error messages
- Log messages

## ✅ Requirements

### 1. Documentation Coverage
- **Minimum**: 80% of all functions, classes, and methods must have docstrings
- **Verified by**: `interrogate` tool in CI pipeline
- **Local check**: `make docs-coverage`

### 2. Docstring Style
- **Standard**: Google-style docstrings (PEP 257 compliant)
- **Verified by**: `pydocstyle` tool in CI pipeline
- **Local check**: `make docs-style`

### 3. Language Verification
- **Requirement**: All documentation must be in English
- **Verified by**: Automated Spanish keyword detection in CI
- **Warning only**: Won't fail the build, but will warn you

## 📝 Docstring Examples

### Function Docstring

```python
def print_receipt(order_id: int, items: list[str], total: float) -> bool:
    """Print a receipt for the given order.
    
    Args:
        order_id: Unique identifier for the order
        items: List of item names in the order
        total: Total price of the order
        
    Returns:
        True if printing was successful, False otherwise
        
    Raises:
        PrinterException: If the printer is not connected
        
    Example:
        >>> print_receipt(123, ["Coffee", "Croissant"], 5.50)
        True
    """
    # Implementation here
    pass
```

### Class Docstring

```python
class PrinterService:
    """Service for managing thermal printer operations.
    
    This class handles all communication with the thermal printer,
    including text printing, image printing, and cash drawer control.
    
    Attributes:
        printer: The ESC/POS printer instance
        config: Printer configuration settings
        is_connected: Whether the printer is currently connected
        
    Example:
        >>> service = PrinterService()
        >>> service.connect()
        >>> service.print_text("Hello World")
    """
    
    def __init__(self, config: PrinterConfig):
        """Initialize the printer service.
        
        Args:
            config: Configuration object for the printer
        """
        self.config = config
```

### Module Docstring

```python
"""Thermal printer service module.

This module provides functionality for interacting with ESC/POS
thermal printers via USB connection. It supports text printing,
image printing, barcode generation, and cash drawer control.
"""

from typing import Optional
import usb.core
```

## 🚫 Common Mistakes to Avoid

### ❌ Wrong: Spanish Documentation

```python
def calcular_total(items: list) -> float:
    """Calcula el total de la orden.
    
    Args:
        items: Lista de items en la orden
        
    Returns:
        El total calculado
    """
    pass
```

### ✅ Correct: English Documentation

```python
def calculate_total(items: list) -> float:
    """Calculate the total for the order.
    
    Args:
        items: List of items in the order
        
    Returns:
        The calculated total
    """
    pass
```

### ❌ Wrong: No Docstring

```python
def process_payment(amount: float):
    # Process the payment
    return True
```

### ✅ Correct: Properly Documented

```python
def process_payment(amount: float) -> bool:
    """Process a payment transaction.
    
    Args:
        amount: Payment amount in local currency
        
    Returns:
        True if payment was successful, False otherwise
    """
    # Process the payment
    return True
```

## 🔧 Local Verification

### Check Documentation Coverage
```bash
make docs-coverage
```

This will:
- Scan all Python files in `app/`
- Report coverage percentage
- Fail if coverage < 80%
- Show which items are missing docstrings

### Check Docstring Style
```bash
make docs-style
```

This will:
- Check that docstrings follow PEP 257
- Verify Google-style conventions
- Report any style violations

### Run All Documentation Checks
```bash
make check-all
```

This includes:
- Linting (ruff)
- Type checking (mypy)
- Security scanning (bandit)
- Code complexity (radon)
- Documentation coverage (interrogate)
- Docstring style (pydocstyle)

## 📊 CI Pipeline Integration

The documentation checks are integrated into the CI pipeline:

### Job: `documentation`
- **Runs on**: Every push and pull request
- **Checks**:
  1. Documentation coverage ≥ 80%
  2. PEP 257 compliance (Google style)
  3. English-only content verification

### Artifacts Generated
- `documentation-badge`: SVG badge showing coverage percentage

## 💡 Tips for Writing Good Docstrings

1. **Be Concise**: Explain what the code does, not how
2. **Use Present Tense**: "Calculate total" not "Calculates total"
3. **Document All Parameters**: Include type hints and descriptions
4. **Document Return Values**: Explain what is returned
5. **Document Exceptions**: List all exceptions that can be raised
6. **Add Examples**: Show usage examples when helpful
7. **Keep it Updated**: Update docstrings when changing code

## 📖 Additional Resources

- [PEP 257 - Docstring Conventions](https://peps.python.org/pep-0257/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Interrogate Documentation](https://interrogate.readthedocs.io/)
- [pydocstyle Documentation](http://www.pydocstyle.org/)

---

**Remember**: Good documentation is as important as good code! 📚✨
