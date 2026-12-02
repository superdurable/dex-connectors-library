# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Postmark email, template, inbound activity, and suppression Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.postmark import (
    ActivateBounceInput,
    Bounce,
    BouncePage,
    Connection,
    CreateSuppressionInput,
    CreateTemplateInput,
    DeletedTemplate,
    DeleteSuppressionInput,
    DeleteTemplateInput,
    GetBounceInput,
    GetInboundMessageDetailsInput,
    GetTemplateInput,
    InboundMessage,
    InboundMessageAction,
    InboundMessageActionInput,
    InboundMessagePage,
    ListBouncesInput,
    ListInboundMessagesInput,
    ListSuppressionsInput,
    ListTemplatesInput,
    SendEmailInput,
    SendEmailWithTemplateInput,
    SentEmail,
    SuppressionAction,
    SuppressionPage,
    Template,
    TemplatePage,
    UpdateTemplateInput,
    new_activate_bounce_step,
    new_bypass_inbound_message_step,
    new_create_suppression_step,
    new_create_template_step,
    new_delete_suppression_step,
    new_delete_template_step,
    new_get_bounce_step,
    new_get_inbound_message_details_step,
    new_get_template_step,
    new_list_bounces_step,
    new_list_inbound_messages_step,
    new_list_suppressions_step,
    new_list_templates_step,
    new_retry_inbound_message_step,
    new_send_email_step,
    new_send_email_with_template_step,
    new_update_template_step,
)

CONNECTION_NAME = "postmark"


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the sent result."
class _SendEmailCompleted(dex.Step[MutationResult[SentEmail]]):
    def get_step_type(self) -> str:
        return "PostmarkSendEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendEmailFlow(dex.Flow[SendEmailInput]):
    """Send an email and check outbound activity before repeating."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendEmailCompleted()
        self._operation = new_send_email_step(
            step_type="PostmarkSendEmail",
            step_input_type=SendEmailInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "Send an email and check outbound activity before repeating.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkSendEmailPython"

    def get_steps(self) -> dex.StepList[SendEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the listed result."
class _ListTemplatesCompleted(dex.Step[QueryResult[TemplatePage]]):
    def get_step_type(self) -> str:
        return "PostmarkListTemplatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TemplatePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTemplatesFlow(dex.Flow[ListTemplatesInput]):
    """ListTemplates through the Postmark server-token Templates API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTemplatesCompleted()
        self._operation = new_list_templates_step(
            step_type="PostmarkListTemplates",
            step_input_type=ListTemplatesInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "ListTemplates through the Postmark server-token Templates API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkListTemplatesPython"

    def get_steps(self) -> dex.StepList[ListTemplatesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the found result."
class _GetTemplateCompleted(dex.Step[QueryResult[Template]]):
    def get_step_type(self) -> str:
        return "PostmarkGetTemplateCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Template]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTemplateFlow(dex.Flow[GetTemplateInput]):
    """GetTemplate through the Postmark server-token Templates API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTemplateCompleted()
        self._operation = new_get_template_step(
            step_type="PostmarkGetTemplate",
            step_input_type=GetTemplateInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "GetTemplate through the Postmark server-token Templates API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkGetTemplatePython"

    def get_steps(self) -> dex.StepList[GetTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the created result."
class _CreateTemplateCompleted(dex.Step[MutationResult[Template]]):
    def get_step_type(self) -> str:
        return "PostmarkCreateTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Template]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTemplateFlow(dex.Flow[CreateTemplateInput]):
    """CreateTemplate through the Postmark server-token Templates API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTemplateCompleted()
        self._operation = new_create_template_step(
            step_type="PostmarkCreateTemplate",
            step_input_type=CreateTemplateInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "CreateTemplate through the Postmark server-token Templates API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkCreateTemplatePython"

    def get_steps(self) -> dex.StepList[CreateTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the updated result."
class _UpdateTemplateCompleted(dex.Step[MutationResult[Template]]):
    def get_step_type(self) -> str:
        return "PostmarkUpdateTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Template]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTemplateFlow(dex.Flow[UpdateTemplateInput]):
    """UpdateTemplate through the Postmark server-token Templates API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTemplateCompleted()
        self._operation = new_update_template_step(
            step_type="PostmarkUpdateTemplate",
            step_input_type=UpdateTemplateInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "UpdateTemplate through the Postmark server-token Templates API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkUpdateTemplatePython"

    def get_steps(self) -> dex.StepList[UpdateTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the deleted result."
class _DeleteTemplateCompleted(dex.Step[MutationResult[DeletedTemplate]]):
    def get_step_type(self) -> str:
        return "PostmarkDeleteTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTemplateFlow(dex.Flow[DeleteTemplateInput]):
    """DeleteTemplate through the Postmark server-token Templates API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTemplateCompleted()
        self._operation = new_delete_template_step(
            step_type="PostmarkDeleteTemplate",
            step_input_type=DeleteTemplateInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "DeleteTemplate through the Postmark server-token Templates API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkDeleteTemplatePython"

    def get_steps(self) -> dex.StepList[DeleteTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the listed result."
class _ListBouncesCompleted(dex.Step[QueryResult[BouncePage]]):
    def get_step_type(self) -> str:
        return "PostmarkListBouncesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BouncePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBouncesFlow(dex.Flow[ListBouncesInput]):
    """ListBounces through the Postmark server-token Bounce API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListBouncesCompleted()
        self._operation = new_list_bounces_step(
            step_type="PostmarkListBounces",
            step_input_type=ListBouncesInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "ListBounces through the Postmark server-token Bounce API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkListBouncesPython"

    def get_steps(self) -> dex.StepList[ListBouncesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the found result."
class _GetBounceCompleted(dex.Step[QueryResult[Bounce]]):
    def get_step_type(self) -> str:
        return "PostmarkGetBounceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Bounce]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetBounceFlow(dex.Flow[GetBounceInput]):
    """GetBounce through the Postmark server-token Bounce API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetBounceCompleted()
        self._operation = new_get_bounce_step(
            step_type="PostmarkGetBounce",
            step_input_type=GetBounceInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "GetBounce through the Postmark server-token Bounce API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkGetBouncePython"

    def get_steps(self) -> dex.StepList[GetBounceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the activated result."
class _ActivateBounceCompleted(dex.Step[MutationResult[Bounce]]):
    def get_step_type(self) -> str:
        return "PostmarkActivateBounceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Bounce]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ActivateBounceFlow(dex.Flow[ActivateBounceInput]):
    """ActivateBounce through the Postmark server-token Bounce API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ActivateBounceCompleted()
        self._operation = new_activate_bounce_step(
            step_type="PostmarkActivateBounce",
            step_input_type=ActivateBounceInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "ActivateBounce through the Postmark server-token Bounce API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            activated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkActivateBouncePython"

    def get_steps(self) -> dex.StepList[ActivateBounceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the listed result."
class _ListSuppressionsCompleted(dex.Step[QueryResult[SuppressionPage]]):
    def get_step_type(self) -> str:
        return "PostmarkListSuppressionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SuppressionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSuppressionsFlow(dex.Flow[ListSuppressionsInput]):
    """ListSuppressions through the Postmark server-token Suppressions API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSuppressionsCompleted()
        self._operation = new_list_suppressions_step(
            step_type="PostmarkListSuppressions",
            step_input_type=ListSuppressionsInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "ListSuppressions through the Postmark server-token Suppressions API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkListSuppressionsPython"

    def get_steps(self) -> dex.StepList[ListSuppressionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the suppressed result."
class _CreateSuppressionCompleted(dex.Step[MutationResult[SuppressionAction]]):
    def get_step_type(self) -> str:
        return "PostmarkCreateSuppressionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SuppressionAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSuppressionFlow(dex.Flow[CreateSuppressionInput]):
    """CreateSuppression through the Postmark server-token Suppressions API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSuppressionCompleted()
        self._operation = new_create_suppression_step(
            step_type="PostmarkCreateSuppression",
            step_input_type=CreateSuppressionInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "CreateSuppression through the Postmark server-token Suppressions API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            suppressed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkCreateSuppressionPython"

    def get_steps(self) -> dex.StepList[CreateSuppressionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the deleted result."
class _DeleteSuppressionCompleted(dex.Step[MutationResult[SuppressionAction]]):
    def get_step_type(self) -> str:
        return "PostmarkDeleteSuppressionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SuppressionAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSuppressionFlow(dex.Flow[DeleteSuppressionInput]):
    """DeleteSuppression through the Postmark server-token Suppressions API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSuppressionCompleted()
        self._operation = new_delete_suppression_step(
            step_type="PostmarkDeleteSuppression",
            step_input_type=DeleteSuppressionInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "DeleteSuppression through the Postmark server-token Suppressions API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkDeleteSuppressionPython"

    def get_steps(self) -> dex.StepList[DeleteSuppressionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the sent result."
class _SendEmailWithTemplateCompleted(dex.Step[MutationResult[SentEmail]]):
    def get_step_type(self) -> str:
        return "PostmarkSendEmailWithTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentEmail]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendEmailWithTemplateFlow(dex.Flow[SendEmailWithTemplateInput]):
    """Send one transactional email using a Postmark template alias and model."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendEmailWithTemplateCompleted()
        self._operation = new_send_email_with_template_step(
            step_type="PostmarkSendEmailWithTemplate",
            step_input_type=SendEmailWithTemplateInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "Send one transactional email using a Postmark template alias and model.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkSendEmailWithTemplatePython"

    def get_steps(self) -> dex.StepList[SendEmailWithTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the listed result."
class _ListInboundMessagesCompleted(dex.Step[QueryResult[InboundMessagePage]]):
    def get_step_type(self) -> str:
        return "PostmarkListInboundMessagesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InboundMessagePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboundMessagesFlow(dex.Flow[ListInboundMessagesInput]):
    """ListInboundMessages through the Postmark server-token Messages API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInboundMessagesCompleted()
        self._operation = new_list_inbound_messages_step(
            step_type="PostmarkListInboundMessages",
            step_input_type=ListInboundMessagesInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "ListInboundMessages through the Postmark server-token Messages API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkListInboundMessagesPython"

    def get_steps(self) -> dex.StepList[ListInboundMessagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the found result."
class _GetInboundMessageDetailsCompleted(dex.Step[QueryResult[InboundMessage]]):
    def get_step_type(self) -> str:
        return "PostmarkGetInboundMessageDetailsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InboundMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInboundMessageDetailsFlow(dex.Flow[GetInboundMessageDetailsInput]):
    """GetInboundMessageDetails through the Postmark server-token Messages API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInboundMessageDetailsCompleted()
        self._operation = new_get_inbound_message_details_step(
            step_type="PostmarkGetInboundMessageDetails",
            step_input_type=GetInboundMessageDetailsInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "GetInboundMessageDetails through the Postmark server-token Messages API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkGetInboundMessageDetailsPython"

    def get_steps(self) -> dex.StepList[GetInboundMessageDetailsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the bypassed result."
class _BypassInboundMessageCompleted(dex.Step[MutationResult[InboundMessageAction]]):
    def get_step_type(self) -> str:
        return "PostmarkBypassInboundMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InboundMessageAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class BypassInboundMessageFlow(dex.Flow[InboundMessageActionInput]):
    """BypassInboundMessage through the Postmark server-token Messages API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _BypassInboundMessageCompleted()
        self._operation = new_bypass_inbound_message_step(
            step_type="PostmarkBypassInboundMessage",
            step_input_type=InboundMessageActionInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "BypassInboundMessage through the Postmark server-token Messages API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            bypassed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkBypassInboundMessagePython"

    def get_steps(self) -> dex.StepList[InboundMessageActionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:postmark group-label:"Postmark"
# dex:explanation text:"Return the retried result."
class _RetryInboundMessageCompleted(dex.Step[MutationResult[InboundMessageAction]]):
    def get_step_type(self) -> str:
        return "PostmarkRetryInboundMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InboundMessageAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RetryInboundMessageFlow(dex.Flow[InboundMessageActionInput]):
    """RetryInboundMessage through the Postmark server-token Messages API."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RetryInboundMessageCompleted()
        self._operation = new_retry_inbound_message_step(
            step_type="PostmarkRetryInboundMessage",
            step_input_type=InboundMessageActionInput,
            annotations={
                "groupId": "postmark",
                "groupLabel": "Postmark",
                "explanation": "RetryInboundMessage through the Postmark server-token Messages API.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            retried=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PostmarkRetryInboundMessagePython"

    def get_steps(self) -> dex.StepList[InboundMessageActionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
