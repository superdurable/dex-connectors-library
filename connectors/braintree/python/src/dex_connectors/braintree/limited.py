# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Braintree mutations that require a durable dispatch checkpoint."""

from __future__ import annotations

import asyncio
import json
import os
import re
import stat
from collections.abc import Callable
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import Any, ClassVar

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    State,
)

from . import models
from ._generated import definitions
from .client import _Exchange, _valid_graphql_id
from .mutations import _customer_profile, _definite_refusal, _Input, _Mutation, _Output, _valid_customer_email
from .queries import _DISPUTE_STATUSES, _dispute, _object, _string, _valid_byte_length, _valid_order_id


class _LimitedMutation(_Mutation[_Input, _Output]):
    _allow_blind_resend: ClassVar[bool] = True

    async def _limited(
        self,
        call: Call,
        values: dict[str, Any],
        decode: Callable[[Any], _Output],
        *,
        dispute_id: str = "",
        confirm: Callable[[models.DisputeProfile], _Output | None] | None = None,
        file_input: models.CreateDisputeFileEvidenceInput | None = None,
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._branch(
                "defect", FailureKind.LOCAL_DEFECT, "Braintree dispatch checkpoint is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.TRANSPORT, "Braintree dispatch checkpoint could not be trusted")
        prior = decision.prior_send_upper_bound or 0
        if (
            confirm is not None
            and prior
            and (decision.marker is None or decision.marker.state != State.CAN_RESEND)
        ):
            lookup = await self._client.get_dispute().invoke(call, models.GetDisputeInput(dispute_id))
            profile = lookup.value
            if lookup.branch != "found" or profile is None or profile.status not in _DISPUTE_STATUSES:
                return self._retry(FailureKind.AVAILABILITY, "Braintree dispute read-back is unavailable")
            recovered = confirm(profile)
            if recovered is not None:
                return MutationAttempt.branch_result(self._success, recovered, Receipt())
            if profile.status != "OPEN":
                return self._uncertain("Braintree dispute changed status after an unknown send")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED or (
            not self._allow_blind_resend and decision.kind != DecisionKind.SEND_ALLOWED
        ):
            return self._uncertain("Braintree write remains unconfirmed")

        variables = {"input": {"clientMutationId": call.id, **values}}
        multipart = None
        if file_input is not None:
            try:
                content, media_type = await asyncio.to_thread(
                    _read_evidence,
                    self._client._evidence_directory,
                    file_input,
                )
            except (OSError, ValueError, RuntimeError):
                if prior:
                    return self._retry(
                        FailureKind.TRANSPORT, "an earlier possible Braintree write remains unconfirmed"
                    )
                return self._invalid("file evidence is unavailable or invalid")
            multipart = [
                (
                    "operations",
                    (
                        None,
                        json.dumps(
                            {"query": self._query, "variables": {**variables, "file": None}},
                            separators=(",", ":"),
                            sort_keys=True,
                        ),
                        "application/json",
                    ),
                ),
                ("map", (None, '{"file_to_upload":"variables.file"}')),
                ("file_to_upload", (file_input.file_name, content, media_type)),
            ]

        async def send(_: datetime) -> _Exchange:
            if multipart is not None:
                return await self._client._post(call, None, multipart)
            return await self._client._graphql(call, self._query, variables)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.AVAILABILITY, "Braintree dispatch was deferred")
        if response.status in (429, 503) or (prior == 0 and _definite_refusal(response)):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Braintree resend checkpoint is unavailable")
        return self._complete(response, prior > 0, decode)

    def _uncertain(self, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(
            self._empty(), self._failure(FailureKind.TRANSPORT, message), Receipt()
        )


class CreateCustomerOperation(_LimitedMutation[models.CreateCustomerInput, models.CustomerProfile]):
    """Create a customer under a durable send cap."""

    _definition = definitions.CREATE_CUSTOMER_DEFINITION
    _query = (
        "mutation CreateCustomer($input: CreateCustomerInput!) "
        "{ createCustomer(input: $input) { customer { id firstName lastName email } } }"
    )
    _success = "created"
    _empty = models.CustomerProfile
    _has_not_found_branch = False

    async def invoke(
        self, call: Call, input: models.CreateCustomerInput
    ) -> MutationAttempt[models.CustomerProfile]:
        """Create one customer from the supplied contact fields."""
        if not (
            _valid_order_id(input.first_name)
            and _valid_order_id(input.last_name)
            and _valid_customer_email(input.email)
        ):
            return self._invalid("customer contact fields are invalid")
        return await self._limited(
            call,
            {"customer": {"firstName": input.first_name, "lastName": input.last_name, "email": input.email}},
            _customer_profile,
        )


class _PaymentMethodMutation(_LimitedMutation[_Input, models.PaymentMethodProfile]):
    _empty = models.PaymentMethodProfile

    async def _payment_method(
        self,
        call: Call,
        values: dict[str, Any],
        expected_id: str = "",
    ) -> MutationAttempt[models.PaymentMethodProfile]:
        return await self._limited(call, values, lambda payload: _payment_profile(payload, expected_id))


class VaultPaymentMethodOperation(_PaymentMethodMutation[models.VaultPaymentMethodInput]):
    """Vault one payment method under a durable send cap."""

    _definition = definitions.VAULT_PAYMENT_METHOD_DEFINITION
    _query = (
        "mutation VaultPaymentMethod($input: VaultPaymentMethodInput!) "
        "{ vaultPaymentMethod(input: $input) { paymentMethod { id usage } } }"
    )
    _success = "vaulted"

    async def invoke(
        self, call: Call, input: models.VaultPaymentMethodInput
    ) -> MutationAttempt[models.PaymentMethodProfile]:
        """Vault the supplied payment method for an optional customer."""
        if not _valid_graphql_id(input.payment_method_id) or (
            input.customer_id and not _valid_graphql_id(input.customer_id)
        ):
            return self._invalid("payment method input is invalid")
        values = {"paymentMethodId": input.payment_method_id}
        if input.customer_id:
            values["customerId"] = input.customer_id
        return await self._payment_method(call, values)


class UpdateCreditCardCardholderNameOperation(
    _PaymentMethodMutation[models.UpdateCreditCardCardholderNameInput]
):
    """Update the cardholder name of a vaulted payment method."""

    _definition = definitions.UPDATE_CREDIT_CARD_CARDHOLDER_NAME_DEFINITION
    _query = (
        "mutation UpdateCreditCardCardholderName($input: UpdateCreditCardCardholderNameInput!) "
        "{ updateCreditCardCardholderName(input: $input) { paymentMethod { id usage } } }"
    )
    _success = "updated"

    async def invoke(
        self,
        call: Call,
        input: models.UpdateCreditCardCardholderNameInput,
    ) -> MutationAttempt[models.PaymentMethodProfile]:
        """Set the name and confirm the payment method identity."""
        if (
            not _valid_graphql_id(input.payment_method_id)
            or not input.cardholder_name
            or not _valid_order_id(input.cardholder_name)
        ):
            return self._invalid("payment method input is invalid")
        return await self._payment_method(
            call,
            {"paymentMethodId": input.payment_method_id, "cardholderName": input.cardholder_name},
            input.payment_method_id,
        )


class UpdateCreditCardExpirationDateOperation(
    _PaymentMethodMutation[models.UpdateCreditCardExpirationDateInput]
):
    """Update expiration metadata for a vaulted payment method."""

    _definition = definitions.UPDATE_CREDIT_CARD_EXPIRATION_DATE_DEFINITION
    _query = (
        "mutation UpdateCreditCardExpirationDate($input: UpdateCreditCardExpirationDateInput!) "
        "{ updateCreditCardExpirationDate(input: $input) { paymentMethod { id usage } } }"
    )
    _success = "updated"

    async def invoke(
        self,
        call: Call,
        input: models.UpdateCreditCardExpirationDateInput,
    ) -> MutationAttempt[models.PaymentMethodProfile]:
        """Set the expiration month and year."""
        if (
            not _valid_graphql_id(input.payment_method_id)
            or not re.fullmatch(r"0[1-9]|1[0-2]|\+[1-9]", input.expiration_month)
            or not re.fullmatch(r"[2-9][0-9]{3}", input.expiration_year)
        ):
            return self._invalid("payment method input is invalid")
        return await self._payment_method(
            call,
            {
                "paymentMethodId": input.payment_method_id,
                "expirationMonth": input.expiration_month,
                "expirationYear": input.expiration_year,
            },
            input.payment_method_id,
        )


class UpdateCreditCardBillingAddressOperation(
    _PaymentMethodMutation[models.UpdateCreditCardBillingAddressInput]
):
    """Update billing address metadata for a vaulted payment method."""

    _definition = definitions.UPDATE_CREDIT_CARD_BILLING_ADDRESS_DEFINITION
    _query = (
        "mutation UpdateCreditCardBillingAddress($input: UpdateCreditCardBillingAddressInput!) "
        "{ updateCreditCardBillingAddress(input: $input) { paymentMethod { id usage } } }"
    )
    _success = "updated"

    async def invoke(
        self,
        call: Call,
        input: models.UpdateCreditCardBillingAddressInput,
    ) -> MutationAttempt[models.PaymentMethodProfile]:
        """Set the billing address fields and confirm the payment method identity."""
        if not (
            _valid_graphql_id(input.payment_method_id)
            and _nonblank_bounded(input.address_line1, 255)
            and _nonblank_bounded(input.city, 255)
            and _valid_byte_length(input.state, 255)
            and _nonblank_bounded(input.postal_code, 9)
            and _valid_byte_length(input.country_code, 2)
            and len(input.country_code.encode()) == 2
        ):
            return self._invalid("payment method input is invalid")
        return await self._payment_method(
            call,
            {
                "paymentMethodId": input.payment_method_id,
                "billingAddress": {
                    "addressLine1": input.address_line1,
                    "adminArea2": input.city,
                    "adminArea1": input.state,
                    "postalCode": input.postal_code,
                    "countryCode": input.country_code,
                },
            },
            input.payment_method_id,
        )


class _DisputeStatus(_LimitedMutation[models.GetDisputeInput, models.DisputeProfile]):
    _empty = models.DisputeProfile
    _allow_blind_resend = False
    _desired_status: ClassVar[str]

    async def invoke(
        self, call: Call, input: models.GetDisputeInput
    ) -> MutationAttempt[models.DisputeProfile]:
        """Apply the requested status and recover a previously confirmed result."""
        if not _valid_graphql_id(input.dispute_id):
            return self._invalid("disputeId is invalid")

        def confirm(profile: models.DisputeProfile) -> models.DisputeProfile | None:
            return profile if profile.status == self._desired_status else None

        def decode(payload: Any) -> models.DisputeProfile:
            profile = _dispute(_object(_object(payload).get("dispute")))
            if profile.id != input.dispute_id or profile.status != self._desired_status:
                raise ValueError("Braintree dispute identity or status differs")
            return profile

        return await self._limited(
            call,
            {"disputeId": input.dispute_id},
            decode,
            dispute_id=input.dispute_id,
            confirm=confirm,
        )


class AcceptDisputeOperation(_DisputeStatus):
    """Accept an open dispute."""

    _definition = definitions.ACCEPT_DISPUTE_DEFINITION
    _query = (
        "mutation AcceptDispute($input: AcceptDisputeInput!) "
        "{ acceptDispute(input: $input) { dispute { id status replyByDate } } }"
    )
    _success = "accepted"
    _desired_status = "ACCEPTED"


class FinalizeDisputeOperation(_DisputeStatus):
    """Submit a dispute and its evidence."""

    _definition = definitions.FINALIZE_DISPUTE_DEFINITION
    _query = (
        "mutation FinalizeDispute($input: FinalizeDisputeInput!) "
        "{ finalizeDispute(input: $input) { dispute { id status replyByDate } } }"
    )
    _success = "finalized"
    _desired_status = "DISPUTED"


class CreateDisputeTextEvidenceOperation(
    _LimitedMutation[models.CreateDisputeTextEvidenceInput, models.DisputeTextEvidenceProfile]
):
    """Attach a categorized text statement to an open dispute."""

    _definition = definitions.CREATE_DISPUTE_TEXT_EVIDENCE_DEFINITION
    _query = (
        "mutation CreateDisputeTextEvidence($input: CreateDisputeTextEvidenceInput!) "
        "{ createDisputeTextEvidence(input: $input) { evidence { id category content } } }"
    )
    _success = "created"
    _empty = models.DisputeTextEvidenceProfile
    _allow_blind_resend = False

    async def invoke(
        self,
        call: Call,
        input: models.CreateDisputeTextEvidenceInput,
    ) -> MutationAttempt[models.DisputeTextEvidenceProfile]:
        """Attach the statement or confirm a matching statement from an earlier call."""
        if not (
            _valid_graphql_id(input.dispute_id)
            and _valid_category(input.category)
            and _nonblank_bounded(input.content, 4000)
        ):
            return self._invalid("dispute text evidence input is invalid")

        def confirm(profile: models.DisputeProfile) -> models.DisputeTextEvidenceProfile | None:
            for item in profile.evidence or ():
                if (
                    _valid_graphql_id(item.id)
                    and item.category == input.category
                    and item.content == input.content
                ):
                    return models.DisputeTextEvidenceProfile(item.id, item.category, item.content)
            return None

        def decode(payload: Any) -> models.DisputeTextEvidenceProfile:
            item = _evidence(payload, input.category)
            if item.content != input.content:
                raise ValueError("Braintree text evidence differs")
            return models.DisputeTextEvidenceProfile(item.id, item.category, item.content)

        return await self._limited(
            call,
            {"disputeId": input.dispute_id, "category": input.category, "content": input.content},
            decode,
            dispute_id=input.dispute_id,
            confirm=confirm,
        )


class CreateDisputeFileEvidenceOperation(
    _LimitedMutation[models.CreateDisputeFileEvidenceInput, models.DisputeEvidenceProfile]
):
    """Upload an immutable evidence file from the configured worker directory."""

    _definition = definitions.CREATE_DISPUTE_FILE_EVIDENCE_DEFINITION
    _query = (
        "mutation CreateDisputeFileEvidence($input: CreateDisputeFileEvidenceInput!) "
        "{ createDisputeFileEvidence(input: $input) { dispute { id } evidence { id category } } }"
    )
    _success = "created"
    _empty = models.DisputeEvidenceProfile
    _allow_blind_resend = False

    async def invoke(
        self,
        call: Call,
        input: models.CreateDisputeFileEvidenceInput,
    ) -> MutationAttempt[models.DisputeEvidenceProfile]:
        """Verify the file and submit one multipart upload under the dispatch fence."""
        if not (
            _valid_graphql_id(input.dispute_id)
            and _valid_category(input.category)
            and re.fullmatch(r"[A-Za-z0-9._-]{1,255}", input.file_name)
            and input.file_name not in (".", "..")
            and re.fullmatch(r"[0-9a-f]{64}", input.expected_sha256)
        ):
            return self._invalid("dispute file evidence input is invalid")

        def decode(payload: Any) -> models.DisputeEvidenceProfile:
            dispute = _object(_object(payload).get("dispute"))
            if _string(dispute, "id") != input.dispute_id:
                raise ValueError("Braintree evidence dispute identity differs")
            return _evidence(payload, input.category)

        return await self._limited(
            call, {"disputeId": input.dispute_id, "category": input.category}, decode, file_input=input
        )


def _payment_profile(payload: Any, expected_id: str) -> models.PaymentMethodProfile:
    value = _object(_object(payload).get("paymentMethod"))
    identity, usage = _string(value, "id"), _string(value, "usage")
    if not _valid_graphql_id(identity) or usage != "MULTI_USE" or (expected_id and expected_id != identity):
        raise ValueError("Braintree payment method identity or usage differs")
    return models.PaymentMethodProfile(identity, usage)


def _evidence(payload: Any, category: str) -> models.DisputeEvidenceProfile:
    value = _object(_object(payload).get("evidence"))
    identity, received_category = _string(value, "id"), _string(value, "category")
    if not _valid_graphql_id(identity) or received_category != category:
        raise ValueError("Braintree evidence identity or category differs")
    return models.DisputeEvidenceProfile(identity, received_category, _string(value, "content"))


def _valid_category(value: str) -> bool:
    return re.fullmatch(r"[A-Z_]{1,64}", value) is not None


def _nonblank_bounded(value: str, maximum: int) -> bool:
    return _valid_byte_length(value, maximum) and bool(value.strip())


_MAX_EVIDENCE_BYTES = 4 * 1024 * 1024
_MEDIA_SIGNATURES = (
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"%PDF-", "application/pdf"),
)


def _read_evidence(
    directory: Path | None,
    input: models.CreateDisputeFileEvidenceInput,
) -> tuple[bytes, str]:
    if directory is None:
        raise ValueError("evidence upload is disabled")
    root = directory.resolve(strict=True)
    path = (root / input.file_name).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError("evidence file is outside the configured directory")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= _MAX_EVIDENCE_BYTES:
            raise ValueError("invalid evidence file size or type")
        data = file.read(_MAX_EVIDENCE_BYTES + 1)
    if not 0 < len(data) <= _MAX_EVIDENCE_BYTES or sha256(data).hexdigest() != input.expected_sha256:
        raise ValueError("evidence digest or size differs")
    for prefix, media_type in _MEDIA_SIGNATURES:
        if data.startswith(prefix):
            return data, media_type
    raise ValueError("unsupported evidence file format")
