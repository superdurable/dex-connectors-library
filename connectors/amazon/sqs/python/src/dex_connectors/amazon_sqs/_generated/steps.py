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
from ..models import ChangeMessageVisibilityInput, ChangedMessageVisibility, CreateQueueInput, DeleteMessageInput, DeletedMessage, ListQueuesInput, QueueAttributes, QueueIdentity, QueueNameInput, QueuePage, QueueURLInput, ReceiveMessagesInput, ReceivedMessages, SendMessageInput, SentMessage, SetQueueAttributeInput

StepInput = TypeVar("StepInput")

def new_receive_messages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReceiveMessagesInput],
    received: dex.StepTarget[MutationResult[ReceivedMessages]],
    empty: dex.StepTarget[MutationResult[ReceivedMessages]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ReceivedMessages]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ReceivedMessages]] | None = None,
    defect: dex.StepTarget[MutationResult[ReceivedMessages]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ReceivedMessages]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ReceiveMessagesInput, ReceivedMessages]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "received": received,
    }
    if empty is not None:
        branches["empty"] = empty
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
            operation=_bound_operation(connection, "receive_messages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_receive_messages_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_delete_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteMessageInput],
    deleted: dex.StepTarget[MutationResult[DeletedMessage]],
    receipt_handle_invalid: dex.StepTarget[MutationResult[DeletedMessage]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteMessageInput, DeletedMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if receipt_handle_invalid is not None:
        branches["receiptHandleInvalid"] = receipt_handle_invalid
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_message_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_change_message_visibility_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ChangeMessageVisibilityInput],
    changed: dex.StepTarget[MutationResult[ChangedMessageVisibility]],
    receipt_handle_invalid: dex.StepTarget[MutationResult[ChangedMessageVisibility]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ChangedMessageVisibility]] | None = None,
    defect: dex.StepTarget[MutationResult[ChangedMessageVisibility]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChangedMessageVisibility]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ChangeMessageVisibilityInput, ChangedMessageVisibility]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "changed": changed,
    }
    if receipt_handle_invalid is not None:
        branches["receiptHandleInvalid"] = receipt_handle_invalid
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "change_message_visibility"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_change_message_visibility_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_send_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendMessageInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendMessageInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_message_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_list_queues_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListQueuesInput],
    page: dex.StepTarget[QueryResult[QueuePage]],
    provider_rejected: dex.StepTarget[QueryResult[QueuePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueuePage]] | None = None,
    defect: dex.StepTarget[QueryResult[QueuePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueuePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListQueuesInput, QueuePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "page": page,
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
            operation=_bound_operation(connection, "list_queues"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_queues_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_create_queue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateQueueInput],
    created: dex.StepTarget[MutationResult[QueueIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[QueueIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateQueueInput, QueueIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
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
            operation=_bound_operation(connection, "create_queue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_queue_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_get_queue_url_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], QueueNameInput],
    found: dex.StepTarget[QueryResult[QueueIdentity]],
    missing: dex.StepTarget[QueryResult[QueueIdentity]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[QueueIdentity]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueueIdentity]] | None = None,
    defect: dex.StepTarget[QueryResult[QueueIdentity]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueueIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, QueueNameInput, QueueIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_queue_url"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_queue_url_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_get_queue_attributes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], QueueURLInput],
    found: dex.StepTarget[QueryResult[QueueAttributes]],
    missing: dex.StepTarget[QueryResult[QueueAttributes]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[QueueAttributes]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueueAttributes]] | None = None,
    defect: dex.StepTarget[QueryResult[QueueAttributes]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueueAttributes]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, QueueURLInput, QueueAttributes]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_queue_attributes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_queue_attributes_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_set_queue_attribute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetQueueAttributeInput],
    updated: dex.StepTarget[MutationResult[QueueIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[QueueIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetQueueAttributeInput, QueueIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "set_queue_attribute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_queue_attribute_step, '__module__', 'dex_connectors.amazon_sqs.steps')

def new_delete_queue_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], QueueURLInput],
    deleted: dex.StepTarget[MutationResult[QueueIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[QueueIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[QueueIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, QueueURLInput, QueueIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SQS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SQS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SQS Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_queue"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_queue_step, '__module__', 'dex_connectors.amazon_sqs.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
