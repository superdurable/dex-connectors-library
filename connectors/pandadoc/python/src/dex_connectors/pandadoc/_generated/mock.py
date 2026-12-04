# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateDocumentInput, DeleteDocumentInput, DocumentAction, DocumentPage, DocumentRecipient, DocumentStatus, GetDocumentInput, ListDocumentsInput, SendDocumentInput, UpdateDocumentInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_DOCUMENT_DEFINITION, DEFECT, DELETED, DELETE_DOCUMENT_DEFINITION, FOUND, GET_DOCUMENT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DOCUMENTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEND_DOCUMENT_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_DOCUMENT_DEFINITION

def get_document_found(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_document_found, '__module__', "dex_connectors.pandadoc.pandadocmock")

def get_document_not_found(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_document_not_found, '__module__', "dex_connectors.pandadoc.pandadocmock")

def get_document_provider_rejected(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_document_provider_rejected, '__module__', "dex_connectors.pandadoc.pandadocmock")

def get_document_invalid_response(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_document_invalid_response, '__module__', "dex_connectors.pandadoc.pandadocmock")

def get_document_defect(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_document_defect, '__module__', "dex_connectors.pandadoc.pandadocmock")

def get_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_document_retry, '__module__', "dex_connectors.pandadoc.pandadocmock")

def get_document_found_default() -> Case[DocumentStatus]:
    return Case.branch_result(FOUND, DocumentStatus(id='fANp5wW5EwY7AkiTkTGekZ', name='Example agreement', status='document.completed'))

setattr(get_document_found_default, '__module__', "dex_connectors.pandadoc.pandadocmock")

def list_documents_listed(value: DocumentPage, failure: Failure | None = None) -> Case[DocumentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_documents_listed, '__module__', "dex_connectors.pandadoc.pandadocmock")

def list_documents_provider_rejected(value: DocumentPage, failure: Failure | None = None) -> Case[DocumentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_documents_provider_rejected, '__module__', "dex_connectors.pandadoc.pandadocmock")

def list_documents_invalid_response(value: DocumentPage, failure: Failure | None = None) -> Case[DocumentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_documents_invalid_response, '__module__', "dex_connectors.pandadoc.pandadocmock")

def list_documents_defect(value: DocumentPage, failure: Failure | None = None) -> Case[DocumentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_documents_defect, '__module__', "dex_connectors.pandadoc.pandadocmock")

def list_documents_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_documents_retry, '__module__', "dex_connectors.pandadoc.pandadocmock")

def list_documents_default() -> Case[DocumentPage]:
    return Case.branch_result(LISTED, DocumentPage(results=(DocumentStatus(id='fANp5wW5EwY7AkiTkTGekZ', name='Example agreement', status='document.draft'),), count=1))

setattr(list_documents_default, '__module__', "dex_connectors.pandadoc.pandadocmock")

def update_document_updated(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_document_updated, '__module__', "dex_connectors.pandadoc.pandadocmock")

def update_document_not_found(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_document_not_found, '__module__', "dex_connectors.pandadoc.pandadocmock")

def update_document_provider_rejected(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_document_provider_rejected, '__module__', "dex_connectors.pandadoc.pandadocmock")

def update_document_defect(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_document_defect, '__module__', "dex_connectors.pandadoc.pandadocmock")

def update_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentAction]:
    return Case.retry(failure, after_seconds)

setattr(update_document_retry, '__module__', "dex_connectors.pandadoc.pandadocmock")

def update_document_default() -> Case[DocumentAction]:
    return Case.branch_result(UPDATED, DocumentAction(document_id='fANp5wW5EwY7AkiTkTGekZ'))

setattr(update_document_default, '__module__', "dex_connectors.pandadoc.pandadocmock")

def delete_document_deleted(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_document_deleted, '__module__', "dex_connectors.pandadoc.pandadocmock")

def delete_document_provider_rejected(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_document_provider_rejected, '__module__', "dex_connectors.pandadoc.pandadocmock")

def delete_document_defect(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_document_defect, '__module__', "dex_connectors.pandadoc.pandadocmock")

def delete_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentAction]:
    return Case.retry(failure, after_seconds)

setattr(delete_document_retry, '__module__', "dex_connectors.pandadoc.pandadocmock")

def delete_document_default() -> Case[DocumentAction]:
    return Case.branch_result(DELETED, DocumentAction(document_id='fANp5wW5EwY7AkiTkTGekZ'))

setattr(delete_document_default, '__module__', "dex_connectors.pandadoc.pandadocmock")

def create_document_created(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_document_created, '__module__', "dex_connectors.pandadoc.pandadocmock")

def create_document_provider_rejected(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_document_provider_rejected, '__module__', "dex_connectors.pandadoc.pandadocmock")

def create_document_uncertain(value: DocumentStatus, failure: Failure) -> Case[DocumentStatus]:
    return Case.uncertain(value, failure)

setattr(create_document_uncertain, '__module__', "dex_connectors.pandadoc.pandadocmock")

def create_document_defect(value: DocumentStatus, failure: Failure | None = None) -> Case[DocumentStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_document_defect, '__module__', "dex_connectors.pandadoc.pandadocmock")

def create_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentStatus]:
    return Case.retry(failure, after_seconds)

setattr(create_document_retry, '__module__', "dex_connectors.pandadoc.pandadocmock")

def create_document_default() -> Case[DocumentStatus]:
    return Case.branch_result(CREATED, DocumentStatus(id='fANp5wW5EwY7AkiTkTGekZ', name='Example agreement', status='document.uploaded'))

setattr(create_document_default, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_sent(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(SENT, value, failure)

setattr(send_document_sent, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_not_found(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(send_document_not_found, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_provider_rejected(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_document_provider_rejected, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_uncertain(value: DocumentAction, failure: Failure) -> Case[DocumentAction]:
    return Case.uncertain(value, failure)

setattr(send_document_uncertain, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_defect(value: DocumentAction, failure: Failure | None = None) -> Case[DocumentAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_document_defect, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_retry(failure: Failure, after_seconds: float = 0) -> Case[DocumentAction]:
    return Case.retry(failure, after_seconds)

setattr(send_document_retry, '__module__', "dex_connectors.pandadoc.pandadocmock")

def send_document_default() -> Case[DocumentAction]:
    return Case.branch_result(SENT, DocumentAction(document_id='fANp5wW5EwY7AkiTkTGekZ'))

setattr(send_document_default, '__module__', "dex_connectors.pandadoc.pandadocmock")


class Mock:

    def __init__(self, connection_name: str = "pandadoc") -> None:
        self.get_document_script: Query[GetDocumentInput, DocumentStatus] = Query(GET_DOCUMENT_DEFINITION)
        self.get_document_script.default(get_document_found_default())
        self.list_documents_script: Query[ListDocumentsInput, DocumentPage] = Query(LIST_DOCUMENTS_DEFINITION)
        self.list_documents_script.default(list_documents_default())
        self.update_document_script: Mutation[UpdateDocumentInput, DocumentAction] = Mutation(UPDATE_DOCUMENT_DEFINITION)
        self.update_document_script.default(update_document_default())
        self.delete_document_script: Mutation[DeleteDocumentInput, DocumentAction] = Mutation(DELETE_DOCUMENT_DEFINITION)
        self.delete_document_script.default(delete_document_default())
        self.create_document_script: Mutation[CreateDocumentInput, DocumentStatus] = Mutation(CREATE_DOCUMENT_DEFINITION)
        self.create_document_script.default(create_document_default())
        self.send_document_script: Mutation[SendDocumentInput, DocumentAction] = Mutation(SEND_DOCUMENT_DEFINITION)
        self.send_document_script.default(send_document_default())
        self._connection = new_connection_with_operations(
            get_document=self.get_document_script,
            list_documents=self.list_documents_script,
            update_document=self.update_document_script,
            delete_document=self.delete_document_script,
            create_document=self.create_document_script,
            send_document=self.send_document_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.pandadoc.pandadocmock")

__all__ = [
    "Mock",
    "get_document_found",
    "get_document_not_found",
    "get_document_provider_rejected",
    "get_document_invalid_response",
    "get_document_defect",
    "get_document_retry",
    "get_document_found_default",
    "list_documents_listed",
    "list_documents_provider_rejected",
    "list_documents_invalid_response",
    "list_documents_defect",
    "list_documents_retry",
    "list_documents_default",
    "update_document_updated",
    "update_document_not_found",
    "update_document_provider_rejected",
    "update_document_defect",
    "update_document_retry",
    "update_document_default",
    "delete_document_deleted",
    "delete_document_provider_rejected",
    "delete_document_defect",
    "delete_document_retry",
    "delete_document_default",
    "create_document_created",
    "create_document_provider_rejected",
    "create_document_uncertain",
    "create_document_defect",
    "create_document_retry",
    "create_document_default",
    "send_document_sent",
    "send_document_not_found",
    "send_document_provider_rejected",
    "send_document_uncertain",
    "send_document_defect",
    "send_document_retry",
    "send_document_default",
]
