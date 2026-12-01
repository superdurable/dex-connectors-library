# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Google Contacts provider decisions matching Go conformance recordings."""

from __future__ import annotations

import json
import re
from datetime import timedelta
from typing import Any, TypeVar
from urllib.parse import urlencode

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
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    Contact,
    ContactRevision,
    ContactsPage,
    CreateContactInput,
    DeleteContactInput,
    DeletedContact,
    GetContactInput,
    ListContactsInput,
    UpdateContactInput,
)

Output = TypeVar("Output")
_RESOURCE_NAME = re.compile(r"people/[A-Za-z0-9_-]{1,128}\Z")
# Only these statuses prove Google refused a write; every other status is an unknown outcome.
_DEFINITE_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "google-contacts", operation, message)


def _branch(
    operation: str, branch: str, kind: FailureKind, message: str, empty: Output
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))


def _retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[Any]:
    return QueryAttempt.retry(_failure(operation, kind, message), delay)


def _read_failure(operation: str, exchange: Exchange, empty: Output) -> QueryAttempt[Output] | None:
    if exchange.error == "credential":
        return _branch(
            operation,
            "defect",
            FailureKind.AUTHENTICATION,
            "connection credentials are unavailable or invalid",
            empty,
        )
    if exchange.error in ("request", "refresh", "not_built"):
        return _retry(operation, FailureKind.TRANSPORT, "Google Contacts request failed")
    if exchange.status == 429:
        return _retry(
            operation, FailureKind.RATE_LIMIT, "Google rate limited the request", exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500:
        return _retry(
            operation,
            FailureKind.AVAILABILITY,
            "Google Contacts is temporarily unavailable",
            exchange.retry_after,
        )
    if exchange.status != 200:
        return _branch(
            operation,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Google rejected HTTP {exchange.status}",
            empty,
        )
    if exchange.error == "too_large":
        return _branch(
            operation,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Google response exceeded the configured limit",
            empty,
        )
    if exchange.error:
        return _retry(operation, FailureKind.TRANSPORT, "Google response was interrupted")
    return None


def _document(body: bytes) -> dict[str, Any] | None:
    try:
        value: Any = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _valid_token(value: str) -> bool:
    return isinstance(value, str) and len(value.encode()) <= 4096 and "\r" not in value and "\n" not in value


def _contact(person: Any) -> Contact | None:
    if not isinstance(person, dict) or not isinstance(person.get("resourceName"), str):
        return None
    resource_name = person["resourceName"]
    if not _RESOURCE_NAME.fullmatch(resource_name):
        return None
    names = person.get("names")
    emails = person.get("emailAddresses")
    if names is None:
        names = []
    if emails is None:
        emails = []
    if not isinstance(names, list) or not isinstance(emails, list):
        return None
    if any(not isinstance(item, dict) or not isinstance(item.get("displayName", ""), str) for item in names):
        return None
    if any(not isinstance(item, dict) or not isinstance(item.get("value", ""), str) for item in emails):
        return None
    return Contact(
        resource_name,
        names[0].get("displayName", "") if names else "",
        emails[0].get("value", "") if emails else "",
    )


class ListContactsOperation:
    """Read one page of contact identities."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated contact page Query contract."""
        return definitions.LIST_CONTACTS_DEFINITION

    async def invoke(self, call: Call, input: ListContactsInput) -> QueryAttempt[ContactsPage]:
        """List contacts with a fixed names and email field mask."""
        empty = ContactsPage()
        if input.page_size < 0 or input.page_size > 1000 or not _valid_token(input.page_token):
            return _branch(
                "listContacts", "defect", FailureKind.VALIDATION, "contact page input is invalid", empty
            )
        query = {"personFields": "names,emailAddresses", "pageSize": str(input.page_size or 100)}
        if input.page_token:
            query["pageToken"] = input.page_token
        path = "/v1/people/me/connections?" + urlencode(sorted(query.items()))
        exchange = await self.client.request(call, path)
        failure = _read_failure("listContacts", exchange, empty)
        if failure is not None:
            return failure
        document = _document(exchange.body)
        if document is None:
            return _branch(
                "listContacts",
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned invalid contact page JSON",
                empty,
            )
        entries = document.get("connections", [])
        next_token = document.get("nextPageToken", "")
        if (
            not isinstance(entries, list)
            or len(entries) > (input.page_size or 100)
            or not _valid_token(next_token)
        ):
            return _branch(
                "listContacts",
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned invalid contact page JSON",
                empty,
            )
        contacts = [_contact(person) for person in entries]
        if any(contact is None for contact in contacts):
            return _branch(
                "listContacts",
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned an invalid contact resource",
                empty,
            )
        return QueryAttempt.branch_result(
            "listed",
            ContactsPage(tuple(contact for contact in contacts if contact is not None), next_token),
            Receipt(),
        )


class GetContactOperation:
    """Read one contact by People API resource name."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated contact Query contract."""
        return definitions.GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[Contact]:
        """Get a contact without retaining other People API fields."""
        empty = Contact()
        if not _RESOURCE_NAME.fullmatch(input.resource_name):
            return _branch(
                "getContact", "defect", FailureKind.VALIDATION, "contact resource name is invalid", empty
            )
        path = "/v1/" + input.resource_name + "?" + urlencode({"personFields": "names,emailAddresses"})
        exchange = await self.client.request(call, path)
        if exchange.status == 404 and not exchange.error:
            return _branch(
                "getContact", "notFound", FailureKind.PROVIDER_REJECTION, "contact was not found", empty
            )
        failure = _read_failure("getContact", exchange, empty)
        if failure is not None:
            return failure
        contact = _contact(_document(exchange.body))
        if contact is None or contact.resource_name != input.resource_name:
            return _branch(
                "getContact",
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned the wrong contact resource",
                empty,
            )
        return QueryAttempt.branch_result("found", contact, Receipt())


class CreateContactOperation:
    """Create one contact with a durable single-dispatch fence."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated contact-creation Mutation contract."""
        return definitions.CREATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateContactInput) -> IdempotencyKey:
        """Record Call identity; Google does not accept it as a deduplication key."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateContactInput) -> MutationAttempt[Contact]:
        """Create one contact, reading back a saved contact and resending unknown outcomes below the cap.

        A definite refusal is never resent, and uncertain is selected only at
        the send cap or when an earlier send may have created the contact.
        """
        if not _valid_contact_fields(input):
            return self._failure("defect", FailureKind.VALIDATION, "contact name or email is invalid")
        body: dict[str, Any] = {"names": [{"givenName": input.given_name}]}
        if input.family_name:
            body["names"][0]["familyName"] = input.family_name
        if input.email_address:
            body["emailAddresses"] = [{"value": input.email_address}]
        payload = json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode()
        try:
            fence = Fence(call, timedelta(seconds=30), max_sends=call.max_sends)
            decision = await fence.decide()
        except ValueError:
            return self._failure(
                "defect", FailureKind.LOCAL_DEFECT, "Google Contacts dispatch fence is unavailable"
            )
        saved_resource_name = decision.marker.provider_id if decision.marker is not None else ""
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(
                FailureKind.AVAILABILITY,
                "contact dispatch checkpoint is unreadable; no contact was sent in this attempt",
            )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            if saved_resource_name:
                return await self._read_back_created_contact(call, saved_resource_name)
            return self._uncertain(
                FailureKind.TRANSPORT,
                "contact creation reached the send cap without confirmation; "
                "inspect Contacts before creating another",
            )
        # Google returns a resource name only for a contact it created, so a saved one is never resent.
        if decision.kind == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED and saved_resource_name:
            return await self._read_back_created_contact(call, saved_resource_name)
        # This attempt's send is the last one the cap allows when no further send remains.
        can_resend_unknown_outcome = decision.prior_send_upper_bound + 1 < call.max_sends
        has_possible_earlier_send = decision.prior_send_upper_bound > 0
        token, error = await self.client.resolve_token(call)
        if error == "credential":
            return self._local_failure(
                has_possible_earlier_send,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if error:
            # After a possible earlier send, notSent would let the next attempt drop that send from the count.
            if decision.kind == DecisionKind.SEND_ALLOWED and not has_possible_earlier_send:
                try:
                    await fence.record_not_sent()
                except Exception:
                    return self._retry(FailureKind.TRANSPORT, "credential refresh checkpoint is unavailable")
            return self._retry(FailureKind.TRANSPORT, "connection credentials could not be refreshed")
        path = "/v1/people:createContact?" + urlencode({"personFields": "names,emailAddresses"})
        observed_statuses: list[int] = []
        try:
            exchange = await fence.dispatch(
                lambda _: self.client.request(
                    call, path, token=token, method="POST", body=payload, observed_statuses=observed_statuses
                )
            )
        except (CheckpointError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.TRANSPORT, "contact dispatch was not started")
        except Exception:
            if any(200 <= status < 300 for status in observed_statuses):
                # The write window ended after Google accepted the create, so it is never resent.
                return self._uncertain(
                    FailureKind.TRANSPORT,
                    "Google accepted the contact but its response was interrupted; "
                    "inspect Contacts before creating another",
                )
            return self._resend_or_select_uncertain(
                can_resend_unknown_outcome, FailureKind.TRANSPORT, "contact creation outcome is unknown"
            )
        if exchange.error == "not_built" or (exchange.error == "request" and not exchange.request_sent):
            try:
                await fence.record_can_resend()
            except Exception:
                return self._resend_or_select_uncertain(
                    can_resend_unknown_outcome, FailureKind.TRANSPORT, "contact creation outcome is unknown"
                )
            return self._retry(FailureKind.TRANSPORT, "Google could not be reached before sending")
        if exchange.error == "request":
            return self._resend_or_select_uncertain(
                can_resend_unknown_outcome, FailureKind.TRANSPORT, "contact creation outcome is unknown"
            )
        if exchange.status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return self._retry(FailureKind.AVAILABILITY, "Google retry checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Google did not create the contact", exchange.retry_after)
        contact = None if exchange.error else _contact(_document(exchange.body))
        is_resource_name_saved = False
        if contact is not None:
            try:
                await fence.record_provider_id(contact.resource_name)
                is_resource_name_saved = True
            except Exception:
                pass  # A lost provider-ID heartbeat counts this send, so the cap still holds.
        is_success_status = 200 <= exchange.status < 300
        if is_success_status and contact is not None:
            return MutationAttempt.branch_result("created", contact, Receipt())
        if is_success_status:
            # A 2xx proves Google created the contact; without its resource name it cannot be read back.
            return self._uncertain(
                FailureKind.PROTOCOL,
                "Google accepted the contact but returned no usable resource name; "
                "inspect Contacts before creating another",
            )
        if contact is not None:
            # A resource name proves the create despite the status, so it is read back and never resent.
            message = f"Google returned a contact resource name with HTTP {exchange.status}"
            if is_resource_name_saved:
                return self._retry(
                    FailureKind.PROTOCOL, message + "; the next attempt reads it back", exchange.retry_after
                )
            return self._uncertain(
                FailureKind.PROTOCOL,
                message + ", and its checkpoint failed; inspect Contacts before creating another",
            )
        # A refusal whose body cannot be read safely might hide a resource name, so its outcome is unknown.
        if exchange.status in _DEFINITE_REFUSAL_STATUSES and not exchange.error:
            return await self._reject_or_select_uncertain(fence, has_possible_earlier_send, exchange.status)
        return self._resend_or_select_uncertain(
            can_resend_unknown_outcome,
            FailureKind.AVAILABILITY,
            f"contact creation outcome is unknown after HTTP {exchange.status}",
            exchange.retry_after,
        )

    async def _read_back_created_contact(self, call: Call, resource_name: str) -> MutationAttempt[Contact]:
        """Confirm a contact whose resource name an earlier attempt saved."""
        if not _RESOURCE_NAME.fullmatch(resource_name):
            return self._uncertain(
                FailureKind.PROTOCOL,
                "the saved contact resource name is invalid; inspect Contacts before creating another",
            )
        path = "/v1/" + resource_name + "?" + urlencode({"personFields": "names,emailAddresses"})
        exchange = await self.client.request(call, path)
        if exchange.error == "credential":
            return self._uncertain(
                FailureKind.AUTHENTICATION,
                "contact read-back credentials are unavailable; "
                "reconnect the connection to confirm the contact",
            )
        # The contact was accepted, so a body that breaks mid-read is read again, never resent.
        if exchange.error in ("refresh", "request", "not_built", "read"):
            return self._retry(FailureKind.TRANSPORT, "contact read-back request failed")
        if exchange.status == 429:
            return self._retry(
                FailureKind.RATE_LIMIT, "Google rate limited the contact read-back", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY,
                "Google Contacts is temporarily unavailable for read-back",
                exchange.retry_after,
            )
        contact = None if exchange.status != 200 or exchange.error else _contact(_document(exchange.body))
        if contact is None or contact.resource_name != resource_name:
            return self._uncertain(
                FailureKind.PROTOCOL,
                "contact read-back could not confirm the contact; inspect Contacts before creating another",
            )
        return MutationAttempt.branch_result("created", contact, Receipt())

    def _resend_or_select_uncertain(
        self, can_resend_unknown_outcome: bool, kind: FailureKind, message: str, delay: float = 0
    ) -> MutationAttempt[Contact]:
        """Retry a possibly created contact while the send cap allows another send."""
        if can_resend_unknown_outcome:
            # The claim stays the last marker, so the next attempt counts this send.
            return self._retry(kind, message, delay)
        return self._uncertain(
            kind, message + "; the send cap is reached, so inspect Contacts before creating another"
        )

    async def _reject_or_select_uncertain(
        self, fence: Fence, has_possible_earlier_send: bool, status: int
    ) -> MutationAttempt[Contact]:
        """Select providerRejected only when no earlier send may have created the contact."""
        kind = {401: FailureKind.AUTHENTICATION, 403: FailureKind.AUTHORIZATION}.get(
            status, FailureKind.PROVIDER_REJECTION
        )
        message = f"Google rejected HTTP {status}"
        if has_possible_earlier_send:
            return self._uncertain(
                kind, message + " after an earlier unconfirmed send; inspect Contacts before creating another"
            )
        try:
            await fence.record_can_resend()
        except Exception:
            pass  # The refusal ends the Step, so a lost checkpoint cannot cause a resend.
        return self._failure("providerRejected", kind, message)

    def _local_failure(
        self, has_possible_earlier_send: bool, kind: FailureKind, message: str
    ) -> MutationAttempt[Contact]:
        """Select defect only when no earlier send of this call may have created the contact."""
        if has_possible_earlier_send:
            return self._uncertain(
                kind, message + " after an earlier unconfirmed send; inspect Contacts before creating another"
            )
        return self._failure("defect", kind, message)

    @staticmethod
    def _failure(branch: str, kind: FailureKind, message: str) -> MutationAttempt[Contact]:
        return MutationAttempt.branch_result(
            branch, Contact(), Receipt(), _failure("createContact", kind, message)
        )

    @staticmethod
    def _retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Contact]:
        return MutationAttempt.retry(_failure("createContact", kind, message), delay)

    @staticmethod
    def _uncertain(kind: FailureKind, message: str) -> MutationAttempt[Contact]:
        return MutationAttempt.uncertain(Contact(), _failure("createContact", kind, message), Receipt())


_PERSON_REVISION_FIELDS = "names,emailAddresses,metadata"
_PERSON_WRITE_FIELDS = "names,emailAddresses"


class GetContactRevisionOperation:
    """Read the CONTACT source revision required for a guarded update."""

    def __init__(self, client: Client) -> None:
        """Bind the People API client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated revision Query contract."""
        return definitions.GET_CONTACT_REVISION_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[ContactRevision]:
        """Project the matching contact and its source etag."""
        operation = "getContactRevision"
        empty = ContactRevision()
        if not _RESOURCE_NAME.fullmatch(input.resource_name):
            return _branch(
                operation, "defect", FailureKind.VALIDATION, "contact resource name is invalid", empty
            )
        exchange = await self.client.request(call, _revision_path(input.resource_name))
        if exchange.status == 404 and not exchange.error:
            return _branch(
                operation, "notFound", FailureKind.PROVIDER_REJECTION, "contact was not found", empty
            )
        failed = _read_failure(operation, exchange, empty)
        if failed is not None:
            return failed
        person = _write_contact_person(exchange.body)
        contact = _contact(person)
        if person is None or contact is None or contact.resource_name != input.resource_name:
            return _branch(
                operation,
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned the wrong contact resource",
                empty,
            )
        sources = (person.get("metadata") or {}).get("sources") or []
        for source in sources:
            if source and source.get("type") == "CONTACT" and _valid_etag(source.get("etag")):
                return QueryAttempt.branch_result(
                    "found",
                    ContactRevision(
                        contact.resource_name, contact.display_name, contact.email_address, source["etag"]
                    ),
                    Receipt(),
                )
        return _branch(
            operation,
            "invalidResponse",
            FailureKind.PROTOCOL,
            "Google returned no usable contact source etag",
            empty,
        )


class UpdateContactOperation:
    """Replace the name and email only at a matching CONTACT source revision."""

    def __init__(self, client: Client) -> None:
        """Bind the People API client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update Mutation contract."""
        return definitions.UPDATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: UpdateContactInput) -> IdempotencyKey:
        """Correlate the guarded update across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateContactInput) -> MutationAttempt[Contact]:
        """Replace contact fields and read back when Google reports a stale revision."""
        operation = "updateContact"
        empty = Contact()
        if (
            not _RESOURCE_NAME.fullmatch(input.resource_name)
            or not _valid_etag(input.etag)
            or not _valid_contact_fields(input)
        ):
            return _write_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "contact update input is invalid"
            )
        name = {"givenName": input.given_name}
        if input.family_name:
            name["familyName"] = input.family_name
        payload = {
            "resourceName": input.resource_name,
            "metadata": {"sources": [{"type": "CONTACT", "etag": input.etag}]},
            "names": [name],
            "emailAddresses": [{"value": input.email_address}] if input.email_address else [],
        }
        query = urlencode({"personFields": _PERSON_WRITE_FIELDS, "updatePersonFields": _PERSON_WRITE_FIELDS})
        exchange = await self.client.request(
            call,
            f"/v1/{input.resource_name}:updateContact?{query}",
            method="PATCH",
            body=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode(),
        )
        if exchange.error == "credential":
            return _write_credential_failure(operation, "update", exchange, empty)
        if exchange.status == 404 and not exchange.error and _is_definite_write_refusal(exchange):
            return _write_failure(
                operation, "notFound", empty, FailureKind.PROVIDER_REJECTION, "contact was not found"
            )
        if exchange.status == 412 or (exchange.status == 400 and b"failedPrecondition" in exchange.body):
            return await self._confirm_update(call, input)
        if exchange.error or exchange.status in (429, 408) or exchange.status >= 500:
            return _write_retry(
                operation,
                FailureKind.AVAILABILITY,
                "Google Contacts update is temporarily unavailable",
                exchange.retry_after,
            )
        if exchange.status != 200:
            if not _is_definite_write_refusal(exchange):
                return _write_retry(
                    operation,
                    FailureKind.AVAILABILITY,
                    "contact response does not prove refusal",
                    exchange.retry_after,
                )
            return _write_failure(
                operation,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"Google rejected HTTP {exchange.status}",
            )
        contact = _contact(_write_contact_person(exchange.body))
        if contact is None or contact.resource_name != input.resource_name:
            return _write_retry(operation, FailureKind.PROTOCOL, "Google returned an invalid updated contact")
        return MutationAttempt.branch_result("updated", contact, Receipt())

    async def _confirm_update(self, call: Call, input: UpdateContactInput) -> MutationAttempt[Contact]:
        operation = "updateContact"
        exchange = await self.client.request(call, _revision_path(input.resource_name))
        if exchange.error or exchange.status != 200:
            return _write_retry(
                operation,
                FailureKind.AVAILABILITY,
                "contact revision could not be confirmed",
                exchange.retry_after,
            )
        person = _write_contact_person(exchange.body)
        contact = _contact(person)
        if person is None or contact is None or contact.resource_name != input.resource_name:
            return _write_retry(
                operation, FailureKind.PROTOCOL, "Google returned an invalid contact revision"
            )
        names = person.get("names") or []
        if names:
            name = names[0] or {}
            if (
                (name.get("givenName") or "") == input.given_name
                and (name.get("familyName") or "") == input.family_name
                and contact.email_address == input.email_address
            ):
                return MutationAttempt.branch_result("updated", contact, Receipt())
        return _write_retry(operation, FailureKind.AVAILABILITY, "contact update could not be confirmed")


class DeleteContactOperation:
    """Delete a contact and treat a confirmed absence as completion."""

    def __init__(self, client: Client) -> None:
        """Bind the People API client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion Mutation contract."""
        return definitions.DELETE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeleteContactInput) -> IdempotencyKey:
        """Correlate repeated deletions through one Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteContactInput) -> MutationAttempt[DeletedContact]:
        """Delete by resource name and verify Google's confirmation."""
        operation = "deleteContact"
        empty = DeletedContact()
        if not _RESOURCE_NAME.fullmatch(input.resource_name):
            return _write_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "contact resource name is invalid"
            )
        exchange = await self.client.request(
            call, f"/v1/{input.resource_name}:deleteContact", method="DELETE"
        )
        if exchange.error == "credential":
            return _write_credential_failure(operation, "deletion", exchange, empty)
        if exchange.error:
            return _write_retry(operation, FailureKind.TRANSPORT, "contact deletion response failed")
        result = DeletedContact(input.resource_name)
        if exchange.status == 204:
            return MutationAttempt.branch_result("deleted", result, Receipt())
        if exchange.status == 200:
            try:
                confirmation = json.loads(exchange.body)
            except ValueError:
                confirmation = False
            if confirmation is None or confirmation == {}:
                return MutationAttempt.branch_result("deleted", result, Receipt())
            return _write_retry(
                operation, FailureKind.PROTOCOL, "Google returned an unconfirmed deletion response"
            )
        if exchange.status == 429:
            return _write_retry(
                operation, FailureKind.RATE_LIMIT, "Google rate limited the deletion", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _write_retry(
                operation,
                FailureKind.AVAILABILITY,
                "contact deletion is temporarily unavailable",
                exchange.retry_after,
            )
        is_definite_refusal = _is_definite_write_refusal(exchange)
        if exchange.status == 404 and is_definite_refusal:
            return MutationAttempt.branch_result("deleted", result, Receipt())
        if not is_definite_refusal:
            evidence = "absence" if exchange.status == 404 else "refusal"
            return _write_retry(
                operation,
                FailureKind.AVAILABILITY,
                f"contact deletion response does not prove {evidence}",
                exchange.retry_after,
            )
        return _write_failure(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Google rejected HTTP {exchange.status}",
        )


def _revision_path(resource_name: str) -> str:
    return "/v1/" + resource_name + "?" + urlencode({"personFields": _PERSON_REVISION_FIELDS})


def _valid_contact_fields(input: CreateContactInput | UpdateContactInput) -> bool:
    values = (input.given_name, input.family_name, input.email_address)
    try:
        lengths = tuple(len(value.encode()) for value in values)
    except UnicodeEncodeError:
        return False
    if not input.given_name.strip() or lengths[0] > 256 or lengths[1] > 256 or lengths[2] > 320:
        return False
    email = input.email_address
    return not (
        "\r" in email or "\n" in email or (email and ("@" not in email or " " in email or "\t" in email))
    )


def _valid_etag(value: object) -> bool:
    try:
        return isinstance(value, str) and 0 < len(value.encode()) <= 1024
    except UnicodeEncodeError:
        return False


def _write_contact_person(body: bytes) -> dict[str, Any] | None:
    person = _document(body)
    if person is None:
        return None
    metadata = person.get("metadata")
    if metadata is not None and not isinstance(metadata, dict):
        return None
    if not _valid_string_fields(person.get("names"), ("givenName", "familyName")):
        return None
    if not _valid_string_fields(metadata.get("sources") if metadata else None, ("type", "etag")):
        return None
    return person


def _valid_string_fields(values: Any, keys: tuple[str, ...]) -> bool:
    if values is None:
        return True
    return isinstance(values, list) and all(
        item is None
        or (
            isinstance(item, dict)
            and all(item.get(key) is None or isinstance(item[key], str) for key in keys)
        )
        for item in values
    )


def _is_definite_write_refusal(exchange: Exchange) -> bool:
    envelope = _document(exchange.body)
    if (
        exchange.status not in _DEFINITE_REFUSAL_STATUSES
        or envelope is None
        or envelope.get("resourceName") is not None
    ):
        return False
    error = envelope.get("error")
    return (
        isinstance(error, dict)
        and type(error.get("code")) is int
        and error["code"] == exchange.status
        and isinstance(error.get("message"), str)
        and bool(error["message"])
        and isinstance(error.get("status"), str)
        and bool(error["status"])
    )


def _write_credential_failure(
    operation: str, action: str, exchange: Exchange, empty: Output
) -> MutationAttempt[Output]:
    if exchange.status:
        return _write_retry(
            operation, FailureKind.AVAILABILITY, f"contact {action} response cannot be confirmed"
        )
    return _write_failure(
        operation,
        "defect",
        empty,
        FailureKind.AUTHENTICATION,
        "connection credentials are unavailable or invalid",
    )


def _write_failure(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))


def _write_retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)
