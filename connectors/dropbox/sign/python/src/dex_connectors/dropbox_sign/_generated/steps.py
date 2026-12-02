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
from ..models import CancellationQueued, DeletedTemplate, GetSignatureRequestInput, ListSignatureRequestsInput, ListTemplatesInput, RemindSignatureRequestInput, SendSignatureRequestInput, SendSignatureRequestWithTemplateInput, SignatureRequestPage, SignatureRequestStatus, TemplateIdentityInput, TemplateMetadata, TemplatesPage, UpdateSignerNameInput, UpdatedSignerName

StepInput = TypeVar("StepInput")

def new_get_signature_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSignatureRequestInput],
    found: dex.StepTarget[QueryResult[SignatureRequestStatus]],
    not_found: dex.StepTarget[QueryResult[SignatureRequestStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SignatureRequestStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SignatureRequestStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[SignatureRequestStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SignatureRequestStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSignatureRequestInput, SignatureRequestStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_signature_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_signature_request_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_list_signature_requests_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSignatureRequestsInput],
    listed: dex.StepTarget[QueryResult[SignatureRequestPage]],
    provider_rejected: dex.StepTarget[QueryResult[SignatureRequestPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SignatureRequestPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SignatureRequestPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SignatureRequestPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSignatureRequestsInput, SignatureRequestPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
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
            operation=_bound_operation(connection, "list_signature_requests"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_signature_requests_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_send_signature_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendSignatureRequestInput],
    sent: dex.StepTarget[MutationResult[SignatureRequestStatus]],
    provider_rejected: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SignatureRequestStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendSignatureRequestInput, SignatureRequestStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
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
            operation=_bound_operation(connection, "send_signature_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_signature_request_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_send_signature_request_with_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendSignatureRequestWithTemplateInput],
    sent: dex.StepTarget[MutationResult[SignatureRequestStatus]],
    provider_rejected: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SignatureRequestStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendSignatureRequestWithTemplateInput, SignatureRequestStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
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
            operation=_bound_operation(connection, "send_signature_request_with_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_signature_request_with_template_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_cancel_incomplete_signature_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSignatureRequestInput],
    queued: dex.StepTarget[MutationResult[CancellationQueued]],
    not_found: dex.StepTarget[MutationResult[CancellationQueued]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CancellationQueued]] | None = None,
    defect: dex.StepTarget[MutationResult[CancellationQueued]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CancellationQueued]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetSignatureRequestInput, CancellationQueued]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "queued": queued,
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
            operation=_bound_operation(connection, "cancel_incomplete_signature_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_incomplete_signature_request_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_remind_signature_request_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RemindSignatureRequestInput],
    reminded: dex.StepTarget[MutationResult[SignatureRequestStatus]],
    provider_rejected: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SignatureRequestStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SignatureRequestStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RemindSignatureRequestInput, SignatureRequestStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "reminded": reminded,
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
            operation=_bound_operation(connection, "remind_signature_request"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_remind_signature_request_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_update_signer_name_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSignerNameInput],
    updated: dex.StepTarget[MutationResult[UpdatedSignerName]],
    not_found: dex.StepTarget[MutationResult[UpdatedSignerName]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedSignerName]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedSignerName]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedSignerName]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedSignerName]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSignerNameInput, UpdatedSignerName]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_signer_name"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_signer_name_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_list_templates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTemplatesInput],
    listed: dex.StepTarget[QueryResult[TemplatesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TemplatesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TemplatesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TemplatesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TemplatesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTemplatesInput, TemplatesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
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
            operation=_bound_operation(connection, "list_templates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_templates_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_get_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TemplateIdentityInput],
    found: dex.StepTarget[QueryResult[TemplateMetadata]],
    not_found: dex.StepTarget[QueryResult[TemplateMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TemplateMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TemplateMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[TemplateMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TemplateMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, TemplateIdentityInput, TemplateMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_template_step, '__module__', 'dex_connectors.dropbox_sign.steps')

def new_delete_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TemplateIdentityInput],
    deleted: dex.StepTarget[MutationResult[DeletedTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TemplateIdentityInput, DeletedTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Dropbox Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Dropbox Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Dropbox Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_template_step, '__module__', 'dex_connectors.dropbox_sign.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
