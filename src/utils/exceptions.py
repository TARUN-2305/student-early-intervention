"""Core exception classes for the early-warning assistant system."""


class EarlyWarningException(Exception):
    """Base exception for all early-warning system errors."""
    pass


class DataLeakageError(EarlyWarningException):
    """Raised when features contain post-checkpoint or leaked information."""
    pass


class DatasetNotFoundError(EarlyWarningException, FileNotFoundError):
    """Raised when an expected dataset file or directory cannot be located."""
    pass


class CalibrationError(EarlyWarningException):
    """Raised when model probability calibration fails or degrades reliability."""
    pass


class ResourceNotFoundError(EarlyWarningException):
    """Raised when no matching learning resource can be found for a weakness."""
    pass


class CounterfactualSearchError(EarlyWarningException):
    """Raised when counterfactual perturbation search fails or violates constraints."""
    pass
