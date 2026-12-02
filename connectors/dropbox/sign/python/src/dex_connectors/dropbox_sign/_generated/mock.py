# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancellationQueued, DeletedTemplate, GetSignatureRequestInput, ListSignatureRequestsInput, ListTemplatesInput, RemindSignatureRequestInput, SendSignatureRequestInput, SendSignatureRequestWithTemplateInput, SignatureRequestPage, SignatureRequestSigner, SignatureRequestStatus, TemplateIdentityInput, TemplateMetadata, TemplatesPage, UpdateSignerNameInput, UpdatedSignerName
from .definitions import CONNECTOR_ID, CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION, DEFECT, DELETED, DELETE_TEMPLATE_DEFINITION, FOUND, GET_SIGNATURE_REQUEST_DEFINITION, GET_TEMPLATE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_SIGNATURE_REQUESTS_DEFINITION, LIST_TEMPLATES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, QUEUED, REMINDED, REMIND_SIGNATURE_REQUEST_DEFINITION, SEND_SIGNATURE_REQUEST_DEFINITION, SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_SIGNER_NAME_DEFINITION

def get_signature_request_found(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_signature_request_found, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_signature_request_not_found(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_signature_request_not_found, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_signature_request_provider_rejected(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_signature_request_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_signature_request_invalid_response(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_signature_request_invalid_response, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_signature_request_defect(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_signature_request_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_signature_request_retry(failure: Failure, after_seconds: float = 0) -> Case[SignatureRequestStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_signature_request_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_signature_request_found_default() -> Case[SignatureRequestStatus]:
    return Case.branch_result(FOUND, SignatureRequestStatus(id='fa5c8a0b0f492d768749333ad6fcc214c111e967', title='Example agreement', is_complete=True, is_declined=False, has_error=False))

setattr(get_signature_request_found_default, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_signature_requests_listed(value: SignatureRequestPage, failure: Failure | None = None) -> Case[SignatureRequestPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_signature_requests_listed, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_signature_requests_provider_rejected(value: SignatureRequestPage, failure: Failure | None = None) -> Case[SignatureRequestPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_signature_requests_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_signature_requests_invalid_response(value: SignatureRequestPage, failure: Failure | None = None) -> Case[SignatureRequestPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_signature_requests_invalid_response, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_signature_requests_defect(value: SignatureRequestPage, failure: Failure | None = None) -> Case[SignatureRequestPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_signature_requests_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_signature_requests_retry(failure: Failure, after_seconds: float = 0) -> Case[SignatureRequestPage]:
    return Case.retry(failure, after_seconds)

setattr(list_signature_requests_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_signature_requests_listed_default() -> Case[SignatureRequestPage]:
    return Case.branch_result(LISTED, SignatureRequestPage(requests=(SignatureRequestStatus(id='fa5c8a0b0f492d768749333ad6fcc214c111e967', title='Example agreement', is_complete=False, is_declined=False, has_error=False),), page=1, total_pages=1))

setattr(list_signature_requests_listed_default, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_sent(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(SENT, value, failure)

setattr(send_signature_request_sent, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_provider_rejected(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_signature_request_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_defect(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_signature_request_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_uncertain(value: SignatureRequestStatus, failure: Failure) -> Case[SignatureRequestStatus]:
    return Case.uncertain(value, failure)

setattr(send_signature_request_uncertain, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_retry(failure: Failure, after_seconds: float = 0) -> Case[SignatureRequestStatus]:
    return Case.retry(failure, after_seconds)

setattr(send_signature_request_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_sent_document() -> Case[SignatureRequestStatus]:
    return Case.branch_result(SENT, SignatureRequestStatus(id='fa5c8a0b0f492d768749333ad6fcc214c111e967', title='Example agreement', is_complete=False, is_declined=False, has_error=False))

setattr(send_signature_request_sent_document, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_with_template_sent(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(SENT, value, failure)

setattr(send_signature_request_with_template_sent, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_with_template_provider_rejected(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_signature_request_with_template_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_with_template_defect(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_signature_request_with_template_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_with_template_uncertain(value: SignatureRequestStatus, failure: Failure) -> Case[SignatureRequestStatus]:
    return Case.uncertain(value, failure)

setattr(send_signature_request_with_template_uncertain, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_with_template_retry(failure: Failure, after_seconds: float = 0) -> Case[SignatureRequestStatus]:
    return Case.retry(failure, after_seconds)

setattr(send_signature_request_with_template_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def send_signature_request_with_template_sent_template() -> Case[SignatureRequestStatus]:
    return Case.branch_result(SENT, SignatureRequestStatus(id='fa5c8a0b0f492d768749333ad6fcc214c111e967', title='Example agreement', is_complete=False, is_declined=False, has_error=False))

setattr(send_signature_request_with_template_sent_template, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def cancel_incomplete_signature_request_queued(value: CancellationQueued, failure: Failure | None = None) -> Case[CancellationQueued]:
    return Case.branch_result(QUEUED, value, failure)

setattr(cancel_incomplete_signature_request_queued, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def cancel_incomplete_signature_request_not_found(value: CancellationQueued, failure: Failure | None = None) -> Case[CancellationQueued]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_incomplete_signature_request_not_found, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def cancel_incomplete_signature_request_provider_rejected(value: CancellationQueued, failure: Failure | None = None) -> Case[CancellationQueued]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_incomplete_signature_request_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def cancel_incomplete_signature_request_defect(value: CancellationQueued, failure: Failure | None = None) -> Case[CancellationQueued]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_incomplete_signature_request_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def cancel_incomplete_signature_request_retry(failure: Failure, after_seconds: float = 0) -> Case[CancellationQueued]:
    return Case.retry(failure, after_seconds)

setattr(cancel_incomplete_signature_request_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def cancel_incomplete_signature_request_cancellation_queued() -> Case[CancellationQueued]:
    return Case.branch_result(QUEUED, CancellationQueued(signature_request_id='fa5c8a0b0f492d768749333ad6fcc214c111e967', queued=True))

setattr(cancel_incomplete_signature_request_cancellation_queued, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def remind_signature_request_reminded(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(REMINDED, value, failure)

setattr(remind_signature_request_reminded, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def remind_signature_request_provider_rejected(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remind_signature_request_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def remind_signature_request_defect(value: SignatureRequestStatus, failure: Failure | None = None) -> Case[SignatureRequestStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remind_signature_request_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def remind_signature_request_uncertain(value: SignatureRequestStatus, failure: Failure) -> Case[SignatureRequestStatus]:
    return Case.uncertain(value, failure)

setattr(remind_signature_request_uncertain, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def remind_signature_request_retry(failure: Failure, after_seconds: float = 0) -> Case[SignatureRequestStatus]:
    return Case.retry(failure, after_seconds)

setattr(remind_signature_request_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def remind_signature_request_reminder_sent() -> Case[SignatureRequestStatus]:
    return Case.branch_result(REMINDED, SignatureRequestStatus(id='fa5c8a0b0f492d768749333ad6fcc214c111e967', title='Example agreement', is_complete=False, is_declined=False, has_error=False))

setattr(remind_signature_request_reminder_sent, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_updated(value: UpdatedSignerName, failure: Failure | None = None) -> Case[UpdatedSignerName]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_signer_name_updated, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_not_found(value: UpdatedSignerName, failure: Failure | None = None) -> Case[UpdatedSignerName]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_signer_name_not_found, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_provider_rejected(value: UpdatedSignerName, failure: Failure | None = None) -> Case[UpdatedSignerName]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_signer_name_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_invalid_response(value: UpdatedSignerName, failure: Failure | None = None) -> Case[UpdatedSignerName]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_signer_name_invalid_response, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_defect(value: UpdatedSignerName, failure: Failure | None = None) -> Case[UpdatedSignerName]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_signer_name_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedSignerName]:
    return Case.retry(failure, after_seconds)

setattr(update_signer_name_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def update_signer_name_updated_default() -> Case[UpdatedSignerName]:
    return Case.branch_result(UPDATED, UpdatedSignerName(signature_request_id='fa5c8a0b0f492d768749333ad6fcc214c111e967', updated=True))

setattr(update_signer_name_updated_default, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_templates_listed(value: TemplatesPage, failure: Failure | None = None) -> Case[TemplatesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_templates_listed, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_templates_provider_rejected(value: TemplatesPage, failure: Failure | None = None) -> Case[TemplatesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_templates_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_templates_invalid_response(value: TemplatesPage, failure: Failure | None = None) -> Case[TemplatesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_templates_invalid_response, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_templates_defect(value: TemplatesPage, failure: Failure | None = None) -> Case[TemplatesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_templates_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplatesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_templates_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def list_templates_template_page() -> Case[TemplatesPage]:
    return Case.branch_result(LISTED, TemplatesPage(templates=(TemplateMetadata(id='template-1', title='Example agreement', signer_roles=('Client',)),), page=1, total_pages=1))

setattr(list_templates_template_page, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_found(value: TemplateMetadata, failure: Failure | None = None) -> Case[TemplateMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_template_found, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_not_found(value: TemplateMetadata, failure: Failure | None = None) -> Case[TemplateMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_template_not_found, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_provider_rejected(value: TemplateMetadata, failure: Failure | None = None) -> Case[TemplateMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_template_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_invalid_response(value: TemplateMetadata, failure: Failure | None = None) -> Case[TemplateMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_template_invalid_response, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_defect(value: TemplateMetadata, failure: Failure | None = None) -> Case[TemplateMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_template_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplateMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_template_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def get_template_sample_template() -> Case[TemplateMetadata]:
    return Case.branch_result(FOUND, TemplateMetadata(id='template-1', title='Example agreement', signer_roles=('Client',)))

setattr(get_template_sample_template, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def delete_template_deleted(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_template_deleted, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def delete_template_provider_rejected(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_template_provider_rejected, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def delete_template_defect(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_template_defect, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def delete_template_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTemplate]:
    return Case.retry(failure, after_seconds)

setattr(delete_template_retry, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

def delete_template_sample_deleted() -> Case[DeletedTemplate]:
    return Case.branch_result(DELETED, DeletedTemplate(template_id='template-1', deleted=True))

setattr(delete_template_sample_deleted, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")


class Mock:

    def __init__(self, connection_name: str = "dropbox-sign") -> None:
        self.get_signature_request_script: Query[GetSignatureRequestInput, SignatureRequestStatus] = Query(GET_SIGNATURE_REQUEST_DEFINITION)
        self.get_signature_request_script.default(get_signature_request_found_default())
        self.list_signature_requests_script: Query[ListSignatureRequestsInput, SignatureRequestPage] = Query(LIST_SIGNATURE_REQUESTS_DEFINITION)
        self.list_signature_requests_script.default(list_signature_requests_listed_default())
        self.send_signature_request_script: Mutation[SendSignatureRequestInput, SignatureRequestStatus] = Mutation(SEND_SIGNATURE_REQUEST_DEFINITION)
        self.send_signature_request_script.default(send_signature_request_sent_document())
        self.send_signature_request_with_template_script: Mutation[SendSignatureRequestWithTemplateInput, SignatureRequestStatus] = Mutation(SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION)
        self.send_signature_request_with_template_script.default(send_signature_request_with_template_sent_template())
        self.cancel_incomplete_signature_request_script: Mutation[GetSignatureRequestInput, CancellationQueued] = Mutation(CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION)
        self.cancel_incomplete_signature_request_script.default(cancel_incomplete_signature_request_cancellation_queued())
        self.remind_signature_request_script: Mutation[RemindSignatureRequestInput, SignatureRequestStatus] = Mutation(REMIND_SIGNATURE_REQUEST_DEFINITION)
        self.remind_signature_request_script.default(remind_signature_request_reminder_sent())
        self.update_signer_name_script: Mutation[UpdateSignerNameInput, UpdatedSignerName] = Mutation(UPDATE_SIGNER_NAME_DEFINITION)
        self.update_signer_name_script.default(update_signer_name_updated_default())
        self.list_templates_script: Query[ListTemplatesInput, TemplatesPage] = Query(LIST_TEMPLATES_DEFINITION)
        self.list_templates_script.default(list_templates_template_page())
        self.get_template_script: Query[TemplateIdentityInput, TemplateMetadata] = Query(GET_TEMPLATE_DEFINITION)
        self.get_template_script.default(get_template_sample_template())
        self.delete_template_script: Mutation[TemplateIdentityInput, DeletedTemplate] = Mutation(DELETE_TEMPLATE_DEFINITION)
        self.delete_template_script.default(delete_template_sample_deleted())
        self._connection = new_connection_with_operations(
            get_signature_request=self.get_signature_request_script,
            list_signature_requests=self.list_signature_requests_script,
            send_signature_request=self.send_signature_request_script,
            send_signature_request_with_template=self.send_signature_request_with_template_script,
            cancel_incomplete_signature_request=self.cancel_incomplete_signature_request_script,
            remind_signature_request=self.remind_signature_request_script,
            update_signer_name=self.update_signer_name_script,
            list_templates=self.list_templates_script,
            get_template=self.get_template_script,
            delete_template=self.delete_template_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.dropbox_sign.dropboxsignmock")

__all__ = [
    "Mock",
    "get_signature_request_found",
    "get_signature_request_not_found",
    "get_signature_request_provider_rejected",
    "get_signature_request_invalid_response",
    "get_signature_request_defect",
    "get_signature_request_retry",
    "get_signature_request_found_default",
    "list_signature_requests_listed",
    "list_signature_requests_provider_rejected",
    "list_signature_requests_invalid_response",
    "list_signature_requests_defect",
    "list_signature_requests_retry",
    "list_signature_requests_listed_default",
    "send_signature_request_sent",
    "send_signature_request_provider_rejected",
    "send_signature_request_defect",
    "send_signature_request_uncertain",
    "send_signature_request_retry",
    "send_signature_request_sent_document",
    "send_signature_request_with_template_sent",
    "send_signature_request_with_template_provider_rejected",
    "send_signature_request_with_template_defect",
    "send_signature_request_with_template_uncertain",
    "send_signature_request_with_template_retry",
    "send_signature_request_with_template_sent_template",
    "cancel_incomplete_signature_request_queued",
    "cancel_incomplete_signature_request_not_found",
    "cancel_incomplete_signature_request_provider_rejected",
    "cancel_incomplete_signature_request_defect",
    "cancel_incomplete_signature_request_retry",
    "cancel_incomplete_signature_request_cancellation_queued",
    "remind_signature_request_reminded",
    "remind_signature_request_provider_rejected",
    "remind_signature_request_defect",
    "remind_signature_request_uncertain",
    "remind_signature_request_retry",
    "remind_signature_request_reminder_sent",
    "update_signer_name_updated",
    "update_signer_name_not_found",
    "update_signer_name_provider_rejected",
    "update_signer_name_invalid_response",
    "update_signer_name_defect",
    "update_signer_name_retry",
    "update_signer_name_updated_default",
    "list_templates_listed",
    "list_templates_provider_rejected",
    "list_templates_invalid_response",
    "list_templates_defect",
    "list_templates_retry",
    "list_templates_template_page",
    "get_template_found",
    "get_template_not_found",
    "get_template_provider_rejected",
    "get_template_invalid_response",
    "get_template_defect",
    "get_template_retry",
    "get_template_sample_template",
    "delete_template_deleted",
    "delete_template_provider_rejected",
    "delete_template_defect",
    "delete_template_retry",
    "delete_template_sample_deleted",
]
