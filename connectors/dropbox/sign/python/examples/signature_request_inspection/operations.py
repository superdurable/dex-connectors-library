# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable DropboxSign read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.dropbox_sign import (
    CancellationQueued,
    Connection,
    DeletedTemplate,
    GetSignatureRequestInput,
    ListSignatureRequestsInput,
    ListTemplatesInput,
    RemindSignatureRequestInput,
    SendSignatureRequestInput,
    SendSignatureRequestWithTemplateInput,
    SignatureRequestPage,
    SignatureRequestStatus,
    TemplateIdentityInput,
    TemplateMetadata,
    TemplatesPage,
    UpdatedSignerName,
    UpdateSignerNameInput,
    new_cancel_incomplete_signature_request_step,
    new_delete_template_step,
    new_get_template_step,
    new_list_signature_requests_step,
    new_list_templates_step,
    new_remind_signature_request_step,
    new_send_signature_request_step,
    new_send_signature_request_with_template_step,
    new_update_signer_name_step,
)

CONNECTION_NAME = "dropbox-sign"


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the listed result."
class _ListSignatureRequestsCompleted(dex.Step[QueryResult[SignatureRequestPage]]):
    def get_step_type(self) -> str:
        return "DropboxSignListSignatureRequestsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SignatureRequestPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSignatureRequestsFlow(dex.Flow[ListSignatureRequestsInput]):
    """List one page of Dropbox Sign signature requests."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSignatureRequestsCompleted()
        self._operation = new_list_signature_requests_step(
            step_type="DropboxSignListSignatureRequests",
            step_input_type=ListSignatureRequestsInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "List one page of Dropbox Sign signature requests.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignListSignatureRequestsPython"

    def get_steps(self) -> dex.StepList[ListSignatureRequestsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the sent result."
class _SendSignatureRequestCompleted(dex.Step[MutationResult[SignatureRequestStatus]]):
    def get_step_type(self) -> str:
        return "DropboxSignSendSignatureRequestCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[SignatureRequestStatus]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendSignatureRequestFlow(dex.Flow[SendSignatureRequestInput]):
    """Send public documents to the selected signers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendSignatureRequestCompleted()
        self._operation = new_send_signature_request_step(
            step_type="DropboxSignSendSignatureRequest",
            step_input_type=SendSignatureRequestInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Send public documents to the selected signers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignSendSignatureRequestPython"

    def get_steps(self) -> dex.StepList[SendSignatureRequestInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the sent result."
class _SendSignatureRequestWithTemplateCompleted(dex.Step[MutationResult[SignatureRequestStatus]]):
    def get_step_type(self) -> str:
        return "DropboxSignSendSignatureRequestWithTemplateCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[SignatureRequestStatus]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendSignatureRequestWithTemplateFlow(dex.Flow[SendSignatureRequestWithTemplateInput]):
    """Send a Dropbox Sign request using templates."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendSignatureRequestWithTemplateCompleted()
        self._operation = new_send_signature_request_with_template_step(
            step_type="DropboxSignSendSignatureRequestWithTemplate",
            step_input_type=SendSignatureRequestWithTemplateInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Send a Dropbox Sign request using templates.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignSendSignatureRequestWithTemplatePython"

    def get_steps(self) -> dex.StepList[SendSignatureRequestWithTemplateInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the queued result."
class _CancelIncompleteSignatureRequestCompleted(dex.Step[MutationResult[CancellationQueued]]):
    def get_step_type(self) -> str:
        return "DropboxSignCancelIncompleteSignatureRequestCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CancellationQueued]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelIncompleteSignatureRequestFlow(dex.Flow[GetSignatureRequestInput]):
    """Queue cancellation of an incomplete signature request."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelIncompleteSignatureRequestCompleted()
        self._operation = new_cancel_incomplete_signature_request_step(
            step_type="DropboxSignCancelIncompleteSignatureRequest",
            step_input_type=GetSignatureRequestInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Queue cancellation of an incomplete signature request.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            queued=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignCancelIncompleteSignatureRequestPython"

    def get_steps(self) -> dex.StepList[GetSignatureRequestInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the reminded result."
class _RemindSignatureRequestCompleted(dex.Step[MutationResult[SignatureRequestStatus]]):
    def get_step_type(self) -> str:
        return "DropboxSignRemindSignatureRequestCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[SignatureRequestStatus]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemindSignatureRequestFlow(dex.Flow[RemindSignatureRequestInput]):
    """Remind one signer about an open request."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemindSignatureRequestCompleted()
        self._operation = new_remind_signature_request_step(
            step_type="DropboxSignRemindSignatureRequest",
            step_input_type=RemindSignatureRequestInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Remind one signer about an open request.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            reminded=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignRemindSignatureRequestPython"

    def get_steps(self) -> dex.StepList[RemindSignatureRequestInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the updated result."
class _UpdateSignerNameCompleted(dex.Step[MutationResult[UpdatedSignerName]]):
    def get_step_type(self) -> str:
        return "DropboxSignUpdateSignerNameCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedSignerName]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSignerNameFlow(dex.Flow[UpdateSignerNameInput]):
    """Replace the display name of one signer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSignerNameCompleted()
        self._operation = new_update_signer_name_step(
            step_type="DropboxSignUpdateSignerName",
            step_input_type=UpdateSignerNameInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Replace the display name of one signer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignUpdateSignerNamePython"

    def get_steps(self) -> dex.StepList[UpdateSignerNameInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the listed result."
class _ListTemplatesCompleted(dex.Step[QueryResult[TemplatesPage]]):
    def get_step_type(self) -> str:
        return "DropboxSignListTemplatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TemplatesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTemplatesFlow(dex.Flow[ListTemplatesInput]):
    """List one page of Dropbox Sign templates."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTemplatesCompleted()
        self._operation = new_list_templates_step(
            step_type="DropboxSignListTemplates",
            step_input_type=ListTemplatesInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "List one page of Dropbox Sign templates.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignListTemplatesPython"

    def get_steps(self) -> dex.StepList[ListTemplatesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the found result."
class _GetTemplateCompleted(dex.Step[QueryResult[TemplateMetadata]]):
    def get_step_type(self) -> str:
        return "DropboxSignGetTemplateCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TemplateMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTemplateFlow(dex.Flow[TemplateIdentityInput]):
    """Read one template and its signer roles."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTemplateCompleted()
        self._operation = new_get_template_step(
            step_type="DropboxSignGetTemplate",
            step_input_type=TemplateIdentityInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Read one template and its signer roles.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignGetTemplatePython"

    def get_steps(self) -> dex.StepList[TemplateIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
# dex:explanation text:"Return the deleted result."
class _DeleteTemplateCompleted(dex.Step[MutationResult[DeletedTemplate]]):
    def get_step_type(self) -> str:
        return "DropboxSignDeleteTemplateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedTemplate]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTemplateFlow(dex.Flow[TemplateIdentityInput]):
    """Permanently delete one Dropbox Sign template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTemplateCompleted()
        self._operation = new_delete_template_step(
            step_type="DropboxSignDeleteTemplate",
            step_input_type=TemplateIdentityInput,
            annotations={
                "groupId": "dropbox-sign",
                "groupLabel": "Dropbox Sign",
                "explanation": "Permanently delete one Dropbox Sign template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DropboxSignDeleteTemplatePython"

    def get_steps(self) -> dex.StepList[TemplateIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
