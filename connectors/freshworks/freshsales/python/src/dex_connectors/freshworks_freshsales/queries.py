# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Freshsales account, contact, deal, appointment, and activity Queries."""

from collections.abc import Callable
from typing import Generic, TypeVar, cast

from dex_connectors.sdk import Call, FailureKind, QueryAttempt, QueryDefinition, Receipt

from ._generated import definitions, models
from .client import Client, _contact_metadata, _failure, _invalid, _Outcome, _valid_contact_id

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Record = TypeVar("_Record")


class _Query(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        empty: Callable[[], _Output],
        path: Callable[[_Input], str | None],
        decode: Callable[[object, _Input], _Output],
        *,
        branch: str = "listed",
        has_not_found: bool = False,
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._path = path
        self._decode = decode
        self._branch = branch
        self._has_not_found = has_not_found

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Validate the input, read from Freshsales, and decode public metadata."""
        operation = self._definition.operation.operation_id
        path = self._path(input)
        if path is None:
            return _failure(
                operation, "defect", FailureKind.VALIDATION, "Freshsales ID, page, or filter is invalid"
            ).with_empty(self._empty())
        response = await self._client.get(call, operation, path, self._has_not_found)
        if isinstance(response, _Outcome):
            return response.with_empty(self._empty())
        try:
            output = self._decode(response, input)
        except ValueError:
            return _invalid(operation, self._empty())
        return QueryAttempt.branch_result(self._branch, output, Receipt())


def _record_path(path: str, record_id: str) -> str | None:
    return f"{path}/{record_id}" if _valid_contact_id(record_id) else None


def _page_path(path: str, page: int, separator: str = "?") -> str | None:
    if type(page) is int and 0 <= page <= 10_000:
        return f"{path}{separator}page={page or 1}"
    return None


def _view_path(path: str, view_id: str, page: int) -> str | None:
    return _page_path(f"{path}/view/{view_id}", page) if _valid_contact_id(view_id) else None


def _appointment_path(input: models.ListAppointmentsInput) -> str | None:
    if input.filter not in ("open", "complete"):
        return None
    return _page_path(f"/appointments?filter={input.filter}", input.page, "&")


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("Freshsales response object missing")
    return cast(dict[str, object], value)


def _positive_id(record: dict[str, object]) -> int:
    value = record.get("id")
    if type(value) is not int or not 0 < value <= (1 << 63) - 1:
        raise ValueError("Freshsales record ID is invalid")
    return value


def _wire_text(record: dict[str, object], field: str, *, required: bool = False) -> str:
    value = record.get(field)
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and value == ""):
        raise ValueError("Freshsales record text is invalid")
    return value


def _records(
    document: dict[str, object], envelope: str, decode: Callable[[object], _Record]
) -> tuple[_Record, ...]:
    items = document.get(envelope)
    if not isinstance(items, list):
        raise ValueError("Freshsales record list missing")
    return tuple(decode(item) for item in items)


def _total(document: dict[str, object], *, required: bool = False) -> int:
    if required and "meta" not in document:
        raise ValueError("Freshsales page metadata missing")
    meta = document.get("meta")
    total = _object(meta).get("total") if meta is not None else None
    if total is None:
        return 0
    if type(total) is not int or not 0 <= total <= (1 << 63) - 1:
        raise ValueError("Freshsales page total is invalid")
    return total


def _crm_record(raw: object) -> models.CRMRecordMetadata:
    record = _object(raw)
    return models.CRMRecordMetadata(_positive_id(record), _wire_text(record, "name", required=True))


def _crm_view(raw: object) -> models.CRMViewMetadata:
    record = _crm_record(raw)
    return models.CRMViewMetadata(record.id, record.name)


def _crm_page(raw: object, envelope: str, page: int) -> models.CRMRecordsPage:
    document = _object(raw)
    return models.CRMRecordsPage(
        _records(document, envelope, _crm_record), page or 1, _total(document, required=True)
    )


def _contact_record(raw: object) -> models.ContactMetadata:
    record = _contact_metadata(raw)
    if record is None or record.id > (1 << 63) - 1:
        raise ValueError("Freshsales contact is invalid")
    return record


def _contact_page(raw: object, page: int) -> models.ContactsPage:
    document = _object(raw)
    return models.ContactsPage(_records(document, "contacts", _contact_record), page or 1, _total(document))


def _appointment(raw: object) -> models.AppointmentMetadata:
    record = _object(raw)
    return models.AppointmentMetadata(
        _positive_id(record),
        _wire_text(record, "title", required=True),
        _wire_text(record, "from_date"),
        _wire_text(record, "end_date"),
    )


def _appointment_page(raw: object) -> models.AppointmentPage:
    document = _object(raw)
    return models.AppointmentPage(_records(document, "appointments", _appointment), _total(document))


def _sales_activity(raw: object) -> models.SalesActivityMetadata:
    record = _object(raw)
    return models.SalesActivityMetadata(
        _positive_id(record),
        _wire_text(record, "title", required=True),
        _wire_text(record, "start_date"),
        _wire_text(record, "end_date"),
    )


def _sales_activity_page(raw: object) -> models.SalesActivityPage:
    document = _object(raw)
    return models.SalesActivityPage(_records(document, "sales_activities", _sales_activity), _total(document))


class ListContactsOperation(_Query[models.ListContactsInput, models.ContactsPage]):
    """List one page of contacts from an accessible view."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CONTACTS_DEFINITION,
            models.ContactsPage,
            lambda input: _view_path("/contacts", input.view_id, input.page),
            lambda raw, input: _contact_page(raw, input.page),
            branch="listed",
            has_not_found=True,
        )


class ListAccountViewsOperation(_Query[models.ListAccountViewsInput, models.CRMViews]):
    """List available sales account views."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_ACCOUNT_VIEWS_DEFINITION,
            models.CRMViews,
            lambda _: "/sales_accounts/filters",
            lambda raw, _: models.CRMViews(_records(_object(raw), "filters", _crm_view)),
            branch="listed",
            has_not_found=False,
        )


class GetAccountOperation(_Query[models.GetAccountInput, models.CRMRecordMetadata]):
    """Read one sales account identity and name."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_ACCOUNT_DEFINITION,
            models.CRMRecordMetadata,
            lambda input: _record_path("/sales_accounts", input.account_id),
            lambda raw, _: _crm_record(_object(raw).get("sales_account")),
            branch="found",
            has_not_found=True,
        )


class ListAccountsOperation(_Query[models.ListAccountsInput, models.CRMRecordsPage]):
    """List one page of sales accounts from a view."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_ACCOUNTS_DEFINITION,
            models.CRMRecordsPage,
            lambda input: _view_path("/sales_accounts", input.view_id, input.page),
            lambda raw, input: _crm_page(raw, "sales_accounts", input.page),
            branch="listed",
            has_not_found=True,
        )


class ListDealViewsOperation(_Query[models.ListDealViewsInput, models.CRMViews]):
    """List available deal views."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_DEAL_VIEWS_DEFINITION,
            models.CRMViews,
            lambda _: "/deals/filters",
            lambda raw, _: models.CRMViews(_records(_object(raw), "filters", _crm_view)),
            branch="listed",
            has_not_found=False,
        )


class GetDealOperation(_Query[models.GetDealInput, models.CRMRecordMetadata]):
    """Read one deal identity and name."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_DEAL_DEFINITION,
            models.CRMRecordMetadata,
            lambda input: _record_path("/deals", input.deal_id),
            lambda raw, _: _crm_record(_object(raw).get("deal")),
            branch="found",
            has_not_found=True,
        )


class ListDealsOperation(_Query[models.ListDealsInput, models.CRMRecordsPage]):
    """List one page of deals from a view."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_DEALS_DEFINITION,
            models.CRMRecordsPage,
            lambda input: _view_path("/deals", input.view_id, input.page),
            lambda raw, input: _crm_page(raw, "deals", input.page),
            branch="listed",
            has_not_found=True,
        )


class GetAppointmentOperation(_Query[models.GetAppointmentInput, models.AppointmentMetadata]):
    """Read one appointment by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_APPOINTMENT_DEFINITION,
            models.AppointmentMetadata,
            lambda input: _record_path("/appointments", input.appointment_id),
            lambda raw, _: _appointment(_object(raw).get("appointment")),
            branch="found",
            has_not_found=True,
        )


class ListAppointmentsOperation(_Query[models.ListAppointmentsInput, models.AppointmentPage]):
    """List appointments with the required provider filter."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_APPOINTMENTS_DEFINITION,
            models.AppointmentPage,
            _appointment_path,
            lambda raw, _: _appointment_page(raw),
            branch="listed",
            has_not_found=False,
        )


class GetSalesActivityOperation(_Query[models.GetSalesActivityInput, models.SalesActivityMetadata]):
    """Read one sales activity by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_SALES_ACTIVITY_DEFINITION,
            models.SalesActivityMetadata,
            lambda input: _record_path("/sales_activities", input.sales_activity_id),
            lambda raw, _: _sales_activity(_object(raw).get("sales_activity")),
            branch="found",
            has_not_found=True,
        )


class ListSalesActivitiesOperation(_Query[models.ListSalesActivitiesInput, models.SalesActivityPage]):
    """List one page of sales activities."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_SALES_ACTIVITIES_DEFINITION,
            models.SalesActivityPage,
            lambda input: _page_path("/sales_activities", input.page),
            lambda raw, _: _sales_activity_page(raw),
            branch="listed",
            has_not_found=False,
        )
