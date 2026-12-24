"""Lazy imports for optional dependencies (ir_datasets, multivalue, transformers models).

The tests and the smoke run never need these; a step that does gets an install hint
instead of a bare ImportError.
"""

import importlib


def require(module: str, hint: str):
    """Import ``module`` or raise ImportError saying how to install it."""
    try:
        return importlib.import_module(module)
    except ImportError as e:
        raise ImportError(f"'{module}' is needed for this step but is not installed. {hint}") from e
