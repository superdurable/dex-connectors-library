# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Conversation, ConversationIDRequest, ConversationMessage, CreateConversationRequest, CreateRequest, DeleteResponseRequest, DeletedResponse, File, FileIDRequest, FilePage, ListFilesRequest, Response, RetrieveRequest, StructuredOutput, UpdateConversationRequest, Usage
from .definitions import CONNECTOR_ID, COMPLETED, CREATED, CREATE_CONVERSATION_DEFINITION, CREATE_RESPONSE_DEFINITION, DEFECT, DELETED, DELETE_CONVERSATION_DEFINITION, DELETE_FILE_DEFINITION, DELETE_RESPONSE_DEFINITION, FAILED, FOUND, INVALID_RESPONSE, LIST_FILES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RETRIEVE_CONVERSATION_DEFINITION, RETRIEVE_RESPONSE_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CONVERSATION_DEFINITION

def create_response_completed(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(COMPLETED, value, failure)

setattr(create_response_completed, '__module__', "dex_connectors.openai.openaimock")

def create_response_failed(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(FAILED, value, failure)

setattr(create_response_failed, '__module__', "dex_connectors.openai.openaimock")

def create_response_provider_rejected(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_response_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def create_response_uncertain(value: Response, failure: Failure) -> Case[Response]:
    return Case.uncertain(value, failure)

setattr(create_response_uncertain, '__module__', "dex_connectors.openai.openaimock")

def create_response_defect(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_response_defect, '__module__', "dex_connectors.openai.openaimock")

def create_response_retry(failure: Failure, after_seconds: float = 0) -> Case[Response]:
    return Case.retry(failure, after_seconds)

setattr(create_response_retry, '__module__', "dex_connectors.openai.openaimock")

def create_response_stored_summary() -> Case[Response]:
    return Case.branch_result(COMPLETED, Response(id='resp_mocksummary001', model='gpt-6-sol', status='completed', output_text='The connector shipped today.', usage=Usage(input_tokens=30, output_tokens=7, total_tokens=37)))

setattr(create_response_stored_summary, '__module__', "dex_connectors.openai.openaimock")

def create_response_incomplete_summary() -> Case[Response]:
    return Case.branch_result(FAILED, Response(id='resp_mocksummary002', model='gpt-6-sol', status='incomplete', output_text='The connector', usage=Usage(input_tokens=30, output_tokens=3, total_tokens=33)), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "createResponse", "OpenAI did not complete the response."))

setattr(create_response_incomplete_summary, '__module__', "dex_connectors.openai.openaimock")

def create_response_create_rejected() -> Case[Response]:
    return Case.branch_result(PROVIDER_REJECTED, Response(usage=Usage()), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "createResponse", "OpenAI rejected the response request."))

setattr(create_response_create_rejected, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_found(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(FOUND, value, failure)

setattr(retrieve_response_found, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_not_found(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(retrieve_response_not_found, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_provider_rejected(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(retrieve_response_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_invalid_response(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(retrieve_response_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_defect(value: Response, failure: Failure | None = None) -> Case[Response]:
    return Case.branch_result(DEFECT, value, failure)

setattr(retrieve_response_defect, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_retry(failure: Failure, after_seconds: float = 0) -> Case[Response]:
    return Case.retry(failure, after_seconds)

setattr(retrieve_response_retry, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_stored_response() -> Case[Response]:
    return Case.branch_result(FOUND, Response(id='resp_mocksummary001', model='gpt-6-sol', status='completed', output_text='The connector shipped today.', usage=Usage(input_tokens=30, output_tokens=7, total_tokens=37)))

setattr(retrieve_response_stored_response, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_response_not_found() -> Case[Response]:
    return Case.branch_result(NOT_FOUND, Response(usage=Usage()), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "retrieveResponse", "The stored response was not found."))

setattr(retrieve_response_response_not_found, '__module__', "dex_connectors.openai.openaimock")

def retrieve_response_retrieve_rejected() -> Case[Response]:
    return Case.branch_result(PROVIDER_REJECTED, Response(usage=Usage()), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "retrieveResponse", "OpenAI rejected the response lookup."))

setattr(retrieve_response_retrieve_rejected, '__module__', "dex_connectors.openai.openaimock")

def delete_response_deleted(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_response_deleted, '__module__', "dex_connectors.openai.openaimock")

def delete_response_not_found(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_response_not_found, '__module__', "dex_connectors.openai.openaimock")

def delete_response_provider_rejected(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_response_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def delete_response_invalid_response(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_response_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def delete_response_defect(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_response_defect, '__module__', "dex_connectors.openai.openaimock")

def delete_response_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedResponse]:
    return Case.retry(failure, after_seconds)

setattr(delete_response_retry, '__module__', "dex_connectors.openai.openaimock")

def delete_response_response_deleted() -> Case[DeletedResponse]:
    return Case.branch_result(DELETED, DeletedResponse(id='resp_mocksummary001', deleted=True))

setattr(delete_response_response_deleted, '__module__', "dex_connectors.openai.openaimock")

def delete_response_response_already_absent() -> Case[DeletedResponse]:
    return Case.branch_result(NOT_FOUND, DeletedResponse(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "deleteResponse", "The stored response was not found."))

setattr(delete_response_response_already_absent, '__module__', "dex_connectors.openai.openaimock")

def create_conversation_created(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_conversation_created, '__module__', "dex_connectors.openai.openaimock")

def create_conversation_provider_rejected(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_conversation_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def create_conversation_uncertain(value: Conversation, failure: Failure) -> Case[Conversation]:
    return Case.uncertain(value, failure)

setattr(create_conversation_uncertain, '__module__', "dex_connectors.openai.openaimock")

def create_conversation_defect(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_conversation_defect, '__module__', "dex_connectors.openai.openaimock")

def create_conversation_retry(failure: Failure, after_seconds: float = 0) -> Case[Conversation]:
    return Case.retry(failure, after_seconds)

setattr(create_conversation_retry, '__module__', "dex_connectors.openai.openaimock")

def create_conversation_conversation_created() -> Case[Conversation]:
    return Case.branch_result(CREATED, Conversation(id='conv_mock001', created_at=1741900000, metadata={'topic': 'demo'}))

setattr(create_conversation_conversation_created, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_found(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(FOUND, value, failure)

setattr(retrieve_conversation_found, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_not_found(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(retrieve_conversation_not_found, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_provider_rejected(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(retrieve_conversation_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_invalid_response(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(retrieve_conversation_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_defect(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(retrieve_conversation_defect, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_retry(failure: Failure, after_seconds: float = 0) -> Case[Conversation]:
    return Case.retry(failure, after_seconds)

setattr(retrieve_conversation_retry, '__module__', "dex_connectors.openai.openaimock")

def retrieve_conversation_conversation_found() -> Case[Conversation]:
    return Case.branch_result(FOUND, Conversation(id='conv_mock001', created_at=1741900000, metadata={'topic': 'demo'}))

setattr(retrieve_conversation_conversation_found, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_updated(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_conversation_updated, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_not_found(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_conversation_not_found, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_provider_rejected(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_conversation_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_invalid_response(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_conversation_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_defect(value: Conversation, failure: Failure | None = None) -> Case[Conversation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_conversation_defect, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_retry(failure: Failure, after_seconds: float = 0) -> Case[Conversation]:
    return Case.retry(failure, after_seconds)

setattr(update_conversation_retry, '__module__', "dex_connectors.openai.openaimock")

def update_conversation_conversation_updated() -> Case[Conversation]:
    return Case.branch_result(UPDATED, Conversation(id='conv_mock001', created_at=1741900000, metadata={'topic': 'updated'}))

setattr(update_conversation_conversation_updated, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_deleted(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_conversation_deleted, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_not_found(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_conversation_not_found, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_provider_rejected(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_conversation_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_invalid_response(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_conversation_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_defect(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_conversation_defect, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedResponse]:
    return Case.retry(failure, after_seconds)

setattr(delete_conversation_retry, '__module__', "dex_connectors.openai.openaimock")

def delete_conversation_conversation_deleted() -> Case[DeletedResponse]:
    return Case.branch_result(DELETED, DeletedResponse(id='conv_mock001', deleted=True))

setattr(delete_conversation_conversation_deleted, '__module__', "dex_connectors.openai.openaimock")

def list_files_found(value: FilePage, failure: Failure | None = None) -> Case[FilePage]:
    return Case.branch_result(FOUND, value, failure)

setattr(list_files_found, '__module__', "dex_connectors.openai.openaimock")

def list_files_provider_rejected(value: FilePage, failure: Failure | None = None) -> Case[FilePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_files_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def list_files_invalid_response(value: FilePage, failure: Failure | None = None) -> Case[FilePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_files_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def list_files_defect(value: FilePage, failure: Failure | None = None) -> Case[FilePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_files_defect, '__module__', "dex_connectors.openai.openaimock")

def list_files_retry(failure: Failure, after_seconds: float = 0) -> Case[FilePage]:
    return Case.retry(failure, after_seconds)

setattr(list_files_retry, '__module__', "dex_connectors.openai.openaimock")

def list_files_file_page() -> Case[FilePage]:
    return Case.branch_result(FOUND, FilePage(files=(File(id='file_mock001', filename='summary.txt', purpose='user_data', bytes=24, created_at=1741900000),), has_more=False, last_id='file_mock001'))

setattr(list_files_file_page, '__module__', "dex_connectors.openai.openaimock")

def delete_file_deleted(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_file_deleted, '__module__', "dex_connectors.openai.openaimock")

def delete_file_not_found(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_file_not_found, '__module__', "dex_connectors.openai.openaimock")

def delete_file_provider_rejected(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_file_provider_rejected, '__module__', "dex_connectors.openai.openaimock")

def delete_file_invalid_response(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_file_invalid_response, '__module__', "dex_connectors.openai.openaimock")

def delete_file_defect(value: DeletedResponse, failure: Failure | None = None) -> Case[DeletedResponse]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_file_defect, '__module__', "dex_connectors.openai.openaimock")

def delete_file_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedResponse]:
    return Case.retry(failure, after_seconds)

setattr(delete_file_retry, '__module__', "dex_connectors.openai.openaimock")

def delete_file_file_deleted() -> Case[DeletedResponse]:
    return Case.branch_result(DELETED, DeletedResponse(id='file_mock001', deleted=True))

setattr(delete_file_file_deleted, '__module__', "dex_connectors.openai.openaimock")


class Mock:

    def __init__(self, connection_name: str = "openai") -> None:
        self.create_response_script: Mutation[CreateRequest, Response] = Mutation(CREATE_RESPONSE_DEFINITION)
        self.create_response_script.default(create_response_stored_summary())
        self.retrieve_response_script: Query[RetrieveRequest, Response] = Query(RETRIEVE_RESPONSE_DEFINITION)
        self.retrieve_response_script.default(retrieve_response_stored_response())
        self.delete_response_script: Mutation[DeleteResponseRequest, DeletedResponse] = Mutation(DELETE_RESPONSE_DEFINITION)
        self.delete_response_script.default(delete_response_response_deleted())
        self.create_conversation_script: Mutation[CreateConversationRequest, Conversation] = Mutation(CREATE_CONVERSATION_DEFINITION)
        self.create_conversation_script.default(create_conversation_conversation_created())
        self.retrieve_conversation_script: Query[ConversationIDRequest, Conversation] = Query(RETRIEVE_CONVERSATION_DEFINITION)
        self.retrieve_conversation_script.default(retrieve_conversation_conversation_found())
        self.update_conversation_script: Mutation[UpdateConversationRequest, Conversation] = Mutation(UPDATE_CONVERSATION_DEFINITION)
        self.update_conversation_script.default(update_conversation_conversation_updated())
        self.delete_conversation_script: Mutation[ConversationIDRequest, DeletedResponse] = Mutation(DELETE_CONVERSATION_DEFINITION)
        self.delete_conversation_script.default(delete_conversation_conversation_deleted())
        self.list_files_script: Query[ListFilesRequest, FilePage] = Query(LIST_FILES_DEFINITION)
        self.list_files_script.default(list_files_file_page())
        self.delete_file_script: Mutation[FileIDRequest, DeletedResponse] = Mutation(DELETE_FILE_DEFINITION)
        self.delete_file_script.default(delete_file_file_deleted())
        self._connection = new_connection_with_operations(
            create_response=self.create_response_script,
            retrieve_response=self.retrieve_response_script,
            delete_response=self.delete_response_script,
            create_conversation=self.create_conversation_script,
            retrieve_conversation=self.retrieve_conversation_script,
            update_conversation=self.update_conversation_script,
            delete_conversation=self.delete_conversation_script,
            list_files=self.list_files_script,
            delete_file=self.delete_file_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.openai.openaimock")

__all__ = [
    "Mock",
    "create_response_completed",
    "create_response_failed",
    "create_response_provider_rejected",
    "create_response_uncertain",
    "create_response_defect",
    "create_response_retry",
    "create_response_stored_summary",
    "create_response_incomplete_summary",
    "create_response_create_rejected",
    "retrieve_response_found",
    "retrieve_response_not_found",
    "retrieve_response_provider_rejected",
    "retrieve_response_invalid_response",
    "retrieve_response_defect",
    "retrieve_response_retry",
    "retrieve_response_stored_response",
    "retrieve_response_response_not_found",
    "retrieve_response_retrieve_rejected",
    "delete_response_deleted",
    "delete_response_not_found",
    "delete_response_provider_rejected",
    "delete_response_invalid_response",
    "delete_response_defect",
    "delete_response_retry",
    "delete_response_response_deleted",
    "delete_response_response_already_absent",
    "create_conversation_created",
    "create_conversation_provider_rejected",
    "create_conversation_uncertain",
    "create_conversation_defect",
    "create_conversation_retry",
    "create_conversation_conversation_created",
    "retrieve_conversation_found",
    "retrieve_conversation_not_found",
    "retrieve_conversation_provider_rejected",
    "retrieve_conversation_invalid_response",
    "retrieve_conversation_defect",
    "retrieve_conversation_retry",
    "retrieve_conversation_conversation_found",
    "update_conversation_updated",
    "update_conversation_not_found",
    "update_conversation_provider_rejected",
    "update_conversation_invalid_response",
    "update_conversation_defect",
    "update_conversation_retry",
    "update_conversation_conversation_updated",
    "delete_conversation_deleted",
    "delete_conversation_not_found",
    "delete_conversation_provider_rejected",
    "delete_conversation_invalid_response",
    "delete_conversation_defect",
    "delete_conversation_retry",
    "delete_conversation_conversation_deleted",
    "list_files_found",
    "list_files_provider_rejected",
    "list_files_invalid_response",
    "list_files_defect",
    "list_files_retry",
    "list_files_file_page",
    "delete_file_deleted",
    "delete_file_not_found",
    "delete_file_provider_rejected",
    "delete_file_invalid_response",
    "delete_file_defect",
    "delete_file_retry",
    "delete_file_file_deleted",
]
