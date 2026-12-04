# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CaptureTransactionInput, ChargePaymentMethodInput, CreateCustomerInput, CreateDisputeFileEvidenceInput, CreateDisputeTextEvidenceInput, CustomerDeleteResult, CustomerProfile, DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult, DisputeEvidenceProfile, DisputeProfile, DisputeTextEvidenceProfile, DisputesPage, GetCustomerInput, GetDisputeInput, GetPaymentMethodInput, GetRefundInput, GetTransactionInput, PaymentMethodDeleteResult, PaymentMethodProfile, RefundProfile, RefundTransactionInput, SearchDisputesInput, SearchTransactionsInput, TransactionProfile, TransactionsPage, UpdateCreditCardBillingAddressInput, UpdateCreditCardCardholderNameInput, UpdateCreditCardExpirationDateInput, UpdateCustomerInput, VaultPaymentMethodInput

StepInput = TypeVar("StepInput")

def new_get_dispute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDisputeInput],
    found: dex.StepTarget[QueryResult[DisputeProfile]],
    not_found: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DisputeProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDisputeInput, DisputeProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_dispute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_dispute_step, '__module__', 'dex_connectors.braintree.steps')

def new_search_disputes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchDisputesInput],
    searched: dex.StepTarget[QueryResult[DisputesPage]],
    not_found: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DisputesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchDisputesInput, DisputesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_disputes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_disputes_step, '__module__', 'dex_connectors.braintree.steps')

def new_accept_dispute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDisputeInput],
    accepted: dex.StepTarget[MutationResult[DisputeProfile]],
    not_found: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DisputeProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetDisputeInput, DisputeProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "accepted": accepted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "accept_dispute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_accept_dispute_step, '__module__', 'dex_connectors.braintree.steps')

def new_create_dispute_text_evidence_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDisputeTextEvidenceInput],
    created: dex.StepTarget[MutationResult[DisputeTextEvidenceProfile]],
    not_found: dex.StepTarget[MutationResult[DisputeTextEvidenceProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DisputeTextEvidenceProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[DisputeTextEvidenceProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[DisputeTextEvidenceProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DisputeTextEvidenceProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDisputeTextEvidenceInput, DisputeTextEvidenceProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_dispute_text_evidence"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_dispute_text_evidence_step, '__module__', 'dex_connectors.braintree.steps')

def new_create_dispute_file_evidence_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDisputeFileEvidenceInput],
    created: dex.StepTarget[MutationResult[DisputeEvidenceProfile]],
    not_found: dex.StepTarget[MutationResult[DisputeEvidenceProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DisputeEvidenceProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[DisputeEvidenceProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[DisputeEvidenceProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DisputeEvidenceProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDisputeFileEvidenceInput, DisputeEvidenceProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_dispute_file_evidence"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_dispute_file_evidence_step, '__module__', 'dex_connectors.braintree.steps')

def new_delete_dispute_evidence_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteDisputeEvidenceInput],
    deleted: dex.StepTarget[MutationResult[DisputeEvidenceDeleteResult]],
    not_found: dex.StepTarget[MutationResult[DisputeEvidenceDeleteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DisputeEvidenceDeleteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DisputeEvidenceDeleteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[DisputeEvidenceDeleteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DisputeEvidenceDeleteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_dispute_evidence"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_dispute_evidence_step, '__module__', 'dex_connectors.braintree.steps')

def new_finalize_dispute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDisputeInput],
    finalized: dex.StepTarget[MutationResult[DisputeProfile]],
    not_found: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[DisputeProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DisputeProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetDisputeInput, DisputeProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "finalized": finalized,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "finalize_dispute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_finalize_dispute_step, '__module__', 'dex_connectors.braintree.steps')

def new_search_transactions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchTransactionsInput],
    searched: dex.StepTarget[QueryResult[TransactionsPage]],
    not_found: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchTransactionsInput, TransactionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_transactions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_transactions_step, '__module__', 'dex_connectors.braintree.steps')

def new_charge_payment_method_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ChargePaymentMethodInput],
    charged: dex.StepTarget[MutationResult[TransactionProfile]],
    not_found: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransactionProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ChargePaymentMethodInput, TransactionProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "charged": charged,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "charge_payment_method"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_charge_payment_method_step, '__module__', 'dex_connectors.braintree.steps')

def new_capture_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CaptureTransactionInput],
    captured: dex.StepTarget[MutationResult[TransactionProfile]],
    not_found: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransactionProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CaptureTransactionInput, TransactionProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "captured": captured,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "capture_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_capture_transaction_step, '__module__', 'dex_connectors.braintree.steps')

def new_void_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTransactionInput],
    voided: dex.StepTarget[MutationResult[TransactionProfile]],
    not_found: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[TransactionProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransactionProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetTransactionInput, TransactionProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "voided": voided,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "void_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_void_transaction_step, '__module__', 'dex_connectors.braintree.steps')

def new_refund_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RefundTransactionInput],
    refunded: dex.StepTarget[MutationResult[RefundProfile]],
    not_found: dex.StepTarget[MutationResult[RefundProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RefundProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[RefundProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RefundProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RefundTransactionInput, RefundProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "refunded": refunded,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "refund_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_refund_transaction_step, '__module__', 'dex_connectors.braintree.steps')

def new_vault_payment_method_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], VaultPaymentMethodInput],
    vaulted: dex.StepTarget[MutationResult[PaymentMethodProfile]],
    not_found: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentMethodProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, VaultPaymentMethodInput, PaymentMethodProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "vaulted": vaulted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "vault_payment_method"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_vault_payment_method_step, '__module__', 'dex_connectors.braintree.steps')

def new_update_credit_card_cardholder_name_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCreditCardCardholderNameInput],
    updated: dex.StepTarget[MutationResult[PaymentMethodProfile]],
    not_found: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentMethodProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCreditCardCardholderNameInput, PaymentMethodProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_credit_card_cardholder_name"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_update_credit_card_cardholder_name_step, '__module__', 'dex_connectors.braintree.steps')

def new_update_credit_card_expiration_date_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCreditCardExpirationDateInput],
    updated: dex.StepTarget[MutationResult[PaymentMethodProfile]],
    not_found: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentMethodProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCreditCardExpirationDateInput, PaymentMethodProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_credit_card_expiration_date"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_update_credit_card_expiration_date_step, '__module__', 'dex_connectors.braintree.steps')

def new_update_credit_card_billing_address_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCreditCardBillingAddressInput],
    updated: dex.StepTarget[MutationResult[PaymentMethodProfile]],
    not_found: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PaymentMethodProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentMethodProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCreditCardBillingAddressInput, PaymentMethodProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_credit_card_billing_address"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_update_credit_card_billing_address_step, '__module__', 'dex_connectors.braintree.steps')

def new_delete_payment_method_from_vault_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPaymentMethodInput],
    deleted: dex.StepTarget[MutationResult[PaymentMethodDeleteResult]],
    not_found: dex.StepTarget[MutationResult[PaymentMethodDeleteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaymentMethodDeleteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaymentMethodDeleteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentMethodDeleteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentMethodDeleteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetPaymentMethodInput, PaymentMethodDeleteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_payment_method_from_vault"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_payment_method_from_vault_step, '__module__', 'dex_connectors.braintree.steps')

def new_create_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCustomerInput],
    created: dex.StepTarget[MutationResult[CustomerProfile]],
    provider_rejected: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomerProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCustomerInput, CustomerProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_customer_step, '__module__', 'dex_connectors.braintree.steps')

def new_update_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCustomerInput],
    updated: dex.StepTarget[MutationResult[CustomerProfile]],
    not_found: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomerProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCustomerInput, CustomerProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_customer_step, '__module__', 'dex_connectors.braintree.steps')

def new_delete_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCustomerInput],
    deleted: dex.StepTarget[MutationResult[CustomerDeleteResult]],
    not_found: dex.StepTarget[MutationResult[CustomerDeleteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CustomerDeleteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CustomerDeleteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomerDeleteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomerDeleteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetCustomerInput, CustomerDeleteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_customer_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCustomerInput],
    found: dex.StepTarget[QueryResult[CustomerProfile]],
    not_found: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomerProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCustomerInput, CustomerProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_customer_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_payment_method_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPaymentMethodInput],
    found: dex.StepTarget[QueryResult[PaymentMethodProfile]],
    not_found: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaymentMethodProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPaymentMethodInput, PaymentMethodProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_payment_method"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_payment_method_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_refund_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetRefundInput],
    found: dex.StepTarget[QueryResult[RefundProfile]],
    not_found: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RefundProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetRefundInput, RefundProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_refund"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_refund_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTransactionInput],
    found: dex.StepTarget[QueryResult[TransactionProfile]],
    not_found: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTransactionInput, TransactionProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_transaction_step, '__module__', 'dex_connectors.braintree.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
