# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Content, CreateFileSearchStoreInput, DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput, FileSearchStore, FileSearchStoresPage, GenerateContentRequest, GenerateContentResponse, GetFileSearchStoreInput, ListFileSearchStoresInput, Part, Usage
from .definitions import CONNECTOR_ID, PROVIDER, BLOCKED, CREATED, CREATE_FILE_SEARCH_STORE_DEFINITION, DEFECT, DELETED, DELETE_FILE_SEARCH_STORE_DEFINITION, FOUND, GENERATED, GENERATE_CONTENT_DEFINITION, GET_FILE_SEARCH_STORE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_FILE_SEARCH_STORES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, TRUNCATED, UNCERTAIN

def generate_content_generated(value: GenerateContentResponse, failure: Failure | None = None) -> Case[GenerateContentResponse]:
    return Case.branch_result(GENERATED, value, failure)

setattr(generate_content_generated, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_truncated(value: GenerateContentResponse, failure: Failure | None = None) -> Case[GenerateContentResponse]:
    return Case.branch_result(TRUNCATED, value, failure)

setattr(generate_content_truncated, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_blocked(value: GenerateContentResponse, failure: Failure | None = None) -> Case[GenerateContentResponse]:
    return Case.branch_result(BLOCKED, value, failure)

setattr(generate_content_blocked, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_provider_rejected(value: GenerateContentResponse, failure: Failure | None = None) -> Case[GenerateContentResponse]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(generate_content_provider_rejected, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_invalid_response(value: GenerateContentResponse, failure: Failure | None = None) -> Case[GenerateContentResponse]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(generate_content_invalid_response, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_defect(value: GenerateContentResponse, failure: Failure | None = None) -> Case[GenerateContentResponse]:
    return Case.branch_result(DEFECT, value, failure)

setattr(generate_content_defect, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_retry(failure: Failure, after_seconds: float = 0) -> Case[GenerateContentResponse]:
    return Case.retry(failure, after_seconds)

setattr(generate_content_retry, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_launch_summary() -> Case[GenerateContentResponse]:
    return Case.branch_result(GENERATED, GenerateContentResponse(response_id='resp-launch-summary', model_version='gemini-3.5-flash-lite', text='{"headline":"Connector ships","summary":"It works. Teams can use typed steps.","keyPoints":["typed","durable"]}', finish_reason='STOP', usage=Usage(prompt_tokens=30, candidate_tokens=12, total_tokens=42)))

setattr(generate_content_launch_summary, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_output_limit_reached() -> Case[GenerateContentResponse]:
    return Case.branch_result(TRUNCATED, GenerateContentResponse(response_id='resp-truncated', model_version='gemini-3.5-flash-lite', text='The', finish_reason='MAX_TOKENS', usage=Usage(prompt_tokens=30, candidate_tokens=1, total_tokens=31)), Failure(FailureKind.RESPONSE_TOO_LARGE, CONNECTOR_ID, "generateContent", "Gemini stopped at the output token limit."))

setattr(generate_content_output_limit_reached, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_unsafe_prompt_blocked() -> Case[GenerateContentResponse]:
    return Case.branch_result(BLOCKED, GenerateContentResponse(response_id='resp-blocked', model_version='gemini-3.5-flash-lite', text='', block_reason='SAFETY', usage=Usage(prompt_tokens=30, total_tokens=30)), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "generateContent", "Gemini blocked the prompt for safety."))

setattr(generate_content_unsafe_prompt_blocked, '__module__', "dex_connectors.google_gemini.geminimock")

def generate_content_model_access_denied() -> Case[GenerateContentResponse]:
    return Case.branch_result(PROVIDER_REJECTED, GenerateContentResponse(usage=Usage()), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "generateContent", "Gemini denied access to the requested model."))

setattr(generate_content_model_access_denied, '__module__', "dex_connectors.google_gemini.geminimock")

def list_file_search_stores_listed(value: FileSearchStoresPage, failure: Failure | None = None) -> Case[FileSearchStoresPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_file_search_stores_listed, '__module__', "dex_connectors.google_gemini.geminimock")

def list_file_search_stores_provider_rejected(value: FileSearchStoresPage, failure: Failure | None = None) -> Case[FileSearchStoresPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_file_search_stores_provider_rejected, '__module__', "dex_connectors.google_gemini.geminimock")

def list_file_search_stores_invalid_response(value: FileSearchStoresPage, failure: Failure | None = None) -> Case[FileSearchStoresPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_file_search_stores_invalid_response, '__module__', "dex_connectors.google_gemini.geminimock")

def list_file_search_stores_defect(value: FileSearchStoresPage, failure: Failure | None = None) -> Case[FileSearchStoresPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_file_search_stores_defect, '__module__', "dex_connectors.google_gemini.geminimock")

def list_file_search_stores_retry(failure: Failure, after_seconds: float = 0) -> Case[FileSearchStoresPage]:
    return Case.retry(failure, after_seconds)

setattr(list_file_search_stores_retry, '__module__', "dex_connectors.google_gemini.geminimock")

def list_file_search_stores_listed_default() -> Case[FileSearchStoresPage]:
    return Case.branch_result(LISTED, FileSearchStoresPage(file_search_stores=(FileSearchStore(name='fileSearchStores/team-docs-abc123def456', display_name='Team docs'),), next_page_token=''))

setattr(list_file_search_stores_listed_default, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_found(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_file_search_store_found, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_not_found(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_file_search_store_not_found, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_provider_rejected(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_file_search_store_provider_rejected, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_invalid_response(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_file_search_store_invalid_response, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_defect(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_file_search_store_defect, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_retry(failure: Failure, after_seconds: float = 0) -> Case[FileSearchStore]:
    return Case.retry(failure, after_seconds)

setattr(get_file_search_store_retry, '__module__', "dex_connectors.google_gemini.geminimock")

def get_file_search_store_found_default() -> Case[FileSearchStore]:
    return Case.branch_result(FOUND, FileSearchStore(name='fileSearchStores/team-docs-abc123def456', display_name='Team docs'))

setattr(get_file_search_store_found_default, '__module__', "dex_connectors.google_gemini.geminimock")

def create_file_search_store_created(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_file_search_store_created, '__module__', "dex_connectors.google_gemini.geminimock")

def create_file_search_store_provider_rejected(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_file_search_store_provider_rejected, '__module__', "dex_connectors.google_gemini.geminimock")

def create_file_search_store_uncertain(value: FileSearchStore, failure: Failure) -> Case[FileSearchStore]:
    return Case.uncertain(value, failure)

setattr(create_file_search_store_uncertain, '__module__', "dex_connectors.google_gemini.geminimock")

def create_file_search_store_defect(value: FileSearchStore, failure: Failure | None = None) -> Case[FileSearchStore]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_file_search_store_defect, '__module__', "dex_connectors.google_gemini.geminimock")

def create_file_search_store_retry(failure: Failure, after_seconds: float = 0) -> Case[FileSearchStore]:
    return Case.retry(failure, after_seconds)

setattr(create_file_search_store_retry, '__module__', "dex_connectors.google_gemini.geminimock")

def create_file_search_store_created_default() -> Case[FileSearchStore]:
    return Case.branch_result(CREATED, FileSearchStore(name='fileSearchStores/team-docs-abc123def456', display_name='Team docs'))

setattr(create_file_search_store_created_default, '__module__', "dex_connectors.google_gemini.geminimock")

def delete_file_search_store_deleted(value: DeleteFileSearchStoreOutput, failure: Failure | None = None) -> Case[DeleteFileSearchStoreOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_file_search_store_deleted, '__module__', "dex_connectors.google_gemini.geminimock")

def delete_file_search_store_provider_rejected(value: DeleteFileSearchStoreOutput, failure: Failure | None = None) -> Case[DeleteFileSearchStoreOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_file_search_store_provider_rejected, '__module__', "dex_connectors.google_gemini.geminimock")

def delete_file_search_store_defect(value: DeleteFileSearchStoreOutput, failure: Failure | None = None) -> Case[DeleteFileSearchStoreOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_file_search_store_defect, '__module__', "dex_connectors.google_gemini.geminimock")

def delete_file_search_store_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteFileSearchStoreOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_file_search_store_retry, '__module__', "dex_connectors.google_gemini.geminimock")

def delete_file_search_store_deleted_default() -> Case[DeleteFileSearchStoreOutput]:
    return Case.branch_result(DELETED, DeleteFileSearchStoreOutput(name='fileSearchStores/team-docs-abc123def456'))

setattr(delete_file_search_store_deleted_default, '__module__', "dex_connectors.google_gemini.geminimock")


class Mock:

    def __init__(self, connection_name: str = "gemini") -> None:
        self.generate_content_script: Query[GenerateContentRequest, GenerateContentResponse] = Query(GENERATE_CONTENT_DEFINITION)
        self.generate_content_script.default(generate_content_launch_summary())
        self.list_file_search_stores_script: Query[ListFileSearchStoresInput, FileSearchStoresPage] = Query(LIST_FILE_SEARCH_STORES_DEFINITION)
        self.list_file_search_stores_script.default(list_file_search_stores_listed_default())
        self.get_file_search_store_script: Query[GetFileSearchStoreInput, FileSearchStore] = Query(GET_FILE_SEARCH_STORE_DEFINITION)
        self.get_file_search_store_script.default(get_file_search_store_found_default())
        self.create_file_search_store_script: Mutation[CreateFileSearchStoreInput, FileSearchStore] = Mutation(CREATE_FILE_SEARCH_STORE_DEFINITION)
        self.create_file_search_store_script.default(create_file_search_store_created_default())
        self.delete_file_search_store_script: Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput] = Mutation(DELETE_FILE_SEARCH_STORE_DEFINITION)
        self.delete_file_search_store_script.default(delete_file_search_store_deleted_default())
        self._connection = new_connection_with_operations(
            generate_content=self.generate_content_script,
            list_file_search_stores=self.list_file_search_stores_script,
            get_file_search_store=self.get_file_search_store_script,
            create_file_search_store=self.create_file_search_store_script,
            delete_file_search_store=self.delete_file_search_store_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_gemini.geminimock")

__all__ = [
    "Mock",
    "generate_content_generated",
    "generate_content_truncated",
    "generate_content_blocked",
    "generate_content_provider_rejected",
    "generate_content_invalid_response",
    "generate_content_defect",
    "generate_content_retry",
    "generate_content_launch_summary",
    "generate_content_output_limit_reached",
    "generate_content_unsafe_prompt_blocked",
    "generate_content_model_access_denied",
    "list_file_search_stores_listed",
    "list_file_search_stores_provider_rejected",
    "list_file_search_stores_invalid_response",
    "list_file_search_stores_defect",
    "list_file_search_stores_retry",
    "list_file_search_stores_listed_default",
    "get_file_search_store_found",
    "get_file_search_store_not_found",
    "get_file_search_store_provider_rejected",
    "get_file_search_store_invalid_response",
    "get_file_search_store_defect",
    "get_file_search_store_retry",
    "get_file_search_store_found_default",
    "create_file_search_store_created",
    "create_file_search_store_provider_rejected",
    "create_file_search_store_uncertain",
    "create_file_search_store_defect",
    "create_file_search_store_retry",
    "create_file_search_store_created_default",
    "delete_file_search_store_deleted",
    "delete_file_search_store_provider_rejected",
    "delete_file_search_store_defect",
    "delete_file_search_store_retry",
    "delete_file_search_store_deleted_default",
]
