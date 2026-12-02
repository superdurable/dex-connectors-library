# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Signed topic, publishing, and subscription operations."""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Generic, TypeVar
from urllib.parse import urlsplit
from xml.etree import ElementTree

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

from ._generated import definitions as contracts
from ._generated.models import (
    CreateTopicInput,
    ListSubscriptionsByTopicInput,
    ListSubscriptionsInput,
    PublishedMessage,
    PublishMessageInput,
    SetSubscriptionAttributeInput,
    SetTopicAttributeInput,
    SubscribeEndpointInput,
    SubscriptionARNInput,
    SubscriptionAttributes,
    SubscriptionIdentity,
    SubscriptionPage,
    SubscriptionSummary,
    TopicARNInput,
    TopicAttributes,
    TopicIdentity,
)

if TYPE_CHECKING:
    from .client import Client, _Exchange

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_TOPIC_RESOURCE = r"arn:aws(?:-us-gov|-cn)?:sns:[a-z0-9-]+:[0-9]{12}:[A-Za-z0-9_-]{1,256}(?:\.fifo)?"
_TOPIC = re.compile(_TOPIC_RESOURCE)
_SUBSCRIPTION = re.compile(_TOPIC_RESOURCE + r":[A-Za-z0-9-]+")
_ENDPOINT_ARN = re.compile(r"arn:aws(?:-us-gov|-cn)?:(sqs|lambda):[a-z0-9-]+:[0-9]{12}:[A-Za-z0-9_./:-]+")
_TOKEN = re.compile(r"[A-Za-z0-9+/=._-]{0,4096}")
_NAMESPACES = ("https://sns.amazonaws.com/doc/2010-03-31/", "http://sns.amazonaws.com/doc/2010-03-31/")
_REFUSALS = {400, 401, 403, 404, 411, 413, 414, 415, 422}


class _Operation(Generic[_Input, _Output]):
    def __init__(self, client: Client) -> None:
        self.client = client


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _Input) -> IdempotencyKey:
        """Identify repeated attempts of the same Dex Step execution."""
        return IdempotencyKey(call_id)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated query contract."""
        return self.contract


class CreateTopicOperation(_Mutation[CreateTopicInput, TopicIdentity]):
    """Create a standard SNS topic or return the topic with the same name."""

    contract = contracts.CREATE_TOPIC_DEFINITION

    async def invoke(self, call: Call, input: CreateTopicInput) -> MutationAttempt[TopicIdentity]:
        """Return the created or existing ARN."""
        empty = TopicIdentity()
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", input.name):
            return _mutation_defect(call, empty, "SNS topic name is invalid")

        def parse(root: ElementTree.Element) -> TopicIdentity:
            arn = _text(_child(root, "CreateTopicResult"), "TopicArn")
            if not _TOPIC.fullmatch(arn):
                raise ValueError("SNS create-topic response was invalid")
            return TopicIdentity(arn)

        return await _safe_write(
            self.client, call, "CreateTopic", {"Name": input.name}, "created", empty, parse
        )


class DeleteTopicOperation(_Mutation[TopicARNInput, TopicIdentity]):
    """Delete a topic and its subscriptions by ARN."""

    contract = contracts.DELETE_TOPIC_DEFINITION

    async def invoke(self, call: Call, input: TopicARNInput) -> MutationAttempt[TopicIdentity]:
        """Treat an already deleted topic as success."""
        empty = TopicIdentity()
        if not _TOPIC.fullmatch(input.topic_arn):
            return _mutation_defect(call, empty, "SNS topic ARN is invalid")
        value = TopicIdentity(input.topic_arn)
        return await _safe_write(
            self.client,
            call,
            "DeleteTopic",
            {"TopicArn": input.topic_arn},
            "deleted",
            empty,
            lambda _: value,
            value,
        )


class SetTopicAttributeOperation(_Mutation[SetTopicAttributeInput, TopicIdentity]):
    """Replace a supported SNS topic attribute."""

    contract = contracts.SET_TOPIC_ATTRIBUTE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: SetTopicAttributeInput,
    ) -> MutationAttempt[TopicIdentity]:
        """Return the ARN after an absolute replacement."""
        empty = TopicIdentity()
        name, value = input.attribute_name, input.attribute_value
        if (
            not _TOPIC.fullmatch(input.topic_arn)
            or not 0 < _byte_size(value) <= 1024
            or _has_newline(value)
            or name not in {"DisplayName", "TracingConfig", "MaximumMessageSize"}
        ):
            return _mutation_defect(call, empty, "SNS topic attribute input is invalid")
        if name == "TracingConfig" and value not in {"Active", "PassThrough"}:
            return _mutation_defect(call, empty, "SNS tracing configuration is invalid")
        if name == "MaximumMessageSize" and (
            not re.fullmatch(r"[+-]?[0-9]+", value) or not 1024 <= int(value) <= 1048576
        ):
            return _mutation_defect(call, empty, "SNS maximum message size is invalid")
        parameters = {"TopicArn": input.topic_arn, "AttributeName": name, "AttributeValue": value}
        return await _safe_write(
            self.client,
            call,
            "SetTopicAttributes",
            parameters,
            "updated",
            empty,
            lambda _: TopicIdentity(input.topic_arn),
        )


class GetTopicAttributesOperation(_Query[TopicARNInput, TopicAttributes]):
    """Read non-secret attributes for one SNS topic."""

    contract = contracts.GET_TOPIC_ATTRIBUTES_DEFINITION

    async def invoke(self, call: Call, input: TopicARNInput) -> QueryAttempt[TopicAttributes]:
        """Return attributes or select missing if the topic has been deleted."""
        empty = TopicAttributes(attributes={})
        if not _TOPIC.fullmatch(input.topic_arn):
            return _query_defect(call, empty, "SNS topic ARN is invalid")
        return await _read(
            self.client,
            call,
            "GetTopicAttributes",
            {"TopicArn": input.topic_arn},
            "found",
            empty,
            lambda root: TopicAttributes(input.topic_arn, _attributes(root, "topic", 128)),
            missing=True,
        )


class ListSubscriptionsByTopicOperation(_Query[ListSubscriptionsByTopicInput, SubscriptionPage]):
    """List one bounded page of subscriptions for a topic."""

    contract = contracts.LIST_SUBSCRIPTIONS_BY_TOPIC_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: ListSubscriptionsByTopicInput,
    ) -> QueryAttempt[SubscriptionPage]:
        """Return the current page and its continuation token."""
        empty = SubscriptionPage()
        if not _TOPIC.fullmatch(input.topic_arn) or not _TOKEN.fullmatch(input.next_token):
            return _query_defect(call, empty, "SNS topic ARN or page token is invalid")
        parameters = {"TopicArn": input.topic_arn}
        if input.next_token:
            parameters["NextToken"] = input.next_token
        return await _read(self.client, call, "ListSubscriptionsByTopic", parameters, "page", empty, _page)


class ListSubscriptionsOperation(_Query[ListSubscriptionsInput, SubscriptionPage]):
    """List one bounded page of account subscriptions."""

    contract = contracts.LIST_SUBSCRIPTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscriptionsInput) -> QueryAttempt[SubscriptionPage]:
        """Return the current page and its continuation token."""
        empty = SubscriptionPage()
        if not _TOKEN.fullmatch(input.next_token):
            return _query_defect(call, empty, "SNS page token is invalid")
        parameters = {"NextToken": input.next_token} if input.next_token else {}
        return await _read(self.client, call, "ListSubscriptions", parameters, "page", empty, _page)


class GetSubscriptionAttributesOperation(_Query[SubscriptionARNInput, SubscriptionAttributes]):
    """Read non-secret SNS subscription attributes."""

    contract = contracts.GET_SUBSCRIPTION_ATTRIBUTES_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: SubscriptionARNInput,
    ) -> QueryAttempt[SubscriptionAttributes]:
        """Return attributes or select missing if the subscription has been deleted."""
        empty = SubscriptionAttributes(attributes={})
        if not _SUBSCRIPTION.fullmatch(input.subscription_arn):
            return _query_defect(call, empty, "SNS subscription ARN is invalid")
        return await _read(
            self.client,
            call,
            "GetSubscriptionAttributes",
            {"SubscriptionArn": input.subscription_arn},
            "found",
            empty,
            lambda root: SubscriptionAttributes(
                input.subscription_arn, _attributes(root, "subscription", 64)
            ),
            missing=True,
        )


class SetSubscriptionAttributeOperation(_Mutation[SetSubscriptionAttributeInput, SubscriptionIdentity]):
    """Replace one supported subscription delivery or filter setting."""

    contract = contracts.SET_SUBSCRIPTION_ATTRIBUTE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: SetSubscriptionAttributeInput,
    ) -> MutationAttempt[SubscriptionIdentity]:
        """Return the subscription ARN after replacing the attribute."""
        empty = SubscriptionIdentity()
        name, value = input.attribute_name, input.attribute_value
        if (
            not _SUBSCRIPTION.fullmatch(input.subscription_arn)
            or not 0 < _byte_size(value) <= (1 << 20)
            or name not in {"RawMessageDelivery", "FilterPolicy", "FilterPolicyScope"}
        ):
            return _mutation_defect(call, empty, "SNS subscription ARN, attribute, or value is invalid")
        if name == "RawMessageDelivery" and value not in {"true", "false"}:
            return _mutation_defect(call, empty, "SNS raw delivery must be true or false")
        if name == "FilterPolicyScope" and value not in {"MessageAttributes", "MessageBody"}:
            return _mutation_defect(call, empty, "SNS filter scope is invalid")
        parameters = {
            "SubscriptionArn": input.subscription_arn,
            "AttributeName": name,
            "AttributeValue": value,
        }
        return await _safe_write(
            self.client,
            call,
            "SetSubscriptionAttributes",
            parameters,
            "updated",
            empty,
            lambda _: SubscriptionIdentity(input.subscription_arn),
        )


class UnsubscribeEndpointOperation(_Mutation[SubscriptionARNInput, SubscriptionIdentity]):
    """Remove an SNS subscription."""

    contract = contracts.UNSUBSCRIBE_ENDPOINT_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: SubscriptionARNInput,
    ) -> MutationAttempt[SubscriptionIdentity]:
        """Treat an already deleted subscription as success."""
        empty = SubscriptionIdentity()
        if not _SUBSCRIPTION.fullmatch(input.subscription_arn):
            return _mutation_defect(call, empty, "SNS subscription ARN is invalid")
        value = SubscriptionIdentity(input.subscription_arn)
        return await _safe_write(
            self.client,
            call,
            "Unsubscribe",
            {"SubscriptionArn": input.subscription_arn},
            "unsubscribed",
            empty,
            lambda _: value,
            value,
        )


class PublishMessageOperation(_Mutation[PublishMessageInput, PublishedMessage]):
    """Publish using a bounded dispatch fence. Unknown attempts can duplicate delivery."""

    contract = contracts.PUBLISH_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: PublishMessageInput) -> MutationAttempt[PublishedMessage]:
        """Send one message and return its provider ID when acknowledged."""
        empty = PublishedMessage()
        if (
            not _TOPIC.fullmatch(input.topic_arn)
            or not 0 < _byte_size(input.message) <= 256 * 1024
            or _byte_size(input.subject) < 0
            or len(input.subject) > 100
        ):
            return _mutation_defect(call, empty, "SNS topic, message, or subject is invalid")
        parameters = {"TopicArn": input.topic_arn, "Message": input.message}
        if input.subject:
            parameters["Subject"] = input.subject

        def parse(root: ElementTree.Element) -> PublishedMessage:
            message_id = _text(_child(root, "PublishResult"), "MessageId")
            if not 0 < _byte_size(message_id) <= 512:
                raise ValueError("SNS publish response has no usable message ID")
            return PublishedMessage(message_id)

        return await _limited_write(
            self.client, call, self.contract, "Publish", parameters, "published", empty, parse
        )


class SubscribeEndpointOperation(_Mutation[SubscribeEndpointInput, SubscriptionIdentity]):
    """Subscribe an HTTPS, email, SQS, or Lambda endpoint with bounded dispatch."""

    contract = contracts.SUBSCRIBE_ENDPOINT_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: SubscribeEndpointInput,
    ) -> MutationAttempt[SubscriptionIdentity]:
        """Return the ARN acknowledged by SNS or surface an uncertain result at the send cap."""
        empty = SubscriptionIdentity()
        if not _TOPIC.fullmatch(input.topic_arn) or not _valid_endpoint(input.protocol, input.endpoint):
            return _mutation_defect(call, empty, "SNS topic, protocol, or endpoint is invalid")
        parameters = {
            "TopicArn": input.topic_arn,
            "Protocol": input.protocol,
            "Endpoint": input.endpoint,
            "ReturnSubscriptionArn": "true",
        }

        def parse(root: ElementTree.Element) -> SubscriptionIdentity:
            arn = _text(_child(root, "SubscribeResult"), "SubscriptionArn")
            if not _SUBSCRIPTION.fullmatch(arn):
                raise ValueError("SNS subscription response has no usable ARN")
            return SubscriptionIdentity(arn, input.topic_arn, input.protocol, input.endpoint)

        return await _limited_write(
            self.client, call, self.contract, "Subscribe", parameters, "subscribed", empty, parse
        )


async def _read(
    client: Client,
    call: Call,
    action: str,
    parameters: dict[str, str],
    branch: str,
    empty: _Output,
    parse: Callable[[ElementTree.Element], _Output],
    *,
    missing: bool = False,
) -> QueryAttempt[_Output]:
    response = await client._request(call, action, parameters)
    if response.error == "credential":
        return QueryAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            _failure(call, FailureKind.AUTHENTICATION, "SNS credentials are unavailable"),
        )
    if response.error == "request":
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT, "SNS subscription request failed"))
    if response.status in (429, 408) or response.status >= 500:
        return QueryAttempt.retry(
            _failure(
                call,
                _retry_kind(response.status, timeout_is_availability=True),
                "SNS subscription request is temporarily unavailable",
            ),
            response.retry_after,
        )
    if missing and response.status == 404:
        return QueryAttempt.branch_result("missing", empty, Receipt())
    if response.status != 200:
        return QueryAttempt.branch_result(
            "providerRejected",
            empty,
            Receipt(),
            _failure(call, FailureKind.PROVIDER_REJECTION, "SNS rejected subscription request"),
        )
    if response.error == "too_large":
        return QueryAttempt.branch_result(
            "invalidResponse",
            empty,
            Receipt(),
            _failure(call, FailureKind.RESPONSE_TOO_LARGE, "SNS subscription response was too large"),
        )
    if response.error:
        return QueryAttempt.retry(
            _failure(call, FailureKind.TRANSPORT, "SNS subscription response was interrupted")
        )
    try:
        return QueryAttempt.branch_result(branch, parse(_document(response.body, action)), Receipt())
    except ValueError as error:
        return QueryAttempt.branch_result(
            "invalidResponse",
            empty,
            Receipt(),
            _failure(call, FailureKind.PROTOCOL, str(error)),
        )


async def _safe_write(
    client: Client,
    call: Call,
    action: str,
    parameters: dict[str, str],
    branch: str,
    empty: _Output,
    parse: Callable[[ElementTree.Element], _Output],
    already_missing: _Output | None = None,
) -> MutationAttempt[_Output]:
    response = await client._request(call, action, parameters)
    attempt = call.context.attempt if call.context is not None else 1
    is_topic = action.endswith(("Topic", "TopicAttributes"))
    noun = "topic" if is_topic else "subscription"
    if response.error == "credential":
        if is_topic and attempt > 1:
            return MutationAttempt.retry(
                _failure(
                    call,
                    FailureKind.AUTHENTICATION,
                    "SNS credentials became unavailable after an earlier send",
                )
            )
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            _failure(
                call,
                FailureKind.AUTHENTICATION,
                "SNS credentials are unavailable or invalid"
                if is_topic
                else "SNS credentials are unavailable",
            ),
        )
    if response.status == 404 and not response.error and already_missing is not None:
        return MutationAttempt.branch_result(branch, already_missing, _receipt(call, already_missing))
    if response.status in (408, 429) or response.status >= 500 or response.error:
        return MutationAttempt.retry(
            _failure(call, _retry_kind(response.status), f"SNS {noun} request should be retried"),
            response.retry_after,
        )
    if response.status != 200:
        if attempt == 1 and _definite_refusal(response):
            return _rejected(call, empty, f"SNS rejected the {noun} request")
        return MutationAttempt.retry(
            _failure(call, FailureKind.TRANSPORT, f"SNS {noun} write outcome is unknown")
        )
    try:
        value = parse(_document(response.body, action))
        return MutationAttempt.branch_result(branch, value, _receipt(call, value))
    except ValueError:
        return MutationAttempt.retry(
            _failure(call, FailureKind.PROTOCOL, f"SNS {noun} write response was invalid")
        )


async def _limited_write(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    action: str,
    parameters: dict[str, str],
    branch: str,
    empty: _Output,
    parse: Callable[[ElementTree.Element], _Output],
) -> MutationAttempt[_Output]:
    noun = "publish" if action == "Publish" else "subscription"

    def retry_checkpoint(message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(_failure(call, FailureKind.AVAILABILITY, message))

    def unknown(kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        failure = _failure(call, kind, message)
        if decision.prior_send_upper_bound + 1 >= call.max_sends:
            return MutationAttempt.uncertain(empty, failure, Receipt())
        return MutationAttempt.retry(failure)

    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            _failure(call, FailureKind.LOCAL_DEFECT, f"SNS {noun} fence could not be initialized"),
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return retry_checkpoint(f"SNS {noun} checkpoint is unavailable")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            empty,
            _failure(call, FailureKind.TRANSPORT, f"SNS {noun} outcome could not be confirmed"),
            Receipt(),
        )
    credentials = await client._resolve_credentials(call)
    if credentials is None:
        try:
            await fence.record_not_sent()
        except DispatchNotAllowedError:
            pass  # The fence no longer permits changing this attempt's checkpoint.
        except CheckpointError:
            return retry_checkpoint("SNS unsent checkpoint could not be recorded")
        if decision.prior_send_upper_bound:
            return MutationAttempt.retry(
                _failure(
                    call,
                    FailureKind.AUTHENTICATION,
                    "SNS credentials are unavailable after an earlier send",
                )
            )
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            _failure(call, FailureKind.AUTHENTICATION, "SNS credentials are unavailable"),
        )

    async def dispatch(_: datetime) -> _Exchange:
        return await client._request(call, action, parameters, credentials=credentials)

    try:
        response = await fence.dispatch(dispatch)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return retry_checkpoint(f"SNS {noun} dispatch checkpoint is unavailable")
    except TimeoutError:
        return unknown(FailureKind.TRANSPORT, f"SNS {noun} outcome is unknown")
    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return retry_checkpoint("SNS resend checkpoint could not be recorded")
        return MutationAttempt.retry(
            _failure(call, _retry_kind(response.status), f"SNS asked the connector to retry {noun}"),
            response.retry_after,
        )
    if action == "Subscribe" and response.error == "credential":
        return unknown(FailureKind.PROTOCOL, "SNS subscription response repeated a credential")
    if response.error or response.status == 408 or response.status >= 500:
        return unknown(FailureKind.TRANSPORT, f"SNS {noun} outcome is unknown")
    if response.status != 200:
        if not decision.prior_send_upper_bound and _definite_refusal(response):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return retry_checkpoint("SNS refusal checkpoint is unavailable")
            return _rejected(
                call,
                empty,
                "SNS rejected the message" if action == "Publish" else "SNS rejected the subscription",
            )
        return unknown(FailureKind.TRANSPORT, f"SNS {noun} response is inconclusive")
    try:
        value = parse(_document(response.body, action))
        return MutationAttempt.branch_result(branch, value, _receipt(call, value))
    except ValueError:
        return unknown(FailureKind.PROTOCOL, f"SNS {noun} response has no usable identifier")


def _document(body: bytes, action: str) -> ElementTree.Element:
    try:
        root = ElementTree.fromstring(body)
    except ElementTree.ParseError as error:
        raise ValueError("SNS returned invalid XML") from error
    if root.tag not in {f"{{{namespace}}}{action}Response" for namespace in _NAMESPACES}:
        raise ValueError("SNS returned invalid XML")
    return root


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _children(root: ElementTree.Element | None, name: str) -> list[ElementTree.Element]:
    return [child for child in root if _local(child.tag) == name] if root is not None else []


def _child(root: ElementTree.Element | None, name: str) -> ElementTree.Element | None:
    return next(iter(_children(root, name)), None)


def _text(root: ElementTree.Element | None, name: str) -> str:
    child = _child(root, name)
    return child.text or "" if child is not None else ""


def _attributes(root: ElementTree.Element, resource: str, limit: int) -> dict[str, str]:
    action = _local(root.tag).removesuffix("Response")
    result = _child(root, action + "Result")
    entries = _children(_child(result, "Attributes"), "entry")
    if result is None or len(entries) > limit:
        raise ValueError(f"SNS returned invalid {resource} attribute XML")
    attributes = {}
    for entry in entries:
        key, value = _text(entry, "key"), _text(entry, "value")
        if not 0 < _byte_size(key) <= 128 or _byte_size(value) > (1 << 20) or _has_newline(key):
            raise ValueError(f"SNS returned invalid {resource} attributes")
        attributes[key] = value
    return attributes


def _page(root: ElementTree.Element) -> SubscriptionPage:
    result = _child(root, _local(root.tag).removesuffix("Response") + "Result")
    next_token = _text(result, "NextToken")
    members = _children(_child(result, "Subscriptions"), "member")
    if len(members) > 100 or not _TOKEN.fullmatch(next_token):
        raise ValueError("SNS returned invalid subscription page")
    subscriptions = []
    for member in members:
        arn, topic, protocol, endpoint, owner = (
            _text(member, name) for name in ("SubscriptionArn", "TopicArn", "Protocol", "Endpoint", "Owner")
        )
        if (
            (arn != "PendingConfirmation" and not _SUBSCRIPTION.fullmatch(arn))
            or not _TOPIC.fullmatch(topic)
            or not protocol
            or not endpoint
            or _byte_size(owner) != 12
        ):
            raise ValueError("SNS returned invalid subscription metadata")
        subscriptions.append(SubscriptionSummary(arn, topic, protocol, endpoint, owner))
    return SubscriptionPage(tuple(subscriptions), next_token)


def _valid_endpoint(protocol: str, endpoint: str) -> bool:
    if not 0 < _byte_size(endpoint) <= 2048 or _has_newline(endpoint):
        return False
    if protocol == "https":
        try:
            parsed = urlsplit(endpoint)
            return (
                parsed.scheme == "https"
                and bool(parsed.netloc)
                and parsed.username is None
                and not (parsed.query or parsed.fragment or re.search(r"[\x00-\x20]", parsed.netloc))
                and endpoint.startswith("https:")
            )
        except ValueError:
            return False
    if protocol == "email":
        return re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", endpoint, re.ASCII) is not None
    match = _ENDPOINT_ARN.fullmatch(endpoint)
    return match is not None and match[1] == protocol


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSALS:
        return False
    try:
        root = ElementTree.fromstring(response.body)
    except ElementTree.ParseError:
        return False
    return _local(root.tag) == "ErrorResponse" and bool(_text(_child(root, "Error"), "Code"))


def _byte_size(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return -1


def _has_newline(value: str) -> bool:
    return "\r" in value or "\n" in value


def _retry_kind(status: int, *, timeout_is_availability: bool = False) -> FailureKind:
    if status == 429:
        return FailureKind.RATE_LIMIT
    if status >= 500 or (status == 408 and timeout_is_availability):
        return FailureKind.AVAILABILITY
    return FailureKind.TRANSPORT


def _failure(call: Call, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-sns", call.operation.operation_id, message)


def _receipt(call: Call, value: object) -> Receipt:
    if isinstance(value, (TopicIdentity, SubscriptionIdentity, PublishedMessage)):
        identifier = (
            value.topic_arn
            if isinstance(value, TopicIdentity)
            else value.subscription_arn
            if isinstance(value, SubscriptionIdentity)
            else value.message_id
        )
        return Receipt(
            call_id=call.id,
            idempotency_key=call.idempotency_key,
            provider="amazon-sns",
            provider_object_id=identifier,
        )
    raise TypeError("SNS writes require a provider identity")


def _query_defect(call: Call, empty: _Output, message: str) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(
        "defect", empty, Receipt(), _failure(call, FailureKind.VALIDATION, message)
    )


def _mutation_defect(call: Call, empty: _Output, message: str) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(
        "defect", empty, Receipt(), _failure(call, FailureKind.VALIDATION, message)
    )


def _rejected(call: Call, empty: _Output, message: str) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(
        "providerRejected",
        empty,
        Receipt(),
        _failure(call, FailureKind.PROVIDER_REJECTION, message),
    )
