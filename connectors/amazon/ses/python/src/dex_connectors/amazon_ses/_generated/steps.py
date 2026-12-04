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
from ..models import CreateCustomVerificationEmailTemplateInput, CreateEmailIdentityInput, CreateEmailTemplateInput, CreatedEmailIdentity, CustomVerificationEmailTemplate, CustomVerificationEmailTemplatePage, DeleteCustomVerificationEmailTemplateInput, DeleteEmailIdentityInput, DeleteEmailTemplateInput, DeletedEmailIdentity, DeletedEmailTemplate, EmailIdentityDetails, EmailIdentityPage, EmailTemplate, EmailTemplatePage, GetCustomVerificationEmailTemplateInput, GetEmailIdentityInput, GetEmailTemplateInput, ListCustomVerificationEmailTemplatesInput, ListEmailIdentitiesInput, ListEmailTemplatesInput, SendCustomVerificationEmailInput, SendEmailInput, SendTemplatedEmailInput, SentEmail, UpdateCustomVerificationEmailTemplateInput, UpdateEmailTemplateInput

StepInput = TypeVar("StepInput")

def new_create_email_identity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateEmailIdentityInput],
    created: dex.StepTarget[MutationResult[CreatedEmailIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedEmailIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedEmailIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedEmailIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedEmailIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateEmailIdentityInput, CreatedEmailIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_email_identity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_email_identity_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_get_email_identity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEmailIdentityInput],
    found: dex.StepTarget[QueryResult[EmailIdentityDetails]],
    missing: dex.StepTarget[QueryResult[EmailIdentityDetails]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EmailIdentityDetails]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailIdentityDetails]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailIdentityDetails]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailIdentityDetails]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEmailIdentityInput, EmailIdentityDetails]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_email_identity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_email_identity_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_list_email_identities_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEmailIdentitiesInput],
    page: dex.StepTarget[QueryResult[EmailIdentityPage]],
    provider_rejected: dex.StepTarget[QueryResult[EmailIdentityPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailIdentityPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailIdentityPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailIdentityPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEmailIdentitiesInput, EmailIdentityPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_email_identities"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_email_identities_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_delete_email_identity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteEmailIdentityInput],
    deleted: dex.StepTarget[MutationResult[DeletedEmailIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedEmailIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedEmailIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedEmailIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteEmailIdentityInput, DeletedEmailIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_email_identity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_email_identity_step, '__module__', 'dex_connectors.amazon_ses.steps')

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
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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

setattr(new_send_email_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_create_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateEmailTemplateInput],
    created: dex.StepTarget[MutationResult[EmailTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[EmailTemplate]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EmailTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateEmailTemplateInput, EmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_get_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEmailTemplateInput],
    found: dex.StepTarget[QueryResult[EmailTemplate]],
    missing: dex.StepTarget[QueryResult[EmailTemplate]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EmailTemplate]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailTemplate]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailTemplate]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEmailTemplateInput, EmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_list_email_templates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEmailTemplatesInput],
    page: dex.StepTarget[QueryResult[EmailTemplatePage]],
    provider_rejected: dex.StepTarget[QueryResult[EmailTemplatePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailTemplatePage]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailTemplatePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailTemplatePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEmailTemplatesInput, EmailTemplatePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_email_templates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_email_templates_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_update_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateEmailTemplateInput],
    updated: dex.StepTarget[MutationResult[EmailTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[EmailTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateEmailTemplateInput, EmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_delete_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteEmailTemplateInput],
    deleted: dex.StepTarget[MutationResult[DeletedEmailTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedEmailTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedEmailTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedEmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteEmailTemplateInput, DeletedEmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_send_templated_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendTemplatedEmailInput],
    sent: dex.StepTarget[MutationResult[SentEmail]],
    provider_rejected: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendTemplatedEmailInput, SentEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "send_templated_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_templated_email_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_create_custom_verification_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCustomVerificationEmailTemplateInput],
    created: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_custom_verification_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_custom_verification_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_get_custom_verification_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCustomVerificationEmailTemplateInput],
    found: dex.StepTarget[QueryResult[CustomVerificationEmailTemplate]],
    missing: dex.StepTarget[QueryResult[CustomVerificationEmailTemplate]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CustomVerificationEmailTemplate]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomVerificationEmailTemplate]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomVerificationEmailTemplate]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomVerificationEmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_custom_verification_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_custom_verification_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_list_custom_verification_email_templates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCustomVerificationEmailTemplatesInput],
    page: dex.StepTarget[QueryResult[CustomVerificationEmailTemplatePage]],
    provider_rejected: dex.StepTarget[QueryResult[CustomVerificationEmailTemplatePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomVerificationEmailTemplatePage]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomVerificationEmailTemplatePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomVerificationEmailTemplatePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCustomVerificationEmailTemplatesInput, CustomVerificationEmailTemplatePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_custom_verification_email_templates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_custom_verification_email_templates_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_update_custom_verification_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCustomVerificationEmailTemplateInput],
    updated: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomVerificationEmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_custom_verification_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_custom_verification_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_delete_custom_verification_email_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCustomVerificationEmailTemplateInput],
    deleted: dex.StepTarget[MutationResult[DeletedEmailTemplate]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedEmailTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedEmailTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedEmailTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCustomVerificationEmailTemplateInput, DeletedEmailTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_custom_verification_email_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_custom_verification_email_template_step, '__module__', 'dex_connectors.amazon_ses.steps')

def new_send_custom_verification_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendCustomVerificationEmailInput],
    sent: dex.StepTarget[MutationResult[SentEmail]],
    provider_rejected: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendCustomVerificationEmailInput, SentEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SES Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SES Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SES Step annotations must be strings")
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
            operation=_bound_operation(connection, "send_custom_verification_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_custom_verification_email_step, '__module__', 'dex_connectors.amazon_ses.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
