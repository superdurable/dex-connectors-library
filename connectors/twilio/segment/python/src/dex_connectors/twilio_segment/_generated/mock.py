# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateSourceInput, DeleteSourceInput, DeletedSource, GetSourceInput, ListSourcesInput, SourcePage, SourceProfile, UpdateSourceInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_SOURCE_DEFINITION, DEFECT, DELETED, DELETE_SOURCE_DEFINITION, FOUND, GET_SOURCE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_SOURCES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_SOURCE_DEFINITION

def create_source_created(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_source_created, '__module__', "dex_connectors.twilio_segment.segmentmock")

def create_source_provider_rejected(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_source_provider_rejected, '__module__', "dex_connectors.twilio_segment.segmentmock")

def create_source_uncertain(value: SourceProfile, failure: Failure) -> Case[SourceProfile]:
    return Case.uncertain(value, failure)

setattr(create_source_uncertain, '__module__', "dex_connectors.twilio_segment.segmentmock")

def create_source_defect(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_source_defect, '__module__', "dex_connectors.twilio_segment.segmentmock")

def create_source_retry(failure: Failure, after_seconds: float = 0) -> Case[SourceProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_source_retry, '__module__', "dex_connectors.twilio_segment.segmentmock")

def create_source_created_default() -> Case[SourceProfile]:
    return Case.branch_result(CREATED, SourceProfile(id='source123', slug='my-source', name='My Source'))

setattr(create_source_created_default, '__module__', "dex_connectors.twilio_segment.segmentmock")

def delete_source_deleted(value: DeletedSource, failure: Failure | None = None) -> Case[DeletedSource]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_source_deleted, '__module__', "dex_connectors.twilio_segment.segmentmock")

def delete_source_provider_rejected(value: DeletedSource, failure: Failure | None = None) -> Case[DeletedSource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_source_provider_rejected, '__module__', "dex_connectors.twilio_segment.segmentmock")

def delete_source_defect(value: DeletedSource, failure: Failure | None = None) -> Case[DeletedSource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_source_defect, '__module__', "dex_connectors.twilio_segment.segmentmock")

def delete_source_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSource]:
    return Case.retry(failure, after_seconds)

setattr(delete_source_retry, '__module__', "dex_connectors.twilio_segment.segmentmock")

def delete_source_deleted_default() -> Case[DeletedSource]:
    return Case.branch_result(DELETED, DeletedSource(source_id='source123'))

setattr(delete_source_deleted_default, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_found(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_source_found, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_not_found(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_source_not_found, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_provider_rejected(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_source_provider_rejected, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_invalid_response(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_source_invalid_response, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_defect(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_source_defect, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_retry(failure: Failure, after_seconds: float = 0) -> Case[SourceProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_source_retry, '__module__', "dex_connectors.twilio_segment.segmentmock")

def get_source_found_default() -> Case[SourceProfile]:
    return Case.branch_result(FOUND, SourceProfile(id='source123', slug='my-source', name='My Source'))

setattr(get_source_found_default, '__module__', "dex_connectors.twilio_segment.segmentmock")

def list_sources_listed(value: SourcePage, failure: Failure | None = None) -> Case[SourcePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sources_listed, '__module__', "dex_connectors.twilio_segment.segmentmock")

def list_sources_provider_rejected(value: SourcePage, failure: Failure | None = None) -> Case[SourcePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sources_provider_rejected, '__module__', "dex_connectors.twilio_segment.segmentmock")

def list_sources_invalid_response(value: SourcePage, failure: Failure | None = None) -> Case[SourcePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sources_invalid_response, '__module__', "dex_connectors.twilio_segment.segmentmock")

def list_sources_defect(value: SourcePage, failure: Failure | None = None) -> Case[SourcePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sources_defect, '__module__', "dex_connectors.twilio_segment.segmentmock")

def list_sources_retry(failure: Failure, after_seconds: float = 0) -> Case[SourcePage]:
    return Case.retry(failure, after_seconds)

setattr(list_sources_retry, '__module__', "dex_connectors.twilio_segment.segmentmock")

def list_sources_listed_default() -> Case[SourcePage]:
    return Case.branch_result(LISTED, SourcePage(sources=(SourceProfile(id='source123', slug='my-source', name='My Source'),), current_cursor='MA==', total_entries=1))

setattr(list_sources_listed_default, '__module__', "dex_connectors.twilio_segment.segmentmock")

def update_source_updated(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_source_updated, '__module__', "dex_connectors.twilio_segment.segmentmock")

def update_source_not_found(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_source_not_found, '__module__', "dex_connectors.twilio_segment.segmentmock")

def update_source_provider_rejected(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_source_provider_rejected, '__module__', "dex_connectors.twilio_segment.segmentmock")

def update_source_defect(value: SourceProfile, failure: Failure | None = None) -> Case[SourceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_source_defect, '__module__', "dex_connectors.twilio_segment.segmentmock")

def update_source_retry(failure: Failure, after_seconds: float = 0) -> Case[SourceProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_source_retry, '__module__', "dex_connectors.twilio_segment.segmentmock")

def update_source_updated_default() -> Case[SourceProfile]:
    return Case.branch_result(UPDATED, SourceProfile(id='source123', slug='my-source', name='Updated Source'))

setattr(update_source_updated_default, '__module__', "dex_connectors.twilio_segment.segmentmock")


class Mock:

    def __init__(self, connection_name: str = "segment") -> None:
        self.create_source_script: Mutation[CreateSourceInput, SourceProfile] = Mutation(CREATE_SOURCE_DEFINITION)
        self.create_source_script.default(create_source_created_default())
        self.delete_source_script: Mutation[DeleteSourceInput, DeletedSource] = Mutation(DELETE_SOURCE_DEFINITION)
        self.delete_source_script.default(delete_source_deleted_default())
        self.get_source_script: Query[GetSourceInput, SourceProfile] = Query(GET_SOURCE_DEFINITION)
        self.get_source_script.default(get_source_found_default())
        self.list_sources_script: Query[ListSourcesInput, SourcePage] = Query(LIST_SOURCES_DEFINITION)
        self.list_sources_script.default(list_sources_listed_default())
        self.update_source_script: Mutation[UpdateSourceInput, SourceProfile] = Mutation(UPDATE_SOURCE_DEFINITION)
        self.update_source_script.default(update_source_updated_default())
        self._connection = new_connection_with_operations(
            create_source=self.create_source_script,
            delete_source=self.delete_source_script,
            get_source=self.get_source_script,
            list_sources=self.list_sources_script,
            update_source=self.update_source_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.twilio_segment.segmentmock")

__all__ = [
    "Mock",
    "create_source_created",
    "create_source_provider_rejected",
    "create_source_uncertain",
    "create_source_defect",
    "create_source_retry",
    "create_source_created_default",
    "delete_source_deleted",
    "delete_source_provider_rejected",
    "delete_source_defect",
    "delete_source_retry",
    "delete_source_deleted_default",
    "get_source_found",
    "get_source_not_found",
    "get_source_provider_rejected",
    "get_source_invalid_response",
    "get_source_defect",
    "get_source_retry",
    "get_source_found_default",
    "list_sources_listed",
    "list_sources_provider_rejected",
    "list_sources_invalid_response",
    "list_sources_defect",
    "list_sources_retry",
    "list_sources_listed_default",
    "update_source_updated",
    "update_source_not_found",
    "update_source_provider_rejected",
    "update_source_defect",
    "update_source_retry",
    "update_source_updated_default",
]
