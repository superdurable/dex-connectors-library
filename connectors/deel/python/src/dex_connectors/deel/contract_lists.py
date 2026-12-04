# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Request paths and public field projections for Deel contract lists."""

from typing import Any
from urllib.parse import urlencode

from . import models


def valid_contract_id(value: object) -> bool:
    return (
        isinstance(value, str)
        and 1 <= len(value) <= 128
        and value.isascii()
        and all(character.isalnum() or character in "-_" for character in value)
    )


def _validate_cursor(cursor: str) -> None:
    if not isinstance(cursor, str) or len(cursor.encode()) > 4096 or any(c in cursor for c in "\0\r\n"):
        raise ValueError("Invalid Deel cursor")


def _page_path(path: str, key: str, cursor: str, limit: int) -> str:
    _validate_cursor(cursor)
    if type(limit) is not int or not 0 <= limit <= 100:
        raise ValueError("Invalid Deel page limit")
    query = {}
    if cursor:
        query[key] = cursor
    if limit:
        query["limit"] = str(limit)
    return path + "?" + urlencode(query) if query else path


def contracts_path(request: models.ListContractsInput) -> str:
    return _page_path("/contracts", "after_cursor", request.after_cursor, request.limit)


def _contract_path(contract_id: str) -> str:
    if not valid_contract_id(contract_id):
        raise ValueError("Invalid Deel contract ID")
    return "/contracts/" + contract_id


def tasks_path(request: models.ListContractTasksInput) -> str:
    return _contract_path(request.contract_id) + "/tasks"


def amendments_path(request: models.ListContractAmendmentsInput) -> str:
    return _page_path(
        _contract_path(request.contract_id) + "/amendments", "cursor", request.cursor, request.limit
    )


def reasons_path(request: models.ListTerminationReasonsInput) -> str:
    return _page_path("/contracts/termination-reasons", "cursor", request.cursor, request.limit)


def _rows(wire: dict[str, Any], maximum: int) -> list[dict[str, Any]]:
    data = wire.get("data")
    if not isinstance(data, list) or len(data) > maximum or not all(isinstance(row, dict) for row in data):
        raise ValueError("Invalid Deel list")
    return data


def _text(row: dict[str, Any], key: str, *, required: bool = False) -> str:
    value = row.get(key)
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError("Invalid Deel field")
    return value


def contract_page(wire: dict[str, Any]) -> models.ContractPage:
    contracts = []
    for row in _rows(wire, 100):
        contract_id = _text(row, "id", required=True)
        if not valid_contract_id(contract_id):
            raise ValueError("Invalid Deel contract ID")
        contracts.append(
            models.ContractStatus(
                contract_id, _text(row, "type", required=True), _text(row, "status", required=True)
            )
        )
    page = wire.get("page")
    if page is not None and not isinstance(page, dict):
        raise ValueError("Invalid Deel page")
    cursor = _text(page or {}, "cursor")
    _validate_cursor(cursor)
    return models.ContractPage(tuple(contracts), cursor)


def contract_tasks(wire: dict[str, Any]) -> models.ContractTaskList:
    return models.ContractTaskList(
        tuple(
            models.ContractTask(_text(row, "id", required=True), _text(row, "status", required=True))
            for row in _rows(wire, 1000)
        )
    )


def _next_cursor(wire: dict[str, Any], key: str) -> str:
    cursor = _text(wire, key)
    _validate_cursor(cursor)
    has_more = wire.get("has_more")
    if (has_more is not None and type(has_more) is not bool) or (has_more and not cursor):
        raise ValueError("Invalid Deel continuation")
    return cursor if has_more else ""


def amendment_page(wire: dict[str, Any]) -> models.ContractAmendmentPage:
    amendments = tuple(
        models.ContractAmendment(
            _text(row, "id", required=True), _text(row, "status", required=True), _text(row, "sign_status")
        )
        for row in _rows(wire, 100)
    )
    return models.ContractAmendmentPage(amendments, _next_cursor(wire, "cursor"))


def termination_reason_page(wire: dict[str, Any]) -> models.TerminationReasonPage:
    reasons = tuple(
        models.TerminationReason(
            _text(row, "id", required=True), _text(row, "name", required=True), _text(row, "frequency")
        )
        for row in _rows(wire, 100)
    )
    return models.TerminationReasonPage(reasons, _next_cursor(wire, "next_cursor"))
