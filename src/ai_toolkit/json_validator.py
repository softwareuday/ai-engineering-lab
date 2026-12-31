"""Validates that parsed JSON has the expected record-list structure."""

from __future__ import annotations

from typing import Any

from ai_toolkit.exceptions import JsonStructureError


class JsonValidator:
    """Validates the *structure* of parsed JSON.

    Expected shapes:
        - A JSON array of objects: ``[{"id": 1, ...}, ...]``
        - Or an object containing a record array under ``records_key``:
          ``{"records": [{"id": 1, ...}, ...]}``
    """

    def validate(
        self,
        raw: object,
        records_key: str | None = None,
    ) -> list[dict[str, Any]]:
        """Validate and return the list of record dicts.

        Args:
            raw: Parsed JSON value returned by JsonReader.
            records_key: Optional key to extract from a wrapper object.

        Returns:
            A list of record dictionaries.

        Raises:
            JsonStructureError: If the structure does not match the contract.
        """
        data: object = raw

        if records_key is not None:
            if not isinstance(raw, dict):
                raise JsonStructureError(
                    f"Expected a JSON object with key '{records_key}', "
                    f"got {type(raw).__name__}"
                )
            if records_key not in raw:
                raise JsonStructureError(
                    f"Missing required key '{records_key}' in JSON object"
                )
            data = raw[records_key]

        if not isinstance(data, list):
            raise JsonStructureError(
                f"Expected a JSON array of records, got {type(data).__name__}"
            )

        for index, item in enumerate(data):
            if not isinstance(item, dict):
                raise JsonStructureError(
                    f"Record at index {index} is {type(item).__name__}, "
                    f"expected JSON object"
                )

        return data