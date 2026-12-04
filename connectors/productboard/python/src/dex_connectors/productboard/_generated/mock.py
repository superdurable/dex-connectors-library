# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ArchiveNoteInput, ArchivedNote, CreateFeatureInput, CreateTextNoteInput, DeleteFeatureInput, DeleteNoteInput, DeletedFeature, DeletedNote, FeatureMetadata, FeaturesPage, GetFeatureInput, GetNoteInput, ListFeaturesInput, ListNotesInput, NoteMetadata, NotesPage, RenameFeatureInput, RenameNoteInput, RenamedNote
from .definitions import CONNECTOR_ID, ARCHIVED, ARCHIVE_NOTE_DEFINITION, CREATED, CREATE_FEATURE_DEFINITION, CREATE_TEXT_NOTE_DEFINITION, DEFECT, DELETED, DELETE_FEATURE_DEFINITION, DELETE_NOTE_DEFINITION, FOUND, GET_FEATURE_DEFINITION, GET_NOTE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_FEATURES_DEFINITION, LIST_NOTES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RENAMED, RENAME_FEATURE_DEFINITION, RENAME_NOTE_DEFINITION, UNCERTAIN

def list_features_listed(value: FeaturesPage, failure: Failure | None = None) -> Case[FeaturesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_features_listed, '__module__', "dex_connectors.productboard.productboardmock")

def list_features_provider_rejected(value: FeaturesPage, failure: Failure | None = None) -> Case[FeaturesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_features_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def list_features_invalid_response(value: FeaturesPage, failure: Failure | None = None) -> Case[FeaturesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_features_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def list_features_defect(value: FeaturesPage, failure: Failure | None = None) -> Case[FeaturesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_features_defect, '__module__', "dex_connectors.productboard.productboardmock")

def list_features_retry(failure: Failure, after_seconds: float = 0) -> Case[FeaturesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_features_retry, '__module__', "dex_connectors.productboard.productboardmock")

def list_features_listed_default() -> Case[FeaturesPage]:
    return Case.branch_result(LISTED, FeaturesPage(features=(FeatureMetadata(id='123e4567-e89b-12d3-a456-426614174000', name='Example feature'),), next_cursor=''))

setattr(list_features_listed_default, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_found(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_feature_found, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_not_found(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_feature_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_provider_rejected(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_feature_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_invalid_response(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_feature_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_defect(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_feature_defect, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_retry(failure: Failure, after_seconds: float = 0) -> Case[FeatureMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_feature_retry, '__module__', "dex_connectors.productboard.productboardmock")

def get_feature_found_default() -> Case[FeatureMetadata]:
    return Case.branch_result(FOUND, FeatureMetadata(id='123e4567-e89b-12d3-a456-426614174000', name='Example feature'))

setattr(get_feature_found_default, '__module__', "dex_connectors.productboard.productboardmock")

def create_feature_created(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_feature_created, '__module__', "dex_connectors.productboard.productboardmock")

def create_feature_provider_rejected(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_feature_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def create_feature_uncertain(value: FeatureMetadata, failure: Failure) -> Case[FeatureMetadata]:
    return Case.uncertain(value, failure)

setattr(create_feature_uncertain, '__module__', "dex_connectors.productboard.productboardmock")

def create_feature_defect(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_feature_defect, '__module__', "dex_connectors.productboard.productboardmock")

def create_feature_retry(failure: Failure, after_seconds: float = 0) -> Case[FeatureMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_feature_retry, '__module__', "dex_connectors.productboard.productboardmock")

def create_feature_created_default() -> Case[FeatureMetadata]:
    return Case.branch_result(CREATED, FeatureMetadata(id='123e4567-e89b-12d3-a456-426614174000', name='Example feature'))

setattr(create_feature_created_default, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_renamed(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(RENAMED, value, failure)

setattr(rename_feature_renamed, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_not_found(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(rename_feature_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_provider_rejected(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(rename_feature_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_invalid_response(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(rename_feature_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_defect(value: FeatureMetadata, failure: Failure | None = None) -> Case[FeatureMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(rename_feature_defect, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_retry(failure: Failure, after_seconds: float = 0) -> Case[FeatureMetadata]:
    return Case.retry(failure, after_seconds)

setattr(rename_feature_retry, '__module__', "dex_connectors.productboard.productboardmock")

def rename_feature_renamed_default() -> Case[FeatureMetadata]:
    return Case.branch_result(RENAMED, FeatureMetadata(id='123e4567-e89b-12d3-a456-426614174000', name='Renamed feature'))

setattr(rename_feature_renamed_default, '__module__', "dex_connectors.productboard.productboardmock")

def delete_feature_deleted(value: DeletedFeature, failure: Failure | None = None) -> Case[DeletedFeature]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_feature_deleted, '__module__', "dex_connectors.productboard.productboardmock")

def delete_feature_not_found(value: DeletedFeature, failure: Failure | None = None) -> Case[DeletedFeature]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_feature_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def delete_feature_provider_rejected(value: DeletedFeature, failure: Failure | None = None) -> Case[DeletedFeature]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_feature_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def delete_feature_defect(value: DeletedFeature, failure: Failure | None = None) -> Case[DeletedFeature]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_feature_defect, '__module__', "dex_connectors.productboard.productboardmock")

def delete_feature_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedFeature]:
    return Case.retry(failure, after_seconds)

setattr(delete_feature_retry, '__module__', "dex_connectors.productboard.productboardmock")

def delete_feature_deleted_default() -> Case[DeletedFeature]:
    return Case.branch_result(DELETED, DeletedFeature(id='123e4567-e89b-12d3-a456-426614174000'))

setattr(delete_feature_deleted_default, '__module__', "dex_connectors.productboard.productboardmock")

def list_notes_listed(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_notes_listed, '__module__', "dex_connectors.productboard.productboardmock")

def list_notes_provider_rejected(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_notes_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def list_notes_invalid_response(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_notes_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def list_notes_defect(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_notes_defect, '__module__', "dex_connectors.productboard.productboardmock")

def list_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[NotesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_notes_retry, '__module__', "dex_connectors.productboard.productboardmock")

def list_notes_listed_default() -> Case[NotesPage]:
    return Case.branch_result(LISTED, NotesPage(notes=(NoteMetadata(id='323e4567-e89b-12d3-a456-426614174000', type='textNote', name='Example note'),), next_cursor=''))

setattr(list_notes_listed_default, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_found(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_note_found, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_not_found(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_note_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_provider_rejected(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_note_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_invalid_response(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_note_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_defect(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_note_defect, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_note_retry, '__module__', "dex_connectors.productboard.productboardmock")

def get_note_found_default() -> Case[NoteMetadata]:
    return Case.branch_result(FOUND, NoteMetadata(id='323e4567-e89b-12d3-a456-426614174000', type='textNote', name='Example note'))

setattr(get_note_found_default, '__module__', "dex_connectors.productboard.productboardmock")

def create_text_note_created(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_text_note_created, '__module__', "dex_connectors.productboard.productboardmock")

def create_text_note_provider_rejected(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_text_note_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def create_text_note_uncertain(value: NoteMetadata, failure: Failure) -> Case[NoteMetadata]:
    return Case.uncertain(value, failure)

setattr(create_text_note_uncertain, '__module__', "dex_connectors.productboard.productboardmock")

def create_text_note_defect(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_text_note_defect, '__module__', "dex_connectors.productboard.productboardmock")

def create_text_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_text_note_retry, '__module__', "dex_connectors.productboard.productboardmock")

def create_text_note_created_default() -> Case[NoteMetadata]:
    return Case.branch_result(CREATED, NoteMetadata(id='323e4567-e89b-12d3-a456-426614174000', type='textNote', name='Example note'))

setattr(create_text_note_created_default, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_renamed(value: RenamedNote, failure: Failure | None = None) -> Case[RenamedNote]:
    return Case.branch_result(RENAMED, value, failure)

setattr(rename_note_renamed, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_not_found(value: RenamedNote, failure: Failure | None = None) -> Case[RenamedNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(rename_note_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_provider_rejected(value: RenamedNote, failure: Failure | None = None) -> Case[RenamedNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(rename_note_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_invalid_response(value: RenamedNote, failure: Failure | None = None) -> Case[RenamedNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(rename_note_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_defect(value: RenamedNote, failure: Failure | None = None) -> Case[RenamedNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(rename_note_defect, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_retry(failure: Failure, after_seconds: float = 0) -> Case[RenamedNote]:
    return Case.retry(failure, after_seconds)

setattr(rename_note_retry, '__module__', "dex_connectors.productboard.productboardmock")

def rename_note_renamed_default() -> Case[RenamedNote]:
    return Case.branch_result(RENAMED, RenamedNote(id='323e4567-e89b-12d3-a456-426614174000', name='Renamed note'))

setattr(rename_note_renamed_default, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_archived(value: ArchivedNote, failure: Failure | None = None) -> Case[ArchivedNote]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_note_archived, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_not_found(value: ArchivedNote, failure: Failure | None = None) -> Case[ArchivedNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(archive_note_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_provider_rejected(value: ArchivedNote, failure: Failure | None = None) -> Case[ArchivedNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_note_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_invalid_response(value: ArchivedNote, failure: Failure | None = None) -> Case[ArchivedNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(archive_note_invalid_response, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_defect(value: ArchivedNote, failure: Failure | None = None) -> Case[ArchivedNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_note_defect, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ArchivedNote]:
    return Case.retry(failure, after_seconds)

setattr(archive_note_retry, '__module__', "dex_connectors.productboard.productboardmock")

def archive_note_archived_default() -> Case[ArchivedNote]:
    return Case.branch_result(ARCHIVED, ArchivedNote(id='323e4567-e89b-12d3-a456-426614174000'))

setattr(archive_note_archived_default, '__module__', "dex_connectors.productboard.productboardmock")

def delete_note_deleted(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_note_deleted, '__module__', "dex_connectors.productboard.productboardmock")

def delete_note_not_found(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_note_not_found, '__module__', "dex_connectors.productboard.productboardmock")

def delete_note_provider_rejected(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_note_provider_rejected, '__module__', "dex_connectors.productboard.productboardmock")

def delete_note_defect(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_note_defect, '__module__', "dex_connectors.productboard.productboardmock")

def delete_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedNote]:
    return Case.retry(failure, after_seconds)

setattr(delete_note_retry, '__module__', "dex_connectors.productboard.productboardmock")

def delete_note_deleted_default() -> Case[DeletedNote]:
    return Case.branch_result(DELETED, DeletedNote(id='323e4567-e89b-12d3-a456-426614174000'))

setattr(delete_note_deleted_default, '__module__', "dex_connectors.productboard.productboardmock")


class Mock:

    def __init__(self, connection_name: str = "productboard") -> None:
        self.list_features_script: Query[ListFeaturesInput, FeaturesPage] = Query(LIST_FEATURES_DEFINITION)
        self.list_features_script.default(list_features_listed_default())
        self.get_feature_script: Query[GetFeatureInput, FeatureMetadata] = Query(GET_FEATURE_DEFINITION)
        self.get_feature_script.default(get_feature_found_default())
        self.create_feature_script: Mutation[CreateFeatureInput, FeatureMetadata] = Mutation(CREATE_FEATURE_DEFINITION)
        self.create_feature_script.default(create_feature_created_default())
        self.rename_feature_script: Mutation[RenameFeatureInput, FeatureMetadata] = Mutation(RENAME_FEATURE_DEFINITION)
        self.rename_feature_script.default(rename_feature_renamed_default())
        self.delete_feature_script: Mutation[DeleteFeatureInput, DeletedFeature] = Mutation(DELETE_FEATURE_DEFINITION)
        self.delete_feature_script.default(delete_feature_deleted_default())
        self.list_notes_script: Query[ListNotesInput, NotesPage] = Query(LIST_NOTES_DEFINITION)
        self.list_notes_script.default(list_notes_listed_default())
        self.get_note_script: Query[GetNoteInput, NoteMetadata] = Query(GET_NOTE_DEFINITION)
        self.get_note_script.default(get_note_found_default())
        self.create_text_note_script: Mutation[CreateTextNoteInput, NoteMetadata] = Mutation(CREATE_TEXT_NOTE_DEFINITION)
        self.create_text_note_script.default(create_text_note_created_default())
        self.rename_note_script: Mutation[RenameNoteInput, RenamedNote] = Mutation(RENAME_NOTE_DEFINITION)
        self.rename_note_script.default(rename_note_renamed_default())
        self.archive_note_script: Mutation[ArchiveNoteInput, ArchivedNote] = Mutation(ARCHIVE_NOTE_DEFINITION)
        self.archive_note_script.default(archive_note_archived_default())
        self.delete_note_script: Mutation[DeleteNoteInput, DeletedNote] = Mutation(DELETE_NOTE_DEFINITION)
        self.delete_note_script.default(delete_note_deleted_default())
        self._connection = new_connection_with_operations(
            list_features=self.list_features_script,
            get_feature=self.get_feature_script,
            create_feature=self.create_feature_script,
            rename_feature=self.rename_feature_script,
            delete_feature=self.delete_feature_script,
            list_notes=self.list_notes_script,
            get_note=self.get_note_script,
            create_text_note=self.create_text_note_script,
            rename_note=self.rename_note_script,
            archive_note=self.archive_note_script,
            delete_note=self.delete_note_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.productboard.productboardmock")

__all__ = [
    "Mock",
    "list_features_listed",
    "list_features_provider_rejected",
    "list_features_invalid_response",
    "list_features_defect",
    "list_features_retry",
    "list_features_listed_default",
    "get_feature_found",
    "get_feature_not_found",
    "get_feature_provider_rejected",
    "get_feature_invalid_response",
    "get_feature_defect",
    "get_feature_retry",
    "get_feature_found_default",
    "create_feature_created",
    "create_feature_provider_rejected",
    "create_feature_uncertain",
    "create_feature_defect",
    "create_feature_retry",
    "create_feature_created_default",
    "rename_feature_renamed",
    "rename_feature_not_found",
    "rename_feature_provider_rejected",
    "rename_feature_invalid_response",
    "rename_feature_defect",
    "rename_feature_retry",
    "rename_feature_renamed_default",
    "delete_feature_deleted",
    "delete_feature_not_found",
    "delete_feature_provider_rejected",
    "delete_feature_defect",
    "delete_feature_retry",
    "delete_feature_deleted_default",
    "list_notes_listed",
    "list_notes_provider_rejected",
    "list_notes_invalid_response",
    "list_notes_defect",
    "list_notes_retry",
    "list_notes_listed_default",
    "get_note_found",
    "get_note_not_found",
    "get_note_provider_rejected",
    "get_note_invalid_response",
    "get_note_defect",
    "get_note_retry",
    "get_note_found_default",
    "create_text_note_created",
    "create_text_note_provider_rejected",
    "create_text_note_uncertain",
    "create_text_note_defect",
    "create_text_note_retry",
    "create_text_note_created_default",
    "rename_note_renamed",
    "rename_note_not_found",
    "rename_note_provider_rejected",
    "rename_note_invalid_response",
    "rename_note_defect",
    "rename_note_retry",
    "rename_note_renamed_default",
    "archive_note_archived",
    "archive_note_not_found",
    "archive_note_provider_rejected",
    "archive_note_invalid_response",
    "archive_note_defect",
    "archive_note_retry",
    "archive_note_archived_default",
    "delete_note_deleted",
    "delete_note_not_found",
    "delete_note_provider_rejected",
    "delete_note_defect",
    "delete_note_retry",
    "delete_note_deleted_default",
]
