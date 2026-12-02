import inspect
from collections.abc import Awaitable, Callable
from functools import wraps
from http import HTTPStatus
from typing import Any

import httpx
from skillforge_client.errors import UnexpectedStatus
from skillforge_client.types import Response

from .errors import (
    KnotumApiClientAuthenticationError,
    KnotumApiResponseError,
    KnotumApiTimeout,
    KnotumApiUnavailable,
)


def require_response[T](
    response: Response[Any],
    *,
    status: HTTPStatus,
    model: type[T],
) -> T:
    """Return a successful parsed response or raise a knotum API error."""

    _raise_common_response_error(response)

    if response.status_code != status:
        raise KnotumApiResponseError(
            f"Expected knotum API HTTP {status.value}, received HTTP {response.status_code.value}"
        )

    if not isinstance(response.parsed, model):
        raise KnotumApiResponseError(f"Expected knotum API response model {model.__name__}")

    return response.parsed


def require_no_content(
    response: Response[Any],
    *,
    status: HTTPStatus = HTTPStatus.NO_CONTENT,
) -> None:
    """Validate a successful knotum API response without a payload."""

    _raise_common_response_error(response)

    if response.status_code != status:
        raise KnotumApiResponseError(
            f"Expected knotum API HTTP {status.value}, received HTTP {response.status_code.value}"
        )

    if response.parsed is not None:
        raise KnotumApiResponseError("Expected an empty knotum API response")


def _raise_common_response_error(response: Response[Any]) -> None:
    if response.status_code == HTTPStatus.UNAUTHORIZED:
        raise KnotumApiClientAuthenticationError("knotum API rejected the access token")

    if response.status_code == HTTPStatus.FORBIDDEN:
        raise KnotumApiResponseError("knotum API rejected the client scope")

    if response.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR:
        raise KnotumApiUnavailable(f"knotum API returned HTTP {response.status_code.value}")


def translate_knotum_api_errors[**P, R](func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
    @wraps(func)
    async def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except httpx.TimeoutException as exc:
            raise KnotumApiTimeout("knotum API did not answer in time") from exc
        except httpx.TransportError as exc:
            raise KnotumApiUnavailable("knotum API is currently unavailable") from exc
        except UnexpectedStatus as exc:
            raise KnotumApiResponseError(f"knotum API returned HTTP {exc.status_code}") from exc

    return wrapped


def knotum_api_boundary[R](cls: type[R]) -> type[R]:
    for name, attribute in vars(cls).items():
        if name.startswith("_") or name == "close":
            continue

        if inspect.iscoroutinefunction(attribute):
            setattr(cls, name, translate_knotum_api_errors(attribute))

    return cls
