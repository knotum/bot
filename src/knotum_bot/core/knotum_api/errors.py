class KnotumApiError(Exception):
    """Base class for knotum API-related errors."""


class KnotumApiUnavailable(KnotumApiError):
    """Raised when the knotum API is unavailable."""


class KnotumApiTimeout(KnotumApiError):
    """Raised when a request to the knotum API times out."""


class KnotumApiClientAuthenticationError(KnotumApiError):
    """Raised when the knotum API client fails to authenticate."""


class KnotumApiResponseError(KnotumApiError):
    """Raised when the knotum API returns an unexpected response."""
