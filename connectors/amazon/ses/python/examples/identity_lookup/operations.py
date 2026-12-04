# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Amazon SES identity, template, and email Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amazon_ses import (
    Connection,
    CreateCustomVerificationEmailTemplateInput,
    CreatedEmailIdentity,
    CreateEmailIdentityInput,
    CreateEmailTemplateInput,
    CustomVerificationEmailTemplate,
    CustomVerificationEmailTemplatePage,
    DeleteCustomVerificationEmailTemplateInput,
    DeletedEmailIdentity,
    DeletedEmailTemplate,
    DeleteEmailIdentityInput,
    DeleteEmailTemplateInput,
    EmailIdentityPage,
    EmailTemplate,
    EmailTemplatePage,
    GetCustomVerificationEmailTemplateInput,
    GetEmailTemplateInput,
    ListCustomVerificationEmailTemplatesInput,
    ListEmailIdentitiesInput,
    ListEmailTemplatesInput,
    SendCustomVerificationEmailInput,
    SendEmailInput,
    SendTemplatedEmailInput,
    SentEmail,
    UpdateCustomVerificationEmailTemplateInput,
    UpdateEmailTemplateInput,
    new_create_custom_verification_email_template_step,
    new_create_email_identity_step,
    new_create_email_template_step,
    new_delete_custom_verification_email_template_step,
    new_delete_email_identity_step,
    new_delete_email_template_step,
    new_get_custom_verification_email_template_step,
    new_get_email_template_step,
    new_list_custom_verification_email_templates_step,
    new_list_email_identities_step,
    new_list_email_templates_step,
    new_send_custom_verification_email_step,
    new_send_email_step,
    new_send_templated_email_step,
    new_update_custom_verification_email_template_step,
    new_update_email_template_step,
)

CONNECTION_NAME = "amazon-ses"


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the created result."
class _CreateEmailIdentityCompleted(dex.Step[MutationResult[CreatedEmailIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSESCreateEmailIdentityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedEmailIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateEmailIdentityFlow(dex.Flow[CreateEmailIdentityInput]):
    """Create an email identity and return its verification state."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateEmailIdentityCompleted()
        self._operation = new_create_email_identity_step(
            step_type="AmazonSESCreateEmailIdentity",
            step_input_type=CreateEmailIdentityInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Create an email identity and return its verification state.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESCreateEmailIdentityPython"

    def get_steps(self) -> dex.StepList[CreateEmailIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the page result."
class _ListEmailIdentitiesCompleted(dex.Step[QueryResult[EmailIdentityPage]]):
    def get_step_type(self) -> str:
        return "AmazonSESListEmailIdentitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[EmailIdentityPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListEmailIdentitiesFlow(dex.Flow[ListEmailIdentitiesInput]):
    """List one page of regional email identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListEmailIdentitiesCompleted()
        self._operation = new_list_email_identities_step(
            step_type="AmazonSESListEmailIdentities",
            step_input_type=ListEmailIdentitiesInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "List one page of regional email identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            page=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESListEmailIdentitiesPython"

    def get_steps(self) -> dex.StepList[ListEmailIdentitiesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the deleted result."
class _DeleteEmailIdentityCompleted(dex.Step[MutationResult[DeletedEmailIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSESDeleteEmailIdentityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedEmailIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteEmailIdentityFlow(dex.Flow[DeleteEmailIdentityInput]):
    """Delete one regional email identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteEmailIdentityCompleted()
        self._operation = new_delete_email_identity_step(
            step_type="AmazonSESDeleteEmailIdentity",
            step_input_type=DeleteEmailIdentityInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Delete one regional email identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESDeleteEmailIdentityPython"

    def get_steps(self) -> dex.StepList[DeleteEmailIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the sent result."
class _SendEmailCompleted(dex.Step[MutationResult[SentEmail]]):
    def get_step_type(self) -> str:
        return "AmazonSESSendEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendEmailFlow(dex.Flow[SendEmailInput]):
    """Send one text email with bounded dispatch."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendEmailCompleted()
        self._operation = new_send_email_step(
            step_type="AmazonSESSendEmail",
            step_input_type=SendEmailInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Send one text email with bounded dispatch.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESSendEmailPython"

    def get_steps(self) -> dex.StepList[SendEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the created result."
class _CreateEmailTemplateCompleted(dex.Step[MutationResult[EmailTemplate]]):
    def get_step_type(self) -> str:
        return "AmazonSESCreateEmailTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateEmailTemplateFlow(dex.Flow[CreateEmailTemplateInput]):
    """Create a named email template with bounded dispatch."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateEmailTemplateCompleted()
        self._operation = new_create_email_template_step(
            step_type="AmazonSESCreateEmailTemplate",
            step_input_type=CreateEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Create a named email template with bounded dispatch.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESCreateEmailTemplatePython"

    def get_steps(self) -> dex.StepList[CreateEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the found result."
class _GetEmailTemplateCompleted(dex.Step[QueryResult[EmailTemplate]]):
    def get_step_type(self) -> str:
        return "AmazonSESGetEmailTemplateCompleted"

    def execute(self, context: dex.Context, input: QueryResult[EmailTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetEmailTemplateFlow(dex.Flow[GetEmailTemplateInput]):
    """Read one named email template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetEmailTemplateCompleted()
        self._operation = new_get_email_template_step(
            step_type="AmazonSESGetEmailTemplate",
            step_input_type=GetEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Read one named email template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESGetEmailTemplatePython"

    def get_steps(self) -> dex.StepList[GetEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the page result."
class _ListEmailTemplatesCompleted(dex.Step[QueryResult[EmailTemplatePage]]):
    def get_step_type(self) -> str:
        return "AmazonSESListEmailTemplatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[EmailTemplatePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListEmailTemplatesFlow(dex.Flow[ListEmailTemplatesInput]):
    """List one page of email template metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListEmailTemplatesCompleted()
        self._operation = new_list_email_templates_step(
            step_type="AmazonSESListEmailTemplates",
            step_input_type=ListEmailTemplatesInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "List one page of email template metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            page=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESListEmailTemplatesPython"

    def get_steps(self) -> dex.StepList[ListEmailTemplatesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the updated result."
class _UpdateEmailTemplateCompleted(dex.Step[MutationResult[EmailTemplate]]):
    def get_step_type(self) -> str:
        return "AmazonSESUpdateEmailTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateEmailTemplateFlow(dex.Flow[UpdateEmailTemplateInput]):
    """Replace the content of an email template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateEmailTemplateCompleted()
        self._operation = new_update_email_template_step(
            step_type="AmazonSESUpdateEmailTemplate",
            step_input_type=UpdateEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Replace the content of an email template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESUpdateEmailTemplatePython"

    def get_steps(self) -> dex.StepList[UpdateEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the deleted result."
class _DeleteEmailTemplateCompleted(dex.Step[MutationResult[DeletedEmailTemplate]]):
    def get_step_type(self) -> str:
        return "AmazonSESDeleteEmailTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedEmailTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteEmailTemplateFlow(dex.Flow[DeleteEmailTemplateInput]):
    """Delete one named email template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteEmailTemplateCompleted()
        self._operation = new_delete_email_template_step(
            step_type="AmazonSESDeleteEmailTemplate",
            step_input_type=DeleteEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Delete one named email template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESDeleteEmailTemplatePython"

    def get_steps(self) -> dex.StepList[DeleteEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the sent result."
class _SendTemplatedEmailCompleted(dex.Step[MutationResult[SentEmail]]):
    def get_step_type(self) -> str:
        return "AmazonSESSendTemplatedEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendTemplatedEmailFlow(dex.Flow[SendTemplatedEmailInput]):
    """Send one templated email with bounded dispatch."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendTemplatedEmailCompleted()
        self._operation = new_send_templated_email_step(
            step_type="AmazonSESSendTemplatedEmail",
            step_input_type=SendTemplatedEmailInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Send one templated email with bounded dispatch.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESSendTemplatedEmailPython"

    def get_steps(self) -> dex.StepList[SendTemplatedEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the created result."
class _CreateCustomVerificationEmailTemplateCompleted(
    dex.Step[MutationResult[CustomVerificationEmailTemplate]]
):
    def get_step_type(self) -> str:
        return "AmazonSESCreateCustomVerificationEmailTemplateCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[CustomVerificationEmailTemplate]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomVerificationEmailTemplateFlow(dex.Flow[CreateCustomVerificationEmailTemplateInput]):
    """Create a named custom verification template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomVerificationEmailTemplateCompleted()
        self._operation = new_create_custom_verification_email_template_step(
            step_type="AmazonSESCreateCustomVerificationEmailTemplate",
            step_input_type=CreateCustomVerificationEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Create a named custom verification template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESCreateCustomVerificationEmailTemplatePython"

    def get_steps(self) -> dex.StepList[CreateCustomVerificationEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the found result."
class _GetCustomVerificationEmailTemplateCompleted(dex.Step[QueryResult[CustomVerificationEmailTemplate]]):
    def get_step_type(self) -> str:
        return "AmazonSESGetCustomVerificationEmailTemplateCompleted"

    def execute(
        self, context: dex.Context, input: QueryResult[CustomVerificationEmailTemplate]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCustomVerificationEmailTemplateFlow(dex.Flow[GetCustomVerificationEmailTemplateInput]):
    """Read one named custom verification template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCustomVerificationEmailTemplateCompleted()
        self._operation = new_get_custom_verification_email_template_step(
            step_type="AmazonSESGetCustomVerificationEmailTemplate",
            step_input_type=GetCustomVerificationEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Read one named custom verification template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESGetCustomVerificationEmailTemplatePython"

    def get_steps(self) -> dex.StepList[GetCustomVerificationEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the page result."
class _ListCustomVerificationEmailTemplatesCompleted(
    dex.Step[QueryResult[CustomVerificationEmailTemplatePage]]
):
    def get_step_type(self) -> str:
        return "AmazonSESListCustomVerificationEmailTemplatesCompleted"

    def execute(
        self, context: dex.Context, input: QueryResult[CustomVerificationEmailTemplatePage]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomVerificationEmailTemplatesFlow(dex.Flow[ListCustomVerificationEmailTemplatesInput]):
    """List one page of custom verification template summaries."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomVerificationEmailTemplatesCompleted()
        self._operation = new_list_custom_verification_email_templates_step(
            step_type="AmazonSESListCustomVerificationEmailTemplates",
            step_input_type=ListCustomVerificationEmailTemplatesInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "List one page of custom verification template summaries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            page=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESListCustomVerificationEmailTemplatesPython"

    def get_steps(self) -> dex.StepList[ListCustomVerificationEmailTemplatesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the updated result."
class _UpdateCustomVerificationEmailTemplateCompleted(
    dex.Step[MutationResult[CustomVerificationEmailTemplate]]
):
    def get_step_type(self) -> str:
        return "AmazonSESUpdateCustomVerificationEmailTemplateCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[CustomVerificationEmailTemplate]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomVerificationEmailTemplateFlow(dex.Flow[UpdateCustomVerificationEmailTemplateInput]):
    """Replace a named custom verification template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomVerificationEmailTemplateCompleted()
        self._operation = new_update_custom_verification_email_template_step(
            step_type="AmazonSESUpdateCustomVerificationEmailTemplate",
            step_input_type=UpdateCustomVerificationEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Replace a named custom verification template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESUpdateCustomVerificationEmailTemplatePython"

    def get_steps(self) -> dex.StepList[UpdateCustomVerificationEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the deleted result."
class _DeleteCustomVerificationEmailTemplateCompleted(dex.Step[MutationResult[DeletedEmailTemplate]]):
    def get_step_type(self) -> str:
        return "AmazonSESDeleteCustomVerificationEmailTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedEmailTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomVerificationEmailTemplateFlow(dex.Flow[DeleteCustomVerificationEmailTemplateInput]):
    """Delete one named custom verification template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomVerificationEmailTemplateCompleted()
        self._operation = new_delete_custom_verification_email_template_step(
            step_type="AmazonSESDeleteCustomVerificationEmailTemplate",
            step_input_type=DeleteCustomVerificationEmailTemplateInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Delete one named custom verification template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESDeleteCustomVerificationEmailTemplatePython"

    def get_steps(self) -> dex.StepList[DeleteCustomVerificationEmailTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-ses group-label:"Amazon SES"
# dex:explanation text:"Return the sent result."
class _SendCustomVerificationEmailCompleted(dex.Step[MutationResult[SentEmail]]):
    def get_step_type(self) -> str:
        return "AmazonSESSendCustomVerificationEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendCustomVerificationEmailFlow(dex.Flow[SendCustomVerificationEmailInput]):
    """Send a custom verification email with bounded dispatch."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendCustomVerificationEmailCompleted()
        self._operation = new_send_custom_verification_email_step(
            step_type="AmazonSESSendCustomVerificationEmail",
            step_input_type=SendCustomVerificationEmailInput,
            annotations={
                "groupId": "amazon-ses",
                "groupLabel": "Amazon SES",
                "explanation": "Send a custom verification email with bounded dispatch.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSESSendCustomVerificationEmailPython"

    def get_steps(self) -> dex.StepList[SendCustomVerificationEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
