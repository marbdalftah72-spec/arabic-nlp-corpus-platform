"""Typed errors for the platform."""
class CorpusError(Exception):
    """Base error."""
class ValidationError(CorpusError):
    """Invalid document, span, config or payload."""
class NotFoundError(CorpusError):
    """Requested document does not exist."""
class DuplicateError(CorpusError):
    """Duplicate identifier."""
class ExportError(CorpusError):
    """Export could not be produced."""
