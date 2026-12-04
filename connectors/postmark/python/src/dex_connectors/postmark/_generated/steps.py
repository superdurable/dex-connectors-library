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
from ..models import ActivateBounceInput, Bounce, BouncePage, CreateSuppressionInput, CreateTemplateInput, DeleteSuppressionInput, DeleteTemplateInput, DeletedTemplate, GetBounceInput, GetInboundMessageDetailsInput, GetMessageDetailsInput, GetTemplateInput, InboundMessage, InboundMessageAction, InboundMessageActionInput, InboundMessagePage, ListBouncesInput, ListInboundMessagesInput, ListOutboundMessagesInput, ListSuppressionsInput, ListTemplatesInput, MessageDetails, MessagePage, SendEmailInput, SendEmailWithTemplateInput, SentEmail, SuppressionAction, SuppressionPage, Template, TemplatePage, UpdateTemplateInput

StepInput = TypeVar("StepInput")

def new_list_outbound_messages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListOutboundMessagesInput],
    listed: dex.StepTarget[QueryResult[MessagePage]],
    provider_rejected: dex.StepTarget[QueryResult[MessagePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MessagePage]] | None = None,
    defect: dex.StepTarget[QueryResult[MessagePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MessagePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListOutboundMessagesInput, MessagePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_outbound_messages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_outbound_messages_step, '__module__', 'dex_connectors.postmark.steps')

def new_get_message_details_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetMessageDetailsInput],
    found: dex.StepTarget[QueryResult[MessageDetails]],
    not_found: dex.StepTarget[QueryResult[MessageDetails]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[MessageDetails]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MessageDetails]] | None = None,
    defect: dex.StepTarget[QueryResult[MessageDetails]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MessageDetails]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetMessageDetailsInput, MessageDetails]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_message_details"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_message_details_step, '__module__', 'dex_connectors.postmark.steps')

def new_send_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendEmailInput],
    sent: dex.StepTarget[MutationResult[SentEmail]],
    provider_rejected: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendEmailInput, SentEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "send_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_email_step, '__module__', 'dex_connectors.postmark.steps')

def new_list_templates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTemplatesInput],
    listed: dex.StepTarget[QueryResult[TemplatePage]],
    provider_rejected: dex.StepTarget[QueryResult[TemplatePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TemplatePage]] | None = None,
    defect: dex.StepTarget[QueryResult[TemplatePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TemplatePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTemplatesInput, TemplatePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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

setattr(new_list_templates_step, '__module__', 'dex_connectors.postmark.steps')

def new_get_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTemplateInput],
    found: dex.StepTarget[QueryResult[Template]],
    provider_rejected: dex.StepTarget[QueryResult[Template]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Template]] | None = None,
    defect: dex.StepTarget[QueryResult[Template]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Template]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTemplateInput, Template]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_template_step, '__module__', 'dex_connectors.postmark.steps')

def new_create_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTemplateInput],
    created: dex.StepTarget[MutationResult[Template]],
    provider_rejected: dex.StepTarget[MutationResult[Template]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Template]] | None = None,
    defect: dex.StepTarget[MutationResult[Template]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Template]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTemplateInput, Template]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_template_step, '__module__', 'dex_connectors.postmark.steps')

def new_update_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTemplateInput],
    updated: dex.StepTarget[MutationResult[Template]],
    provider_rejected: dex.StepTarget[MutationResult[Template]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Template]] | None = None,
    defect: dex.StepTarget[MutationResult[Template]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Template]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTemplateInput, Template]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_template_step, '__module__', 'dex_connectors.postmark.steps')

def new_delete_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteTemplateInput],
    deleted: dex.StepTarget[MutationResult[DeletedTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteTemplateInput, DeletedTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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

setattr(new_delete_template_step, '__module__', 'dex_connectors.postmark.steps')

def new_list_bounces_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBouncesInput],
    listed: dex.StepTarget[QueryResult[BouncePage]],
    provider_rejected: dex.StepTarget[QueryResult[BouncePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BouncePage]] | None = None,
    defect: dex.StepTarget[QueryResult[BouncePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BouncePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBouncesInput, BouncePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_bounces"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_bounces_step, '__module__', 'dex_connectors.postmark.steps')

def new_get_bounce_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBounceInput],
    found: dex.StepTarget[QueryResult[Bounce]],
    provider_rejected: dex.StepTarget[QueryResult[Bounce]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Bounce]] | None = None,
    defect: dex.StepTarget[QueryResult[Bounce]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Bounce]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBounceInput, Bounce]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_bounce"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_bounce_step, '__module__', 'dex_connectors.postmark.steps')

def new_activate_bounce_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ActivateBounceInput],
    activated: dex.StepTarget[MutationResult[Bounce]],
    provider_rejected: dex.StepTarget[MutationResult[Bounce]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Bounce]] | None = None,
    defect: dex.StepTarget[MutationResult[Bounce]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Bounce]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ActivateBounceInput, Bounce]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "activated": activated,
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
            operation=_bound_operation(connection, "activate_bounce"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_activate_bounce_step, '__module__', 'dex_connectors.postmark.steps')

def new_list_suppressions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSuppressionsInput],
    listed: dex.StepTarget[QueryResult[SuppressionPage]],
    provider_rejected: dex.StepTarget[QueryResult[SuppressionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SuppressionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SuppressionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SuppressionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSuppressionsInput, SuppressionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_suppressions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_suppressions_step, '__module__', 'dex_connectors.postmark.steps')

def new_create_suppression_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSuppressionInput],
    suppressed: dex.StepTarget[MutationResult[SuppressionAction]],
    provider_rejected: dex.StepTarget[MutationResult[SuppressionAction]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SuppressionAction]] | None = None,
    defect: dex.StepTarget[MutationResult[SuppressionAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SuppressionAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSuppressionInput, SuppressionAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "suppressed": suppressed,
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
            operation=_bound_operation(connection, "create_suppression"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_suppression_step, '__module__', 'dex_connectors.postmark.steps')

def new_delete_suppression_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSuppressionInput],
    deleted: dex.StepTarget[MutationResult[SuppressionAction]],
    provider_rejected: dex.StepTarget[MutationResult[SuppressionAction]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SuppressionAction]] | None = None,
    defect: dex.StepTarget[MutationResult[SuppressionAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SuppressionAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSuppressionInput, SuppressionAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_suppression"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_suppression_step, '__module__', 'dex_connectors.postmark.steps')

def new_send_email_with_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendEmailWithTemplateInput],
    sent: dex.StepTarget[MutationResult[SentEmail]],
    provider_rejected: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendEmailWithTemplateInput, SentEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "send_email_with_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_email_with_template_step, '__module__', 'dex_connectors.postmark.steps')

def new_list_inbound_messages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInboundMessagesInput],
    listed: dex.StepTarget[QueryResult[InboundMessagePage]],
    provider_rejected: dex.StepTarget[QueryResult[InboundMessagePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboundMessagePage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboundMessagePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboundMessagePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInboundMessagesInput, InboundMessagePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_inbound_messages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_inbound_messages_step, '__module__', 'dex_connectors.postmark.steps')

def new_get_inbound_message_details_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInboundMessageDetailsInput],
    found: dex.StepTarget[QueryResult[InboundMessage]],
    not_found: dex.StepTarget[QueryResult[InboundMessage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboundMessage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboundMessage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboundMessage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboundMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInboundMessageDetailsInput, InboundMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_inbound_message_details"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_inbound_message_details_step, '__module__', 'dex_connectors.postmark.steps')

def new_bypass_inbound_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], InboundMessageActionInput],
    bypassed: dex.StepTarget[MutationResult[InboundMessageAction]],
    provider_rejected: dex.StepTarget[MutationResult[InboundMessageAction]] | None = None,
    uncertain: dex.StepTarget[MutationResult[InboundMessageAction]] | None = None,
    defect: dex.StepTarget[MutationResult[InboundMessageAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboundMessageAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, InboundMessageActionInput, InboundMessageAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "bypassed": bypassed,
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
            operation=_bound_operation(connection, "bypass_inbound_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_bypass_inbound_message_step, '__module__', 'dex_connectors.postmark.steps')

def new_retry_inbound_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], InboundMessageActionInput],
    retried: dex.StepTarget[MutationResult[InboundMessageAction]],
    provider_rejected: dex.StepTarget[MutationResult[InboundMessageAction]] | None = None,
    uncertain: dex.StepTarget[MutationResult[InboundMessageAction]] | None = None,
    defect: dex.StepTarget[MutationResult[InboundMessageAction]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboundMessageAction]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, InboundMessageActionInput, InboundMessageAction]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Postmark Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Postmark Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Postmark Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "retried": retried,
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
            operation=_bound_operation(connection, "retry_inbound_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_retry_inbound_message_step, '__module__', 'dex_connectors.postmark.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
