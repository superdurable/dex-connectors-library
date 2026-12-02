# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Braintree GraphQL node and paginated search queries."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any, ClassVar, Generic, TypeVar

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from . import models
from ._generated import definitions
from .client import (
    Client,
    _GraphQLNotFound,
    _GraphQLRejection,
    _GraphQLRetry,
    _raise_graphql_errors,
    _valid_graphql_id,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_DISPUTE_STATUSES = frozenset(
    ("ACCEPTED", "AUTO_ACCEPTED", "DISPUTED", "EXPIRED", "LOST", "OPEN", "UNDER_REVIEW", "WON")
)


class _GraphQLQuery(Generic[_Input, _Output]):
    _definition: ClassVar[QueryDefinition]
    _query: ClassVar[str]
    _empty: Callable[[], _Output]
    _success: ClassVar[str] = "found"
    _invalid_input: ClassVar[str]

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated query contract."""
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Validate input, execute once, and classify the provider response."""
        variables = self._variables(input)
        if variables is None:
            return self._branch("defect", FailureKind.VALIDATION, self._invalid_input)
        response = await self._client._graphql(call, self._query, variables)
        if response.error == "credential":
            return self._branch("defect", FailureKind.AUTHENTICATION, "Braintree credentials are unavailable")
        if response.error == "request" or (response.error == "interrupted" and self._success == "searched"):
            return self._retry(FailureKind.TRANSPORT, "Braintree request failed")
        if response.status == 429:
            return self._retry(
                FailureKind.RATE_LIMIT, "Braintree rate limited the request", response.retry_after
            )
        if response.status == 408 or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Braintree is temporarily unavailable", response.retry_after
            )
        if response.status != 200:
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Braintree rejected HTTP {response.status}",
            )
        if response.error == "too_large":
            return self._branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Braintree response exceeded the configured limit",
            )
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Braintree response was interrupted")
        try:
            document = _object(json.loads(response.body))
            data = document.get("data")
            if data is not None:
                _object(data)
            errors = _array_or_empty(document.get("errors"))
            if errors:
                _raise_graphql_errors(errors)
            result = self._decode(_object(data), variables)
        except _GraphQLNotFound:
            return self._branch("notFound", FailureKind.NOT_FOUND, "Braintree did not expose the resource")
        except _GraphQLRejection:
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Braintree rejected the GraphQL query"
            )
        except _GraphQLRetry as retry:
            return self._retry(retry.kind, retry.message, response.retry_after)
        except (ValueError, TypeError, RecursionError):
            return self._branch(
                "invalidResponse", FailureKind.PROTOCOL, "Braintree returned invalid GraphQL JSON"
            )
        return QueryAttempt.branch_result(self._success, result, Receipt())

    def _variables(self, input: _Input) -> dict[str, Any] | None:
        raise NotImplementedError

    def _decode(self, data: dict[str, Any], variables: dict[str, Any]) -> _Output:
        raise NotImplementedError

    def _branch(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "braintree", self._definition.operation.operation_id, message)


class _NodeQuery(_GraphQLQuery[_Input, _Output]):
    _typename: ClassVar[str]

    def _id(self, input: _Input) -> str:
        raise NotImplementedError

    def _variables(self, input: _Input) -> dict[str, Any] | None:
        identity = self._id(input)
        return {"id": identity} if _valid_graphql_id(identity) else None

    def _decode(self, data: dict[str, Any], variables: dict[str, Any]) -> _Output:
        if "node" in data and data["node"] is None:
            raise _GraphQLNotFound()
        node = _object(data.get("node"))
        typename = _string(node, "__typename")
        identity = _string(node, "id")
        if not typename:
            raise ValueError("missing node type")
        if typename != self._typename:
            raise _GraphQLNotFound()
        if identity != variables["id"]:
            raise ValueError("wrong node identity")
        return self._profile(node)

    def _profile(self, node: dict[str, Any]) -> _Output:
        raise NotImplementedError


class GetDisputeOperation(_NodeQuery[models.GetDisputeInput, models.DisputeProfile]):
    """Read one dispute and its evidence metadata."""

    _definition = definitions.GET_DISPUTE_DEFINITION
    _query = (
        "query GetDispute($id: ID!) { node(id: $id) { __typename ... on Dispute { id status replyByDate "
        "evidence { id category ... on DisputeTextEvidence { content } } } } }"
    )
    _empty = models.DisputeProfile
    _typename = "Dispute"
    _invalid_input = "disputeId is invalid"

    def _id(self, input: models.GetDisputeInput) -> str:
        return input.dispute_id

    def _profile(self, node: dict[str, Any]) -> models.DisputeProfile:
        return _dispute(node)


class GetCustomerOperation(_NodeQuery[models.GetCustomerInput, models.CustomerProfile]):
    """Read one customer's contact identity."""

    _definition = definitions.GET_CUSTOMER_DEFINITION
    _query = (
        "query GetCustomer($id: ID!) { node(id: $id) { __typename ... on Customer "
        "{ id firstName lastName email } } }"
    )
    _empty = models.CustomerProfile
    _typename = "Customer"
    _invalid_input = "customerId is invalid"

    def _id(self, input: models.GetCustomerInput) -> str:
        return input.customer_id

    def _profile(self, node: dict[str, Any]) -> models.CustomerProfile:
        return models.CustomerProfile(
            _string(node, "id"),
            _string(node, "firstName"),
            _string(node, "lastName"),
            _string(node, "email"),
        )


class GetPaymentMethodOperation(_NodeQuery[models.GetPaymentMethodInput, models.PaymentMethodProfile]):
    """Read one payment method's ID and usage."""

    _definition = definitions.GET_PAYMENT_METHOD_DEFINITION
    _query = (
        "query GetPaymentMethod($id: ID!) { node(id: $id) { __typename ... on PaymentMethod { id usage } } }"
    )
    _empty = models.PaymentMethodProfile
    _typename = "PaymentMethod"
    _invalid_input = "paymentMethodId is invalid"

    def _id(self, input: models.GetPaymentMethodInput) -> str:
        return input.payment_method_id

    def _profile(self, node: dict[str, Any]) -> models.PaymentMethodProfile:
        return models.PaymentMethodProfile(_string(node, "id"), _string(node, "usage"))


class GetRefundOperation(_NodeQuery[models.GetRefundInput, models.RefundProfile]):
    """Read one refund's ID and provider status."""

    _definition = definitions.GET_REFUND_DEFINITION
    _query = "query GetRefund($id: ID!) { node(id: $id) { __typename ... on Refund { id status } } }"
    _empty = models.RefundProfile
    _typename = "Refund"
    _invalid_input = "refundId is invalid"

    def _id(self, input: models.GetRefundInput) -> str:
        return input.refund_id

    def _profile(self, node: dict[str, Any]) -> models.RefundProfile:
        return models.RefundProfile(_string(node, "id"), _string(node, "status"))


class SearchDisputesOperation(_GraphQLQuery[models.SearchDisputesInput, models.DisputesPage]):
    """Search disputes by exact GraphQL ID or status."""

    _definition = definitions.SEARCH_DISPUTES_DEFINITION
    _query = (
        "query SearchDisputes($input: DisputeSearchInput!, $first: Int!, $after: String) "
        "{ disputes(input: $input, first: $first, after: $after) "
        "{ edges { node { id status replyByDate } } pageInfo { hasNextPage endCursor } } }"
    )
    _empty = models.DisputesPage
    _success = "searched"
    _invalid_input = "dispute search input is invalid"

    def _variables(self, input: models.SearchDisputesInput) -> dict[str, Any] | None:
        if (
            (not input.dispute_id and not input.status)
            or (input.dispute_id and not _valid_graphql_id(input.dispute_id))
            or (input.status and input.status not in _DISPUTE_STATUSES)
        ):
            return None
        return _search_variables({"id": input.dispute_id, "status": input.status}, input.first, input.after)

    def _decode(self, data: dict[str, Any], variables: dict[str, Any]) -> models.DisputesPage:
        entries, has_next, cursor = _search_page(data, "disputes")
        disputes = tuple(_dispute(entry) for entry in entries)
        if any(
            not _valid_graphql_id(entry.id) or entry.status not in _DISPUTE_STATUSES for entry in disputes
        ):
            raise ValueError("invalid dispute search result")
        return models.DisputesPage(disputes, has_next, cursor)


class SearchTransactionsOperation(_GraphQLQuery[models.SearchTransactionsInput, models.TransactionsPage]):
    """Search transactions by exact transaction ID or order ID."""

    _definition = definitions.SEARCH_TRANSACTIONS_DEFINITION
    _query = (
        "query SearchTransactions($input: TransactionSearchInput!, $first: Int!, $after: String) "
        "{ transactions(input: $input, first: $first, after: $after) "
        "{ edges { node { id status } } pageInfo { hasNextPage endCursor } } }"
    )
    _empty = models.TransactionsPage
    _success = "searched"
    _invalid_input = "transaction search input is invalid"

    def _variables(self, input: models.SearchTransactionsInput) -> dict[str, Any] | None:
        if (
            (not input.transaction_id and not input.order_id)
            or (input.transaction_id and not _valid_graphql_id(input.transaction_id))
            or not _valid_order_id(input.order_id)
        ):
            return None
        return _search_variables(
            {"id": input.transaction_id, "orderId": input.order_id}, input.first, input.after
        )

    def _decode(self, data: dict[str, Any], variables: dict[str, Any]) -> models.TransactionsPage:
        entries, has_next, cursor = _search_page(data, "transactions")
        transactions = tuple(
            models.TransactionProfile(_string(entry, "id"), _string(entry, "status")) for entry in entries
        )
        if any(not _valid_graphql_id(entry.id) or not entry.status for entry in transactions):
            raise ValueError("invalid transaction search result")
        return models.TransactionsPage(transactions, has_next, cursor)


def _search_variables(filters: dict[str, str], first: int, after: str) -> dict[str, Any] | None:
    if type(first) is not int or not 0 <= first <= 100 or not _valid_byte_length(after, 500):
        return None
    variables: dict[str, Any] = {
        "input": {key: {"is": value} for key, value in filters.items() if value},
        "first": first or 50,
    }
    if after:
        variables["after"] = after
    return variables


def _search_page(data: dict[str, Any], key: str) -> tuple[list[dict[str, Any]], bool, str]:
    collection = _object(data.get(key))
    page_info = _object(collection.get("pageInfo"))
    has_next = page_info.get("hasNextPage")
    if has_next is None:
        has_next = False
    if type(has_next) is not bool:
        raise ValueError("invalid pagination flag")
    cursor = _string(page_info, "endCursor")
    if has_next and not cursor:
        raise ValueError("missing pagination cursor")
    return (
        [_object(_object(edge).get("node")) for edge in _array_or_empty(collection.get("edges"))],
        has_next,
        cursor,
    )


def _dispute(node: dict[str, Any]) -> models.DisputeProfile:
    evidence = []
    for value in _array_or_empty(node.get("evidence")):
        item = {} if value is None else _object(value)
        evidence.append(
            models.DisputeEvidenceProfile(
                _string(item, "id"), _string(item, "category"), _string(item, "content")
            )
        )
    return models.DisputeProfile(
        _string(node, "id"), _string(node, "status"), _string(node, "replyByDate"), tuple(evidence)
    )


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected a GraphQL object")
    return value


def _string(value: dict[str, Any], field: str) -> str:
    text = value.get(field)
    if text is None:
        return ""
    if not isinstance(text, str):
        raise ValueError("expected a GraphQL string")
    return text


def _array_or_empty(value: Any) -> list[Any]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError("expected a GraphQL list")
    return value


def _valid_order_id(value: str) -> bool:
    return (
        _valid_byte_length(value, 255) and value == value.strip() and "\r" not in value and "\n" not in value
    )


def _valid_byte_length(value: str, maximum: int) -> bool:
    try:
        return len(value.encode()) <= maximum
    except (AttributeError, UnicodeEncodeError):
        return False
