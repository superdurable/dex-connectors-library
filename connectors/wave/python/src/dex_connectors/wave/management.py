# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Wave customer, product, and invoice operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from typing import Any, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import graphql
from ._generated import definitions
from .client import Client, _Exchange, _valid_graphql_id
from .models import (
    ApproveInvoiceInput,
    ArchiveProductInput,
    CreateCustomerInput,
    CreateInvoiceInput,
    CreateProductInput,
    CustomerPage,
    CustomerProfile,
    DeleteCustomerInput,
    DeletedCustomer,
    DeletedInvoice,
    DeleteInvoiceInput,
    GetInvoiceInput,
    GetProductInput,
    InvoicePage,
    InvoiceProfile,
    ListCustomersInput,
    ListInvoicesInput,
    ListProductsInput,
    ProductPage,
    ProductProfile,
    SendInvoiceInput,
    SentInvoice,
    UpdateCustomerInput,
    UpdateInvoiceInput,
    UpdateProductInput,
)

_Output = TypeVar("_Output")
_Node = TypeVar("_Node")
_JSON = dict[str, Any]
_REFUSAL_STATUSES = (400, 401, 403, 404, 411, 413, 414, 415, 422)


@dataclass(frozen=True, slots=True)
class _Write:
    query: str
    field: str
    branch: str
    resource: str = ""
    definition: MutationDefinition | None = None


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Wave client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Wave client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Return the stable Call ID for one logical write."""
        return IdempotencyKey(call_id)


class ListCustomersOperation(_Query):
    """List one page of customers for a business."""

    _definition = definitions.LIST_CUSTOMERS_DEFINITION

    async def invoke(self, call: Call, input: ListCustomersInput) -> QueryAttempt[CustomerPage]:
        """Run the operation with the generated contract."""
        return await _read(
            self.client,
            call,
            graphql.LIST_CUSTOMERS,
            _list_variables(input.business_id, input.page, input.page_size),
            "customers",
            "listed",
            CustomerPage(),
            lambda value: _page(CustomerPage, _customer, input.business_id, value),
        )


class CreateCustomerOperation(_Mutation):
    """Create a named customer in a business."""

    _definition = definitions.CREATE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: CreateCustomerInput) -> MutationAttempt[CustomerProfile]:
        """Run the operation with the generated contract."""
        values = (
            {"businessId": input.business_id, "name": input.name}
            if _valid_graphql_id(input.business_id) and _name(input.name)
            else None
        )

        def parse(value: object) -> CustomerProfile:
            output = _customer(input.business_id, value)
            return _confirmed(output, output.name == input.name)

        return await _write(
            self.client,
            call,
            _Write(
                graphql.CREATE_CUSTOMER,
                "customerCreate",
                "created",
                "customer",
                definitions.CREATE_CUSTOMER_DEFINITION,
            ),
            values,
            CustomerProfile(),
            parse,
        )


class UpdateCustomerOperation(_Mutation):
    """Replace a customer's name by ID."""

    _definition = definitions.UPDATE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: UpdateCustomerInput) -> MutationAttempt[CustomerProfile]:
        """Run the operation with the generated contract."""
        values = (
            {"id": input.customer_id, "name": input.name}
            if _valid_graphql_id(input.business_id)
            and _valid_graphql_id(input.customer_id)
            and _name(input.name)
            else None
        )

        def parse(value: object) -> CustomerProfile:
            output = _customer(input.business_id, value)
            return _confirmed(output, output.id == input.customer_id and output.name == input.name)

        return await _write(
            self.client,
            call,
            _Write(graphql.UPDATE_CUSTOMER, "customerPatch", "updated", "customer"),
            values,
            CustomerProfile(),
            parse,
        )


class DeleteCustomerOperation(_Mutation):
    """Delete a customer by ID."""

    _definition = definitions.DELETE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: DeleteCustomerInput) -> MutationAttempt[DeletedCustomer]:
        """Run the operation with the generated contract."""
        values = {"id": input.customer_id} if _valid_graphql_id(input.customer_id) else None
        return await _write(
            self.client,
            call,
            _Write(graphql.DELETE_CUSTOMER, "customerDelete", "deleted", ""),
            values,
            DeletedCustomer(),
            lambda _: DeletedCustomer(input.customer_id),
        )


class ListProductsOperation(_Query):
    """List one page of products and services for a business."""

    _definition = definitions.LIST_PRODUCTS_DEFINITION

    async def invoke(self, call: Call, input: ListProductsInput) -> QueryAttempt[ProductPage]:
        """Run the operation with the generated contract."""
        return await _read(
            self.client,
            call,
            graphql.LIST_PRODUCTS,
            _list_variables(input.business_id, input.page, input.page_size),
            "products",
            "listed",
            ProductPage(),
            lambda value: _page(ProductPage, _product, input.business_id, value),
        )


class GetProductOperation(_Query):
    """Read a product by business and product IDs."""

    _definition = definitions.GET_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: GetProductInput) -> QueryAttempt[ProductProfile]:
        """Run the operation with the generated contract."""
        return await _read(
            self.client,
            call,
            graphql.GET_PRODUCT,
            _get_variables(input.business_id, "productId", input.product_id),
            "product",
            "found",
            ProductProfile(),
            lambda value: _lookup(_product, input.business_id, input.product_id, value),
        )


class CreateProductOperation(_Mutation):
    """Create a priced product in a business."""

    _definition = definitions.CREATE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: CreateProductInput) -> MutationAttempt[ProductProfile]:
        """Run the operation with the generated contract."""
        values = (
            {
                "businessId": input.business_id,
                "name": input.name,
                "unitPrice": input.unit_price,
                "incomeAccountId": input.income_account_id,
                **({"description": input.description} if input.description else {}),
            }
            if _valid_graphql_id(input.business_id)
            and _valid_graphql_id(input.income_account_id)
            and _name(input.name)
            and _price(input.unit_price)
            else None
        )

        def parse(value: object) -> ProductProfile:
            output = _product(input.business_id, value)
            return _confirmed(output, output.name == input.name)

        return await _write(
            self.client,
            call,
            _Write(
                graphql.CREATE_PRODUCT,
                "productCreate",
                "created",
                "product",
                definitions.CREATE_PRODUCT_DEFINITION,
            ),
            values,
            ProductProfile(),
            parse,
        )


class UpdateProductOperation(_Mutation):
    """Replace a product's name and unit price."""

    _definition = definitions.UPDATE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: UpdateProductInput) -> MutationAttempt[ProductProfile]:
        """Run the operation with the generated contract."""
        values = (
            {"id": input.product_id, "name": input.name, "unitPrice": input.unit_price}
            if _valid_graphql_id(input.business_id)
            and _valid_graphql_id(input.product_id)
            and _name(input.name)
            and _price(input.unit_price)
            else None
        )

        def parse(value: object) -> ProductProfile:
            output = _product(input.business_id, value)
            return _confirmed(
                output,
                output.id == input.product_id
                and output.name == input.name
                and _same_price(output.unit_price, input.unit_price),
            )

        return await _write(
            self.client,
            call,
            _Write(graphql.UPDATE_PRODUCT, "productPatch", "updated", "product"),
            values,
            ProductProfile(),
            parse,
        )


class ArchiveProductOperation(_Mutation):
    """Archive a product by ID."""

    _definition = definitions.ARCHIVE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: ArchiveProductInput) -> MutationAttempt[ProductProfile]:
        """Run the operation with the generated contract."""
        values = (
            {"id": input.product_id}
            if _valid_graphql_id(input.business_id) and _valid_graphql_id(input.product_id)
            else None
        )

        def parse(value: object) -> ProductProfile:
            output = _product(input.business_id, value)
            return _confirmed(output, output.id == input.product_id and output.is_archived)

        return await _write(
            self.client,
            call,
            _Write(graphql.ARCHIVE_PRODUCT, "productArchive", "archived", "product"),
            values,
            ProductProfile(),
            parse,
        )


class ListInvoicesOperation(_Query):
    """List one page of invoices for a business."""

    _definition = definitions.LIST_INVOICES_DEFINITION

    async def invoke(self, call: Call, input: ListInvoicesInput) -> QueryAttempt[InvoicePage]:
        """Run the operation with the generated contract."""
        return await _read(
            self.client,
            call,
            graphql.LIST_INVOICES,
            _list_variables(input.business_id, input.page, input.page_size),
            "invoices",
            "listed",
            InvoicePage(),
            lambda value: _page(InvoicePage, _invoice, input.business_id, value),
        )


class GetInvoiceOperation(_Query):
    """Read an invoice by business and invoice IDs."""

    _definition = definitions.GET_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: GetInvoiceInput) -> QueryAttempt[InvoiceProfile]:
        """Run the operation with the generated contract."""
        return await _read(
            self.client,
            call,
            graphql.GET_INVOICE,
            _get_variables(input.business_id, "invoiceId", input.invoice_id),
            "invoice",
            "found",
            InvoiceProfile(),
            lambda value: _lookup(_invoice, input.business_id, input.invoice_id, value),
        )


class CreateInvoiceOperation(_Mutation):
    """Create an invoice for one customer and one product."""

    _definition = definitions.CREATE_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: CreateInvoiceInput) -> MutationAttempt[InvoiceProfile]:
        """Run the operation with the generated contract."""
        values = (
            {
                "businessId": input.business_id,
                "customerId": input.customer_id,
                "items": [{"productId": input.product_id}],
            }
            if _valid_graphql_id(input.business_id)
            and _valid_graphql_id(input.customer_id)
            and _valid_graphql_id(input.product_id)
            else None
        )

        def parse(value: object) -> InvoiceProfile:
            output = _invoice(input.business_id, value)
            return _confirmed(output, output.customer_id == input.customer_id)

        return await _write(
            self.client,
            call,
            _Write(
                graphql.CREATE_INVOICE,
                "invoiceCreate",
                "created",
                "invoice",
                definitions.CREATE_INVOICE_DEFINITION,
            ),
            values,
            InvoiceProfile(),
            parse,
        )


class UpdateInvoiceOperation(_Mutation):
    """Replace an invoice title by ID."""

    _definition = definitions.UPDATE_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: UpdateInvoiceInput) -> MutationAttempt[InvoiceProfile]:
        """Run the operation with the generated contract."""
        values = (
            {"id": input.invoice_id, "title": input.title}
            if _valid_graphql_id(input.business_id)
            and _valid_graphql_id(input.invoice_id)
            and _name(input.title)
            else None
        )

        def parse(value: object) -> InvoiceProfile:
            output = _invoice(input.business_id, value)
            return _confirmed(output, output.id == input.invoice_id and output.title == input.title)

        return await _write(
            self.client,
            call,
            _Write(graphql.UPDATE_INVOICE, "invoicePatch", "updated", "invoice"),
            values,
            InvoiceProfile(),
            parse,
        )


class ApproveInvoiceOperation(_Mutation):
    """Approve an invoice by ID."""

    _definition = definitions.APPROVE_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: ApproveInvoiceInput) -> MutationAttempt[InvoiceProfile]:
        """Run the operation with the generated contract."""
        values = (
            {"invoiceId": input.invoice_id}
            if _valid_graphql_id(input.business_id) and _valid_graphql_id(input.invoice_id)
            else None
        )

        def parse(value: object) -> InvoiceProfile:
            output = _invoice(input.business_id, value)
            return _confirmed(output, output.id == input.invoice_id)

        return await _write(
            self.client,
            call,
            _Write(graphql.APPROVE_INVOICE, "invoiceApprove", "approved", "invoice"),
            values,
            InvoiceProfile(),
            parse,
        )


class DeleteInvoiceOperation(_Mutation):
    """Delete an invoice by ID."""

    _definition = definitions.DELETE_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: DeleteInvoiceInput) -> MutationAttempt[DeletedInvoice]:
        """Run the operation with the generated contract."""
        values = {"invoiceId": input.invoice_id} if _valid_graphql_id(input.invoice_id) else None
        return await _write(
            self.client,
            call,
            _Write(graphql.DELETE_INVOICE, "invoiceDelete", "deleted", ""),
            values,
            DeletedInvoice(),
            lambda _: DeletedInvoice(input.invoice_id),
        )


class SendInvoiceOperation(_Mutation):
    """Email an approved invoice to a recipient."""

    _definition = definitions.SEND_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: SendInvoiceInput) -> MutationAttempt[SentInvoice]:
        """Run the operation with the generated contract."""
        values = (
            {"invoiceId": input.invoice_id, "to": input.to, "attachPDF": input.attach_pdf}
            if _valid_graphql_id(input.invoice_id)
            and _recipients(input.to)
            and isinstance(input.attach_pdf, bool)
            else None
        )
        return await _write(
            self.client,
            call,
            _Write(graphql.SEND_INVOICE, "invoiceSend", "sent", "", definitions.SEND_INVOICE_DEFINITION),
            values,
            SentInvoice(),
            lambda _: SentInvoice(input.invoice_id),
        )


def _invalid() -> ValueError:
    return ValueError("Wave returned invalid GraphQL data")


def _object(value: object) -> _JSON:
    if not isinstance(value, dict):
        raise _invalid()
    return value


def _array(value: object) -> list[Any]:
    if not isinstance(value, list):
        raise _invalid()
    return value


def _optional_object(value: object) -> _JSON:
    return {} if value is None else _object(value)


def _data(body: bytes) -> _JSON:
    envelope = _object(json.loads(body))
    errors = envelope.get("errors")
    if errors is not None and _array(errors):
        raise _invalid()
    return _object(envelope.get("data"))


def _string(value: object, *, required: bool = False) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value):
        raise _invalid()
    return value


def _signed_integer(value: object) -> int:
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise _invalid()
    return value


def _paging(value: object) -> tuple[int, int, int]:
    info = _optional_object(value)
    return (
        _signed_integer(info.get("currentPage")) if info.get("currentPage") is not None else 0,
        _signed_integer(info.get("totalPages")) if info.get("totalPages") is not None else 0,
        _signed_integer(info.get("totalCount")) if info.get("totalCount") is not None else 0,
    )


def _text_at_most(value: object, max_bytes: int) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return len(value.encode("utf-8")) <= max_bytes
    except UnicodeEncodeError:
        return False


def _name(value: str) -> bool:
    return _text_at_most(value, 255) and bool(value) and value.strip() == value


def _price(value: str) -> bool:
    return _text_at_most(value, 32) and re.fullmatch(r"[0-9]+(?:\.[0-9]{1,5})?", value) is not None


def _same_price(actual: str, expected: str) -> bool:
    if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]*)?(?:[eE][+-]?[0-9]{1,6})?|[+-]?[0-9]+/[0-9]+", actual):
        return False
    try:
        return Fraction(actual) == Fraction(expected)
    except (ValueError, ZeroDivisionError):
        return False


def _recipients(value: tuple[str, ...]) -> bool:
    return (
        isinstance(value, (list, tuple))
        and 0 < len(value) <= 20
        and all(
            _text_at_most(address, 254) and "@" in address and "\r" not in address and "\n" not in address
            for address in value
        )
    )


def _customer(business_id: str, value: object) -> CustomerProfile:
    node = _object(value)
    _string(node.get("businessId"))
    return CustomerProfile(
        business_id, _string(node.get("id"), required=True), _string(node.get("name"), required=True)
    )


def _product(business_id: str, value: object) -> ProductProfile:
    node = _object(value)
    _string(node.get("businessId"))
    archived = node.get("isArchived")
    if archived is not None and not isinstance(archived, bool):
        raise _invalid()
    return ProductProfile(
        business_id,
        _string(node.get("id"), required=True),
        _string(node.get("name"), required=True),
        _string(node.get("description")),
        _string(node.get("unitPrice"), required=True),
        bool(archived),
    )


def _invoice(business_id: str, value: object) -> InvoiceProfile:
    node = _object(value)
    customer = _object(node.get("customer"))
    return InvoiceProfile(
        business_id,
        _string(node.get("id"), required=True),
        _string(customer.get("id"), required=True),
        _string(node.get("status"), required=True),
        _string(node.get("title")),
        _string(node.get("invoiceNumber")),
    )


def _confirmed(output: _Output, is_match: bool) -> _Output:
    if not is_match:
        raise _invalid()
    return output


def _page(
    build: Callable[..., _Output], parse: Callable[[str, object], _Node], business_id: str, value: object
) -> _Output:
    connection = _object(value)
    nodes = tuple(parse(business_id, _object(edge).get("node")) for edge in _array(connection.get("edges")))
    return build(business_id, nodes, *_paging(connection.get("pageInfo")))


def _list_variables(business_id: str, page: int, page_size: int) -> _JSON | None:
    if not _valid_graphql_id(business_id) or type(page) is not int or not 1 <= page < 1 << 63:
        return None
    if type(page_size) is not int or not 1 <= page_size <= 100:
        return None
    return {"businessId": business_id, "page": page, "pageSize": page_size}


def _get_variables(business_id: str, id_field: str, identifier: str) -> _JSON | None:
    if not _valid_graphql_id(business_id) or not _valid_graphql_id(identifier):
        return None
    return {"businessId": business_id, id_field: identifier}


def _failure(call: Call, kind: FailureKind) -> Failure:
    return Failure(
        kind,
        "wave",
        call.operation.operation_id,
        {
            FailureKind.AUTHENTICATION: "Wave credentials are invalid",
            FailureKind.AVAILABILITY: "Wave is temporarily unavailable",
            FailureKind.LOCAL_DEFECT: "Wave dispatch fence configuration is invalid",
            FailureKind.NOT_FOUND: "Wave did not expose the requested resource",
            FailureKind.PROTOCOL: "Wave returned invalid GraphQL data",
            FailureKind.PROVIDER_REJECTION: "Wave rejected the request",
            FailureKind.RATE_LIMIT: "Wave rate limited the request",
            FailureKind.RESPONSE_TOO_LARGE: "Wave response exceeded the configured limit",
            FailureKind.TRANSPORT: "Wave request could not be confirmed",
            FailureKind.VALIDATION: "Wave input is invalid",
        }[kind],
    )


def _lookup(parse: Callable[[str, object], _Node], business_id: str, identifier: str, value: object) -> _Node:
    output = parse(business_id, value)
    return _confirmed(output, _object(value).get("id") == identifier)


async def _read(
    client: Client,
    call: Call,
    query: str,
    variables: _JSON | None,
    field: str,
    branch: str,
    empty: _Output,
    parse: Callable[[object], _Output],
) -> QueryAttempt[_Output]:
    def terminal(name: str, kind: FailureKind) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(name, empty, Receipt(), _failure(call, kind))

    if variables is None:
        return terminal("defect", FailureKind.VALIDATION)
    result = await client._request(call, query, variables)
    if result.error == "request" or result.status == 408 or result.status >= 500:
        return QueryAttempt.retry(_failure(call, FailureKind.AVAILABILITY), result.retry_after)
    if result.status == 429:
        return QueryAttempt.retry(_failure(call, FailureKind.RATE_LIMIT), result.retry_after)
    if result.error == "interrupted":
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT))
    if result.error == "credential":
        return terminal("defect", FailureKind.AUTHENTICATION)
    if result.status != 200:
        return terminal("providerRejected", FailureKind.PROVIDER_REJECTION)
    if result.error == "too_large":
        return terminal("invalidResponse", FailureKind.RESPONSE_TOO_LARGE)
    try:
        business = _data(result.body).get("business")
        if business is None:
            return terminal("notFound", FailureKind.NOT_FOUND)
        business = _object(business)
        if field == "customers":
            _string(business.get("id"))
        value = business.get(field)
        if value is None and branch == "found":
            return terminal("notFound", FailureKind.NOT_FOUND)
        return QueryAttempt.branch_result(branch, parse(value), Receipt())
    except ValueError:
        return terminal("invalidResponse", FailureKind.PROTOCOL)


def _has_http_refusal(result: _Exchange, *, is_limited: bool) -> bool:
    if result.error or result.status not in _REFUSAL_STATUSES:
        return False
    try:
        envelope = _object(json.loads(result.body))
        if envelope.get("data") is not None or envelope.get("errors") is None:
            return False
        errors = _array(envelope["errors"])
        if is_limited:
            return bool(errors)
        codes = [
            _string(_optional_object(_optional_object(error).get("extensions")).get("code"))
            for error in errors
        ]
        return any(codes)
    except ValueError:
        return False


def _mutation_payload(result: _Exchange, write: _Write) -> tuple[bool, object]:
    payload = _object(_data(result.body).get(write.field))
    succeeded = payload.get("didSucceed")
    input_errors = payload.get("inputErrors")
    codes = (
        []
        if input_errors is None
        else [_string(_optional_object(error).get("code")).strip() for error in _array(input_errors)]
    )
    value = payload.get(write.resource) if write.resource else None
    if not isinstance(succeeded, bool) or (not succeeded and (not any(codes) or value is not None)):
        raise _invalid()
    return succeeded, value


async def _write(
    client: Client,
    call: Call,
    write: _Write,
    values: _JSON | None,
    empty: _Output,
    parse: Callable[[object], _Output],
) -> MutationAttempt[_Output]:
    def terminal(branch: str, kind: FailureKind) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind))

    def retry(kind: FailureKind, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(_failure(call, kind), delay)

    if values is None:
        return terminal("defect", FailureKind.VALIDATION)
    variables = {"input": values}
    fence = None
    prior_sends = 0
    if write.definition is None:
        result = await client._request(call, write.query, variables)
    else:
        try:
            fence = Fence(
                call, write.definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return terminal("defect", FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return retry(FailureKind.AVAILABILITY)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(empty, _failure(call, FailureKind.TRANSPORT), Receipt())
        prior_sends = decision.prior_send_upper_bound

        async def send(_: datetime) -> _Exchange:
            return await client._request(call, write.query, variables)

        try:
            result = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return retry(FailureKind.AVAILABILITY)

    try:
        if result.error == "credential":
            if fence is None:
                return terminal("defect", FailureKind.AUTHENTICATION)
            if prior_sends == 0:
                await fence.record_not_sent()
            return retry(FailureKind.AUTHENTICATION)
        if result.status == 429 or (fence is not None and result.status == 503):
            if fence is not None:
                await fence.record_can_resend()
            return retry(FailureKind.RATE_LIMIT, result.retry_after)
        if result.status in (0, 408) or result.status >= 500 or (fence is not None and result.error):
            return retry(FailureKind.AVAILABILITY)
        if result.status != 200:
            if prior_sends or not _has_http_refusal(result, is_limited=fence is not None):
                return retry(FailureKind.AVAILABILITY)
        else:
            if result.error == "interrupted":
                return retry(FailureKind.TRANSPORT)
            if result.error == "too_large":
                return retry(FailureKind.RESPONSE_TOO_LARGE)
            try:
                succeeded, value = _mutation_payload(result, write)
                if succeeded:
                    return MutationAttempt.branch_result(write.branch, parse(value), Receipt())
            except ValueError:
                return retry(FailureKind.PROTOCOL)
            if prior_sends:
                return retry(FailureKind.AVAILABILITY)
        if fence is not None:
            await fence.record_can_resend()
        return terminal("providerRejected", FailureKind.PROVIDER_REJECTION)
    except (CheckpointError, DispatchNotAllowedError):
        return retry(FailureKind.AVAILABILITY)
