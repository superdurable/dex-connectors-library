# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateFormInput, CreateSubmissionInput, FormMetadata, FormsPage, GetFormInput, GetSubmissionInput, ListFormSubmissionsInput, ListFormsInput, SubmissionMetadata, SubmissionsPage, UpdateFormTitleInput, UpdateSubmissionInput, WriteResult
from .definitions import CONNECTOR_ID, CREATED, CREATE_FORM_DEFINITION, CREATE_SUBMISSION_DEFINITION, DEFECT, DELETED, DELETE_FORM_DEFINITION, DELETE_SUBMISSION_DEFINITION, FOUND, GET_FORM_DEFINITION, GET_SUBMISSION_DEFINITION, INVALID_RESPONSE, LISTED, LIST_FORMS_DEFINITION, LIST_FORM_SUBMISSIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_FORM_TITLE_DEFINITION, UPDATE_SUBMISSION_DEFINITION

def list_forms_listed(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_forms_listed, '__module__', "dex_connectors.jotform.jotformmock")

def list_forms_provider_rejected(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_forms_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def list_forms_invalid_response(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_forms_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def list_forms_defect(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_forms_defect, '__module__', "dex_connectors.jotform.jotformmock")

def list_forms_retry(failure: Failure, after_seconds: float = 0) -> Case[FormsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_forms_retry, '__module__', "dex_connectors.jotform.jotformmock")

def list_forms_listed_default() -> Case[FormsPage]:
    return Case.branch_result(LISTED, FormsPage(forms=(FormMetadata(id='241234567890123', title='Contact request', status='ENABLED'),), offset=0, limit=20))

setattr(list_forms_listed_default, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_found(value: SubmissionMetadata, failure: Failure | None = None) -> Case[SubmissionMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_submission_found, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_not_found(value: SubmissionMetadata, failure: Failure | None = None) -> Case[SubmissionMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_submission_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_provider_rejected(value: SubmissionMetadata, failure: Failure | None = None) -> Case[SubmissionMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_submission_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_invalid_response(value: SubmissionMetadata, failure: Failure | None = None) -> Case[SubmissionMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_submission_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_defect(value: SubmissionMetadata, failure: Failure | None = None) -> Case[SubmissionMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_submission_defect, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_retry(failure: Failure, after_seconds: float = 0) -> Case[SubmissionMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_submission_retry, '__module__', "dex_connectors.jotform.jotformmock")

def get_submission_found_default() -> Case[SubmissionMetadata]:
    return Case.branch_result(FOUND, SubmissionMetadata(id='241234567890123456', form_id='241234567890123', status='ACTIVE', created_at='2026-11-07 10:00:00'))

setattr(get_submission_found_default, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_found(value: FormMetadata, failure: Failure | None = None) -> Case[FormMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_form_found, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_not_found(value: FormMetadata, failure: Failure | None = None) -> Case[FormMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_form_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_provider_rejected(value: FormMetadata, failure: Failure | None = None) -> Case[FormMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_form_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_invalid_response(value: FormMetadata, failure: Failure | None = None) -> Case[FormMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_form_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_defect(value: FormMetadata, failure: Failure | None = None) -> Case[FormMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_form_defect, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_retry(failure: Failure, after_seconds: float = 0) -> Case[FormMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_form_retry, '__module__', "dex_connectors.jotform.jotformmock")

def get_form_found_default() -> Case[FormMetadata]:
    return Case.branch_result(FOUND, FormMetadata(id='241234567890123', title='Contact request', status='ENABLED'))

setattr(get_form_found_default, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_listed(value: SubmissionsPage, failure: Failure | None = None) -> Case[SubmissionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_form_submissions_listed, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_not_found(value: SubmissionsPage, failure: Failure | None = None) -> Case[SubmissionsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_form_submissions_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_provider_rejected(value: SubmissionsPage, failure: Failure | None = None) -> Case[SubmissionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_form_submissions_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_invalid_response(value: SubmissionsPage, failure: Failure | None = None) -> Case[SubmissionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_form_submissions_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_defect(value: SubmissionsPage, failure: Failure | None = None) -> Case[SubmissionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_form_submissions_defect, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_retry(failure: Failure, after_seconds: float = 0) -> Case[SubmissionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_form_submissions_retry, '__module__', "dex_connectors.jotform.jotformmock")

def list_form_submissions_listed_default() -> Case[SubmissionsPage]:
    return Case.branch_result(LISTED, SubmissionsPage(submissions=(SubmissionMetadata(id='456', form_id='123', status='ACTIVE', created_at='2026-01-01 00:00:00'),), offset=0, limit=20))

setattr(list_form_submissions_listed_default, '__module__', "dex_connectors.jotform.jotformmock")

def create_form_created(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_form_created, '__module__', "dex_connectors.jotform.jotformmock")

def create_form_provider_rejected(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_form_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def create_form_uncertain(value: WriteResult, failure: Failure) -> Case[WriteResult]:
    return Case.uncertain(value, failure)

setattr(create_form_uncertain, '__module__', "dex_connectors.jotform.jotformmock")

def create_form_defect(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_form_defect, '__module__', "dex_connectors.jotform.jotformmock")

def create_form_retry(failure: Failure, after_seconds: float = 0) -> Case[WriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_form_retry, '__module__', "dex_connectors.jotform.jotformmock")

def create_form_created_default() -> Case[WriteResult]:
    return Case.branch_result(CREATED, WriteResult(id='123', accepted=True))

setattr(create_form_created_default, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_updated(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_form_title_updated, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_not_found(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_form_title_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_provider_rejected(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_form_title_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_invalid_response(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_form_title_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_defect(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_form_title_defect, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_retry(failure: Failure, after_seconds: float = 0) -> Case[WriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_form_title_retry, '__module__', "dex_connectors.jotform.jotformmock")

def update_form_title_updated_default() -> Case[WriteResult]:
    return Case.branch_result(UPDATED, WriteResult(id='123', accepted=True))

setattr(update_form_title_updated_default, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_deleted(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_form_deleted, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_not_found(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_form_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_provider_rejected(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_form_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_invalid_response(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_form_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_defect(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_form_defect, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_retry(failure: Failure, after_seconds: float = 0) -> Case[WriteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_form_retry, '__module__', "dex_connectors.jotform.jotformmock")

def delete_form_deleted_default() -> Case[WriteResult]:
    return Case.branch_result(DELETED, WriteResult(id='123', accepted=True))

setattr(delete_form_deleted_default, '__module__', "dex_connectors.jotform.jotformmock")

def create_submission_created(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_submission_created, '__module__', "dex_connectors.jotform.jotformmock")

def create_submission_provider_rejected(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_submission_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def create_submission_uncertain(value: WriteResult, failure: Failure) -> Case[WriteResult]:
    return Case.uncertain(value, failure)

setattr(create_submission_uncertain, '__module__', "dex_connectors.jotform.jotformmock")

def create_submission_defect(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_submission_defect, '__module__', "dex_connectors.jotform.jotformmock")

def create_submission_retry(failure: Failure, after_seconds: float = 0) -> Case[WriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_submission_retry, '__module__', "dex_connectors.jotform.jotformmock")

def create_submission_created_default() -> Case[WriteResult]:
    return Case.branch_result(CREATED, WriteResult(id='456', accepted=True))

setattr(create_submission_created_default, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_updated(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_submission_updated, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_not_found(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_submission_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_provider_rejected(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_submission_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_invalid_response(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_submission_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_defect(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_submission_defect, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_retry(failure: Failure, after_seconds: float = 0) -> Case[WriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_submission_retry, '__module__', "dex_connectors.jotform.jotformmock")

def update_submission_updated_default() -> Case[WriteResult]:
    return Case.branch_result(UPDATED, WriteResult(id='456', accepted=True))

setattr(update_submission_updated_default, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_deleted(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_submission_deleted, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_not_found(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_submission_not_found, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_provider_rejected(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_submission_provider_rejected, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_invalid_response(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_submission_invalid_response, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_defect(value: WriteResult, failure: Failure | None = None) -> Case[WriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_submission_defect, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_retry(failure: Failure, after_seconds: float = 0) -> Case[WriteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_submission_retry, '__module__', "dex_connectors.jotform.jotformmock")

def delete_submission_deleted_default() -> Case[WriteResult]:
    return Case.branch_result(DELETED, WriteResult(id='456', accepted=True))

setattr(delete_submission_deleted_default, '__module__', "dex_connectors.jotform.jotformmock")


class Mock:

    def __init__(self, connection_name: str = "jotform") -> None:
        self.list_forms_script: Query[ListFormsInput, FormsPage] = Query(LIST_FORMS_DEFINITION)
        self.list_forms_script.default(list_forms_listed_default())
        self.get_submission_script: Query[GetSubmissionInput, SubmissionMetadata] = Query(GET_SUBMISSION_DEFINITION)
        self.get_submission_script.default(get_submission_found_default())
        self.get_form_script: Query[GetFormInput, FormMetadata] = Query(GET_FORM_DEFINITION)
        self.get_form_script.default(get_form_found_default())
        self.list_form_submissions_script: Query[ListFormSubmissionsInput, SubmissionsPage] = Query(LIST_FORM_SUBMISSIONS_DEFINITION)
        self.list_form_submissions_script.default(list_form_submissions_listed_default())
        self.create_form_script: Mutation[CreateFormInput, WriteResult] = Mutation(CREATE_FORM_DEFINITION)
        self.create_form_script.default(create_form_created_default())
        self.update_form_title_script: Mutation[UpdateFormTitleInput, WriteResult] = Mutation(UPDATE_FORM_TITLE_DEFINITION)
        self.update_form_title_script.default(update_form_title_updated_default())
        self.delete_form_script: Mutation[GetFormInput, WriteResult] = Mutation(DELETE_FORM_DEFINITION)
        self.delete_form_script.default(delete_form_deleted_default())
        self.create_submission_script: Mutation[CreateSubmissionInput, WriteResult] = Mutation(CREATE_SUBMISSION_DEFINITION)
        self.create_submission_script.default(create_submission_created_default())
        self.update_submission_script: Mutation[UpdateSubmissionInput, WriteResult] = Mutation(UPDATE_SUBMISSION_DEFINITION)
        self.update_submission_script.default(update_submission_updated_default())
        self.delete_submission_script: Mutation[GetSubmissionInput, WriteResult] = Mutation(DELETE_SUBMISSION_DEFINITION)
        self.delete_submission_script.default(delete_submission_deleted_default())
        self._connection = new_connection_with_operations(
            list_forms=self.list_forms_script,
            get_submission=self.get_submission_script,
            get_form=self.get_form_script,
            list_form_submissions=self.list_form_submissions_script,
            create_form=self.create_form_script,
            update_form_title=self.update_form_title_script,
            delete_form=self.delete_form_script,
            create_submission=self.create_submission_script,
            update_submission=self.update_submission_script,
            delete_submission=self.delete_submission_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.jotform.jotformmock")

__all__ = [
    "Mock",
    "list_forms_listed",
    "list_forms_provider_rejected",
    "list_forms_invalid_response",
    "list_forms_defect",
    "list_forms_retry",
    "list_forms_listed_default",
    "get_submission_found",
    "get_submission_not_found",
    "get_submission_provider_rejected",
    "get_submission_invalid_response",
    "get_submission_defect",
    "get_submission_retry",
    "get_submission_found_default",
    "get_form_found",
    "get_form_not_found",
    "get_form_provider_rejected",
    "get_form_invalid_response",
    "get_form_defect",
    "get_form_retry",
    "get_form_found_default",
    "list_form_submissions_listed",
    "list_form_submissions_not_found",
    "list_form_submissions_provider_rejected",
    "list_form_submissions_invalid_response",
    "list_form_submissions_defect",
    "list_form_submissions_retry",
    "list_form_submissions_listed_default",
    "create_form_created",
    "create_form_provider_rejected",
    "create_form_uncertain",
    "create_form_defect",
    "create_form_retry",
    "create_form_created_default",
    "update_form_title_updated",
    "update_form_title_not_found",
    "update_form_title_provider_rejected",
    "update_form_title_invalid_response",
    "update_form_title_defect",
    "update_form_title_retry",
    "update_form_title_updated_default",
    "delete_form_deleted",
    "delete_form_not_found",
    "delete_form_provider_rejected",
    "delete_form_invalid_response",
    "delete_form_defect",
    "delete_form_retry",
    "delete_form_deleted_default",
    "create_submission_created",
    "create_submission_provider_rejected",
    "create_submission_uncertain",
    "create_submission_defect",
    "create_submission_retry",
    "create_submission_created_default",
    "update_submission_updated",
    "update_submission_not_found",
    "update_submission_provider_rejected",
    "update_submission_invalid_response",
    "update_submission_defect",
    "update_submission_retry",
    "update_submission_updated_default",
    "delete_submission_deleted",
    "delete_submission_not_found",
    "delete_submission_provider_rejected",
    "delete_submission_invalid_response",
    "delete_submission_defect",
    "delete_submission_retry",
    "delete_submission_deleted_default",
]
