"""Utility functions for envelope normalization and parameter building."""

from __future__ import annotations

from typing import Any

from tecdoc_client.exceptions import TecdocAPIError


def normalize_response(response: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalize a TecdocToCat API response into a flat list of dicts.

    Supports two envelope patterns:

    - **Pattern A**: ``{"data": {"array": [...]}}`` — extracts and returns ``data.array``.
    - **Pattern B**: first top-level field whose value is a list (e.g. ``{"articles": [...]}``).

    Args:
        response: The raw JSON response dict from the API.

    Returns:
        A list of dictionaries extracted from the response envelope.

    Raises:
        TecdocAPIError: If neither Pattern A nor Pattern B is recognized.
    """
    # Pattern A: {"data": {"array": [...]}}
    if (
        "data" in response
        and isinstance(response["data"], dict)
        and "array" in response["data"]
    ):
        array = response["data"]["array"]
        if isinstance(array, list):
            return array

    # Pattern B: find first top-level field whose value is a list
    for value in response.values():
        if isinstance(value, list):
            return value

    msg = (
        "Unrecognized response format. "
        "Expected Pattern A (data.array) or Pattern B (named array field). "
        f"Got top-level keys: {list(response.keys())}"
    )
    raise TecdocAPIError(msg)


def split_batch(values: list[Any], chunk_size: int = 25) -> list[list[Any]]:
    """Split a list into fixed-size chunks.

    Args:
        values: The list to split.
        chunk_size: Maximum size of each chunk (default: 25).

    Returns:
        List of sub-lists, each at most *chunk_size* long.
    """
    return [values[i : i + chunk_size] for i in range(0, len(values), chunk_size)]


def build_array_param(values: list[Any]) -> dict[str, list[Any]]:
    """Wrap a list in the ``{"array": [...]}`` format expected by the API for list parameters.

    Args:
        values: The list of values to wrap.

    Returns:
        A dict with a single ``array`` key containing the input list.
    """
    return {"array": values}
