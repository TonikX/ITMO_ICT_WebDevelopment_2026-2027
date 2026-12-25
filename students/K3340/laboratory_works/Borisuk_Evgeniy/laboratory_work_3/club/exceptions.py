"""Domain conflicts to be translated to HTTP 409 by the API."""


class ConflictError(Exception):
    """The requested change conflicts with existing reservations or catalog state."""
