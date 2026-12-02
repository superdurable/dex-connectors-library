# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateInterviewInput, CreateNoteInput, CreateOpportunityInput, CreatePostingInput, CreateUserInput, CreatedOpportunity, DeleteInterviewInput, DeleteNoteInput, GetInterviewInput, GetNoteInput, GetOpportunityInput, GetPostingInput, GetUserInput, InterviewIdentity, InterviewSummary, InterviewsPage, ListInterviewsInput, ListNotesInput, ListOpportunitiesInput, ListPostingsInput, ListUsersInput, NoteIdentity, NoteSummary, NotesPage, OpportunitiesPage, OpportunityArchiveState, OpportunityStage, Posting, PostingsPage, SetOpportunityArchiveStateInput, SetUserActivationInput, UpdateInterviewInput, UpdateNoteInput, UpdateOpportunityStageInput, UpdatePostingInput, UpdateUserInput, UserSummary, UsersPage
from .definitions import CONNECTOR_ID, CREATED, CREATE_INTERVIEW_DEFINITION, CREATE_NOTE_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_POSTING_DEFINITION, CREATE_USER_DEFINITION, DEACTIVATE_USER_DEFINITION, DEFECT, DELETED, DELETE_INTERVIEW_DEFINITION, DELETE_NOTE_DEFINITION, FOUND, GET_INTERVIEW_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_POSTING_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_INTERVIEWS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_POSTINGS_DEFINITION, LIST_USERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REACTIVATE_USER_DEFINITION, SET_OPPORTUNITY_ARCHIVE_STATE_DEFINITION, UNCERTAIN, UPDATED, UPDATE_INTERVIEW_DEFINITION, UPDATE_NOTE_DEFINITION, UPDATE_OPPORTUNITY_STAGE_DEFINITION, UPDATE_POSTING_DEFINITION, UPDATE_USER_DEFINITION

def list_opportunities_listed(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_opportunities_listed, '__module__', "dex_connectors.lever.levermock")

def list_opportunities_provider_rejected(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_opportunities_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def list_opportunities_invalid_response(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_opportunities_invalid_response, '__module__', "dex_connectors.lever.levermock")

def list_opportunities_defect(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_opportunities_defect, '__module__', "dex_connectors.lever.levermock")

def list_opportunities_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunitiesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_opportunities_retry, '__module__', "dex_connectors.lever.levermock")

def list_opportunities_listed_default() -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, OpportunitiesPage(opportunities=(OpportunityStage(id='250d8f03-738a-4bba-a671-8a3d73477145', name='Sample Candidate', stage='00922a60-7c15-422b-b086-f62000824fd7'),), next_offset=''))

setattr(list_opportunities_listed_default, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_found(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_opportunity_found, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_not_found(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_opportunity_not_found, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_provider_rejected(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_opportunity_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_invalid_response(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_opportunity_invalid_response, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_defect(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_opportunity_defect, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityStage]:
    return Case.retry(failure, after_seconds)

setattr(get_opportunity_retry, '__module__', "dex_connectors.lever.levermock")

def get_opportunity_found_default() -> Case[OpportunityStage]:
    return Case.branch_result(FOUND, OpportunityStage(id='250d8f03-738a-4bba-a671-8a3d73477145', name='Sample Candidate', stage='00922a60-7c15-422b-b086-f62000824fd7'))

setattr(get_opportunity_found_default, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_updated(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_opportunity_stage_updated, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_not_found(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_opportunity_stage_not_found, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_provider_rejected(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_opportunity_stage_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_invalid_response(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_opportunity_stage_invalid_response, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_defect(value: OpportunityStage, failure: Failure | None = None) -> Case[OpportunityStage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_opportunity_stage_defect, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityStage]:
    return Case.retry(failure, after_seconds)

setattr(update_opportunity_stage_retry, '__module__', "dex_connectors.lever.levermock")

def update_opportunity_stage_updated_default() -> Case[OpportunityStage]:
    return Case.branch_result(UPDATED, OpportunityStage(id='250d8f03-738a-4bba-a671-8a3d73477145', name='Sample Candidate', stage='00922a60-7c15-422b-b086-f62000824fd7'))

setattr(update_opportunity_stage_updated_default, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_updated(value: OpportunityArchiveState, failure: Failure | None = None) -> Case[OpportunityArchiveState]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_opportunity_archive_state_updated, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_not_found(value: OpportunityArchiveState, failure: Failure | None = None) -> Case[OpportunityArchiveState]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(set_opportunity_archive_state_not_found, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_provider_rejected(value: OpportunityArchiveState, failure: Failure | None = None) -> Case[OpportunityArchiveState]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_opportunity_archive_state_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_invalid_response(value: OpportunityArchiveState, failure: Failure | None = None) -> Case[OpportunityArchiveState]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_opportunity_archive_state_invalid_response, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_defect(value: OpportunityArchiveState, failure: Failure | None = None) -> Case[OpportunityArchiveState]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_opportunity_archive_state_defect, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityArchiveState]:
    return Case.retry(failure, after_seconds)

setattr(set_opportunity_archive_state_retry, '__module__', "dex_connectors.lever.levermock")

def set_opportunity_archive_state_archived_default() -> Case[OpportunityArchiveState]:
    return Case.branch_result(UPDATED, OpportunityArchiveState(opportunity_id='250d8f03-738a-4bba-a671-8a3d73477145', archived=True, reason_id='63dd55b2-a99f-4e7b-985f-22c7bf80ab42'))

setattr(set_opportunity_archive_state_archived_default, '__module__', "dex_connectors.lever.levermock")

def create_opportunity_created(value: CreatedOpportunity, failure: Failure | None = None) -> Case[CreatedOpportunity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_opportunity_created, '__module__', "dex_connectors.lever.levermock")

def create_opportunity_provider_rejected(value: CreatedOpportunity, failure: Failure | None = None) -> Case[CreatedOpportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_opportunity_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def create_opportunity_uncertain(value: CreatedOpportunity, failure: Failure) -> Case[CreatedOpportunity]:
    return Case.uncertain(value, failure)

setattr(create_opportunity_uncertain, '__module__', "dex_connectors.lever.levermock")

def create_opportunity_defect(value: CreatedOpportunity, failure: Failure | None = None) -> Case[CreatedOpportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_opportunity_defect, '__module__', "dex_connectors.lever.levermock")

def create_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedOpportunity]:
    return Case.retry(failure, after_seconds)

setattr(create_opportunity_retry, '__module__', "dex_connectors.lever.levermock")

def create_opportunity_created_default() -> Case[CreatedOpportunity]:
    return Case.branch_result(CREATED, CreatedOpportunity(id='250d8f03-738a-4bba-a671-8a3d73477145'))

setattr(create_opportunity_created_default, '__module__', "dex_connectors.lever.levermock")

def get_posting_found(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_posting_found, '__module__', "dex_connectors.lever.levermock")

def get_posting_not_found(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_posting_not_found, '__module__', "dex_connectors.lever.levermock")

def get_posting_provider_rejected(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_posting_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def get_posting_invalid_response(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_posting_invalid_response, '__module__', "dex_connectors.lever.levermock")

def get_posting_defect(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_posting_defect, '__module__', "dex_connectors.lever.levermock")

def get_posting_retry(failure: Failure, after_seconds: float = 0) -> Case[Posting]:
    return Case.retry(failure, after_seconds)

setattr(get_posting_retry, '__module__', "dex_connectors.lever.levermock")

def get_posting_found_default() -> Case[Posting]:
    return Case.branch_result(FOUND, Posting(id='f2f01e16-27f8-4711-a728-7d49499795a0', title='Infrastructure Engineer', state='draft'))

setattr(get_posting_found_default, '__module__', "dex_connectors.lever.levermock")

def list_postings_listed(value: PostingsPage, failure: Failure | None = None) -> Case[PostingsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_postings_listed, '__module__', "dex_connectors.lever.levermock")

def list_postings_provider_rejected(value: PostingsPage, failure: Failure | None = None) -> Case[PostingsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_postings_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def list_postings_invalid_response(value: PostingsPage, failure: Failure | None = None) -> Case[PostingsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_postings_invalid_response, '__module__', "dex_connectors.lever.levermock")

def list_postings_defect(value: PostingsPage, failure: Failure | None = None) -> Case[PostingsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_postings_defect, '__module__', "dex_connectors.lever.levermock")

def list_postings_retry(failure: Failure, after_seconds: float = 0) -> Case[PostingsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_postings_retry, '__module__', "dex_connectors.lever.levermock")

def list_postings_listed_default() -> Case[PostingsPage]:
    return Case.branch_result(LISTED, PostingsPage(postings=(Posting(id='f2f01e16-27f8-4711-a728-7d49499795a0', title='Infrastructure Engineer', state='draft'),)))

setattr(list_postings_listed_default, '__module__', "dex_connectors.lever.levermock")

def create_posting_created(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_posting_created, '__module__', "dex_connectors.lever.levermock")

def create_posting_provider_rejected(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_posting_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def create_posting_uncertain(value: Posting, failure: Failure) -> Case[Posting]:
    return Case.uncertain(value, failure)

setattr(create_posting_uncertain, '__module__', "dex_connectors.lever.levermock")

def create_posting_defect(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_posting_defect, '__module__', "dex_connectors.lever.levermock")

def create_posting_retry(failure: Failure, after_seconds: float = 0) -> Case[Posting]:
    return Case.retry(failure, after_seconds)

setattr(create_posting_retry, '__module__', "dex_connectors.lever.levermock")

def create_posting_created_default() -> Case[Posting]:
    return Case.branch_result(CREATED, Posting(id='f2f01e16-27f8-4711-a728-7d49499795a0', title='Infrastructure Engineer', state='draft'))

setattr(create_posting_created_default, '__module__', "dex_connectors.lever.levermock")

def update_posting_updated(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_posting_updated, '__module__', "dex_connectors.lever.levermock")

def update_posting_not_found(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_posting_not_found, '__module__', "dex_connectors.lever.levermock")

def update_posting_provider_rejected(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_posting_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def update_posting_defect(value: Posting, failure: Failure | None = None) -> Case[Posting]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_posting_defect, '__module__', "dex_connectors.lever.levermock")

def update_posting_retry(failure: Failure, after_seconds: float = 0) -> Case[Posting]:
    return Case.retry(failure, after_seconds)

setattr(update_posting_retry, '__module__', "dex_connectors.lever.levermock")

def update_posting_updated_default() -> Case[Posting]:
    return Case.branch_result(UPDATED, Posting(id='f2f01e16-27f8-4711-a728-7d49499795a0', title='Infrastructure Engineer', state='draft'))

setattr(update_posting_updated_default, '__module__', "dex_connectors.lever.levermock")

def get_note_found(value: NoteSummary, failure: Failure | None = None) -> Case[NoteSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_note_found, '__module__', "dex_connectors.lever.levermock")

def get_note_not_found(value: NoteSummary, failure: Failure | None = None) -> Case[NoteSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_note_not_found, '__module__', "dex_connectors.lever.levermock")

def get_note_provider_rejected(value: NoteSummary, failure: Failure | None = None) -> Case[NoteSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_note_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def get_note_invalid_response(value: NoteSummary, failure: Failure | None = None) -> Case[NoteSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_note_invalid_response, '__module__', "dex_connectors.lever.levermock")

def get_note_defect(value: NoteSummary, failure: Failure | None = None) -> Case[NoteSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_note_defect, '__module__', "dex_connectors.lever.levermock")

def get_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_note_retry, '__module__', "dex_connectors.lever.levermock")

def get_note_found_default() -> Case[NoteSummary]:
    return Case.branch_result(FOUND, NoteSummary(id='b1dbbcfe-281c-46a0-8f51-57049158d3f3', created_at=1420312438111, comment_count=1))

setattr(get_note_found_default, '__module__', "dex_connectors.lever.levermock")

def list_notes_listed(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_notes_listed, '__module__', "dex_connectors.lever.levermock")

def list_notes_provider_rejected(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_notes_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def list_notes_invalid_response(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_notes_invalid_response, '__module__', "dex_connectors.lever.levermock")

def list_notes_defect(value: NotesPage, failure: Failure | None = None) -> Case[NotesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_notes_defect, '__module__', "dex_connectors.lever.levermock")

def list_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[NotesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_notes_retry, '__module__', "dex_connectors.lever.levermock")

def list_notes_listed_default() -> Case[NotesPage]:
    return Case.branch_result(LISTED, NotesPage(notes=(NoteSummary(id='b1dbbcfe-281c-46a0-8f51-57049158d3f3', created_at=1420312438111, comment_count=1),)))

setattr(list_notes_listed_default, '__module__', "dex_connectors.lever.levermock")

def create_note_created(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_note_created, '__module__', "dex_connectors.lever.levermock")

def create_note_provider_rejected(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_note_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def create_note_uncertain(value: NoteIdentity, failure: Failure) -> Case[NoteIdentity]:
    return Case.uncertain(value, failure)

setattr(create_note_uncertain, '__module__', "dex_connectors.lever.levermock")

def create_note_defect(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_note_defect, '__module__', "dex_connectors.lever.levermock")

def create_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_note_retry, '__module__', "dex_connectors.lever.levermock")

def create_note_created_default() -> Case[NoteIdentity]:
    return Case.branch_result(CREATED, NoteIdentity(id='b1dbbcfe-281c-46a0-8f51-57049158d3f3'))

setattr(create_note_created_default, '__module__', "dex_connectors.lever.levermock")

def update_note_updated(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_note_updated, '__module__', "dex_connectors.lever.levermock")

def update_note_not_found(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_note_not_found, '__module__', "dex_connectors.lever.levermock")

def update_note_provider_rejected(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_note_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def update_note_defect(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_note_defect, '__module__', "dex_connectors.lever.levermock")

def update_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteIdentity]:
    return Case.retry(failure, after_seconds)

setattr(update_note_retry, '__module__', "dex_connectors.lever.levermock")

def update_note_updated_default() -> Case[NoteIdentity]:
    return Case.branch_result(UPDATED, NoteIdentity(id='b1dbbcfe-281c-46a0-8f51-57049158d3f3'))

setattr(update_note_updated_default, '__module__', "dex_connectors.lever.levermock")

def delete_note_deleted(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_note_deleted, '__module__', "dex_connectors.lever.levermock")

def delete_note_provider_rejected(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_note_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def delete_note_defect(value: NoteIdentity, failure: Failure | None = None) -> Case[NoteIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_note_defect, '__module__', "dex_connectors.lever.levermock")

def delete_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_note_retry, '__module__', "dex_connectors.lever.levermock")

def delete_note_deleted_default() -> Case[NoteIdentity]:
    return Case.branch_result(DELETED, NoteIdentity(id='b1dbbcfe-281c-46a0-8f51-57049158d3f3'))

setattr(delete_note_deleted_default, '__module__', "dex_connectors.lever.levermock")

def get_interview_found(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_interview_found, '__module__', "dex_connectors.lever.levermock")

def get_interview_not_found(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_interview_not_found, '__module__', "dex_connectors.lever.levermock")

def get_interview_provider_rejected(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_interview_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def get_interview_invalid_response(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_interview_invalid_response, '__module__', "dex_connectors.lever.levermock")

def get_interview_defect(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_interview_defect, '__module__', "dex_connectors.lever.levermock")

def get_interview_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_interview_retry, '__module__', "dex_connectors.lever.levermock")

def get_interview_found_default() -> Case[InterviewSummary]:
    return Case.branch_result(FOUND, InterviewSummary(id='6ff55c8e-fe04-4eb4-835a-630b1c0da421', panel_id='fdb313e8-13c5-47de-9e51-6a21a4d76ff6', date=1794906000000, duration_minutes=30))

setattr(get_interview_found_default, '__module__', "dex_connectors.lever.levermock")

def list_interviews_listed(value: InterviewsPage, failure: Failure | None = None) -> Case[InterviewsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_interviews_listed, '__module__', "dex_connectors.lever.levermock")

def list_interviews_provider_rejected(value: InterviewsPage, failure: Failure | None = None) -> Case[InterviewsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_interviews_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def list_interviews_invalid_response(value: InterviewsPage, failure: Failure | None = None) -> Case[InterviewsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_interviews_invalid_response, '__module__', "dex_connectors.lever.levermock")

def list_interviews_defect(value: InterviewsPage, failure: Failure | None = None) -> Case[InterviewsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_interviews_defect, '__module__', "dex_connectors.lever.levermock")

def list_interviews_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_interviews_retry, '__module__', "dex_connectors.lever.levermock")

def list_interviews_listed_default() -> Case[InterviewsPage]:
    return Case.branch_result(LISTED, InterviewsPage(interviews=(InterviewSummary(id='6ff55c8e-fe04-4eb4-835a-630b1c0da421', panel_id='fdb313e8-13c5-47de-9e51-6a21a4d76ff6', date=1794906000000, duration_minutes=30),)))

setattr(list_interviews_listed_default, '__module__', "dex_connectors.lever.levermock")

def create_interview_created(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_interview_created, '__module__', "dex_connectors.lever.levermock")

def create_interview_provider_rejected(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_interview_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def create_interview_uncertain(value: InterviewSummary, failure: Failure) -> Case[InterviewSummary]:
    return Case.uncertain(value, failure)

setattr(create_interview_uncertain, '__module__', "dex_connectors.lever.levermock")

def create_interview_defect(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_interview_defect, '__module__', "dex_connectors.lever.levermock")

def create_interview_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_interview_retry, '__module__', "dex_connectors.lever.levermock")

def create_interview_created_default() -> Case[InterviewSummary]:
    return Case.branch_result(CREATED, InterviewSummary(id='6ff55c8e-fe04-4eb4-835a-630b1c0da421', panel_id='fdb313e8-13c5-47de-9e51-6a21a4d76ff6', date=1794906000000, duration_minutes=30))

setattr(create_interview_created_default, '__module__', "dex_connectors.lever.levermock")

def update_interview_updated(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_interview_updated, '__module__', "dex_connectors.lever.levermock")

def update_interview_not_found(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_interview_not_found, '__module__', "dex_connectors.lever.levermock")

def update_interview_provider_rejected(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_interview_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def update_interview_defect(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_interview_defect, '__module__', "dex_connectors.lever.levermock")

def update_interview_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_interview_retry, '__module__', "dex_connectors.lever.levermock")

def update_interview_updated_default() -> Case[InterviewSummary]:
    return Case.branch_result(UPDATED, InterviewSummary(id='6ff55c8e-fe04-4eb4-835a-630b1c0da421', panel_id='fdb313e8-13c5-47de-9e51-6a21a4d76ff6', date=1794906000000, duration_minutes=30))

setattr(update_interview_updated_default, '__module__', "dex_connectors.lever.levermock")

def delete_interview_deleted(value: InterviewIdentity, failure: Failure | None = None) -> Case[InterviewIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_interview_deleted, '__module__', "dex_connectors.lever.levermock")

def delete_interview_provider_rejected(value: InterviewIdentity, failure: Failure | None = None) -> Case[InterviewIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_interview_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def delete_interview_defect(value: InterviewIdentity, failure: Failure | None = None) -> Case[InterviewIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_interview_defect, '__module__', "dex_connectors.lever.levermock")

def delete_interview_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_interview_retry, '__module__', "dex_connectors.lever.levermock")

def delete_interview_deleted_default() -> Case[InterviewIdentity]:
    return Case.branch_result(DELETED, InterviewIdentity(id='6ff55c8e-fe04-4eb4-835a-630b1c0da421'))

setattr(delete_interview_deleted_default, '__module__', "dex_connectors.lever.levermock")

def get_user_found(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.lever.levermock")

def get_user_not_found(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.lever.levermock")

def get_user_provider_rejected(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def get_user_invalid_response(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.lever.levermock")

def get_user_defect(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.lever.levermock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.lever.levermock")

def get_user_found_default() -> Case[UserSummary]:
    return Case.branch_result(FOUND, UserSummary(id='8d49b010-cc6a-4f40-ace5-e86061c677ed', access_role='interviewer', active=True))

setattr(get_user_found_default, '__module__', "dex_connectors.lever.levermock")

def list_users_listed(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_users_listed, '__module__', "dex_connectors.lever.levermock")

def list_users_provider_rejected(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_users_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def list_users_invalid_response(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_users_invalid_response, '__module__', "dex_connectors.lever.levermock")

def list_users_defect(value: UsersPage, failure: Failure | None = None) -> Case[UsersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_users_defect, '__module__', "dex_connectors.lever.levermock")

def list_users_retry(failure: Failure, after_seconds: float = 0) -> Case[UsersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_users_retry, '__module__', "dex_connectors.lever.levermock")

def list_users_listed_default() -> Case[UsersPage]:
    return Case.branch_result(LISTED, UsersPage(users=(UserSummary(id='8d49b010-cc6a-4f40-ace5-e86061c677ed', access_role='interviewer', active=True),)))

setattr(list_users_listed_default, '__module__', "dex_connectors.lever.levermock")

def create_user_created(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_user_created, '__module__', "dex_connectors.lever.levermock")

def create_user_provider_rejected(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_user_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def create_user_uncertain(value: UserSummary, failure: Failure) -> Case[UserSummary]:
    return Case.uncertain(value, failure)

setattr(create_user_uncertain, '__module__', "dex_connectors.lever.levermock")

def create_user_defect(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_user_defect, '__module__', "dex_connectors.lever.levermock")

def create_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_user_retry, '__module__', "dex_connectors.lever.levermock")

def create_user_created_default() -> Case[UserSummary]:
    return Case.branch_result(CREATED, UserSummary(id='8d49b010-cc6a-4f40-ace5-e86061c677ed', access_role='interviewer', active=True))

setattr(create_user_created_default, '__module__', "dex_connectors.lever.levermock")

def update_user_updated(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_user_updated, '__module__', "dex_connectors.lever.levermock")

def update_user_not_found(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_user_not_found, '__module__', "dex_connectors.lever.levermock")

def update_user_provider_rejected(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_user_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def update_user_defect(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_user_defect, '__module__', "dex_connectors.lever.levermock")

def update_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_user_retry, '__module__', "dex_connectors.lever.levermock")

def update_user_updated_default() -> Case[UserSummary]:
    return Case.branch_result(UPDATED, UserSummary(id='8d49b010-cc6a-4f40-ace5-e86061c677ed', access_role='interviewer', active=True))

setattr(update_user_updated_default, '__module__', "dex_connectors.lever.levermock")

def deactivate_user_updated(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(deactivate_user_updated, '__module__', "dex_connectors.lever.levermock")

def deactivate_user_not_found(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(deactivate_user_not_found, '__module__', "dex_connectors.lever.levermock")

def deactivate_user_provider_rejected(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(deactivate_user_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def deactivate_user_defect(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(deactivate_user_defect, '__module__', "dex_connectors.lever.levermock")

def deactivate_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserSummary]:
    return Case.retry(failure, after_seconds)

setattr(deactivate_user_retry, '__module__', "dex_connectors.lever.levermock")

def deactivate_user_updated_default() -> Case[UserSummary]:
    return Case.branch_result(UPDATED, UserSummary(id='8d49b010-cc6a-4f40-ace5-e86061c677ed', access_role='interviewer', active=False))

setattr(deactivate_user_updated_default, '__module__', "dex_connectors.lever.levermock")

def reactivate_user_updated(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(reactivate_user_updated, '__module__', "dex_connectors.lever.levermock")

def reactivate_user_not_found(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(reactivate_user_not_found, '__module__', "dex_connectors.lever.levermock")

def reactivate_user_provider_rejected(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reactivate_user_provider_rejected, '__module__', "dex_connectors.lever.levermock")

def reactivate_user_defect(value: UserSummary, failure: Failure | None = None) -> Case[UserSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reactivate_user_defect, '__module__', "dex_connectors.lever.levermock")

def reactivate_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserSummary]:
    return Case.retry(failure, after_seconds)

setattr(reactivate_user_retry, '__module__', "dex_connectors.lever.levermock")

def reactivate_user_updated_default() -> Case[UserSummary]:
    return Case.branch_result(UPDATED, UserSummary(id='8d49b010-cc6a-4f40-ace5-e86061c677ed', access_role='interviewer', active=True))

setattr(reactivate_user_updated_default, '__module__', "dex_connectors.lever.levermock")


class Mock:

    def __init__(self, connection_name: str = "lever") -> None:
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunitiesPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.get_opportunity_script: Query[GetOpportunityInput, OpportunityStage] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.update_opportunity_stage_script: Mutation[UpdateOpportunityStageInput, OpportunityStage] = Mutation(UPDATE_OPPORTUNITY_STAGE_DEFINITION)
        self.update_opportunity_stage_script.default(update_opportunity_stage_updated_default())
        self.set_opportunity_archive_state_script: Mutation[SetOpportunityArchiveStateInput, OpportunityArchiveState] = Mutation(SET_OPPORTUNITY_ARCHIVE_STATE_DEFINITION)
        self.set_opportunity_archive_state_script.default(set_opportunity_archive_state_archived_default())
        self.create_opportunity_script: Mutation[CreateOpportunityInput, CreatedOpportunity] = Mutation(CREATE_OPPORTUNITY_DEFINITION)
        self.create_opportunity_script.default(create_opportunity_created_default())
        self.get_posting_script: Query[GetPostingInput, Posting] = Query(GET_POSTING_DEFINITION)
        self.get_posting_script.default(get_posting_found_default())
        self.list_postings_script: Query[ListPostingsInput, PostingsPage] = Query(LIST_POSTINGS_DEFINITION)
        self.list_postings_script.default(list_postings_listed_default())
        self.create_posting_script: Mutation[CreatePostingInput, Posting] = Mutation(CREATE_POSTING_DEFINITION)
        self.create_posting_script.default(create_posting_created_default())
        self.update_posting_script: Mutation[UpdatePostingInput, Posting] = Mutation(UPDATE_POSTING_DEFINITION)
        self.update_posting_script.default(update_posting_updated_default())
        self.get_note_script: Query[GetNoteInput, NoteSummary] = Query(GET_NOTE_DEFINITION)
        self.get_note_script.default(get_note_found_default())
        self.list_notes_script: Query[ListNotesInput, NotesPage] = Query(LIST_NOTES_DEFINITION)
        self.list_notes_script.default(list_notes_listed_default())
        self.create_note_script: Mutation[CreateNoteInput, NoteIdentity] = Mutation(CREATE_NOTE_DEFINITION)
        self.create_note_script.default(create_note_created_default())
        self.update_note_script: Mutation[UpdateNoteInput, NoteIdentity] = Mutation(UPDATE_NOTE_DEFINITION)
        self.update_note_script.default(update_note_updated_default())
        self.delete_note_script: Mutation[DeleteNoteInput, NoteIdentity] = Mutation(DELETE_NOTE_DEFINITION)
        self.delete_note_script.default(delete_note_deleted_default())
        self.get_interview_script: Query[GetInterviewInput, InterviewSummary] = Query(GET_INTERVIEW_DEFINITION)
        self.get_interview_script.default(get_interview_found_default())
        self.list_interviews_script: Query[ListInterviewsInput, InterviewsPage] = Query(LIST_INTERVIEWS_DEFINITION)
        self.list_interviews_script.default(list_interviews_listed_default())
        self.create_interview_script: Mutation[CreateInterviewInput, InterviewSummary] = Mutation(CREATE_INTERVIEW_DEFINITION)
        self.create_interview_script.default(create_interview_created_default())
        self.update_interview_script: Mutation[UpdateInterviewInput, InterviewSummary] = Mutation(UPDATE_INTERVIEW_DEFINITION)
        self.update_interview_script.default(update_interview_updated_default())
        self.delete_interview_script: Mutation[DeleteInterviewInput, InterviewIdentity] = Mutation(DELETE_INTERVIEW_DEFINITION)
        self.delete_interview_script.default(delete_interview_deleted_default())
        self.get_user_script: Query[GetUserInput, UserSummary] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_found_default())
        self.list_users_script: Query[ListUsersInput, UsersPage] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_listed_default())
        self.create_user_script: Mutation[CreateUserInput, UserSummary] = Mutation(CREATE_USER_DEFINITION)
        self.create_user_script.default(create_user_created_default())
        self.update_user_script: Mutation[UpdateUserInput, UserSummary] = Mutation(UPDATE_USER_DEFINITION)
        self.update_user_script.default(update_user_updated_default())
        self.deactivate_user_script: Mutation[SetUserActivationInput, UserSummary] = Mutation(DEACTIVATE_USER_DEFINITION)
        self.deactivate_user_script.default(deactivate_user_updated_default())
        self.reactivate_user_script: Mutation[SetUserActivationInput, UserSummary] = Mutation(REACTIVATE_USER_DEFINITION)
        self.reactivate_user_script.default(reactivate_user_updated_default())
        self._connection = new_connection_with_operations(
            list_opportunities=self.list_opportunities_script,
            get_opportunity=self.get_opportunity_script,
            update_opportunity_stage=self.update_opportunity_stage_script,
            set_opportunity_archive_state=self.set_opportunity_archive_state_script,
            create_opportunity=self.create_opportunity_script,
            get_posting=self.get_posting_script,
            list_postings=self.list_postings_script,
            create_posting=self.create_posting_script,
            update_posting=self.update_posting_script,
            get_note=self.get_note_script,
            list_notes=self.list_notes_script,
            create_note=self.create_note_script,
            update_note=self.update_note_script,
            delete_note=self.delete_note_script,
            get_interview=self.get_interview_script,
            list_interviews=self.list_interviews_script,
            create_interview=self.create_interview_script,
            update_interview=self.update_interview_script,
            delete_interview=self.delete_interview_script,
            get_user=self.get_user_script,
            list_users=self.list_users_script,
            create_user=self.create_user_script,
            update_user=self.update_user_script,
            deactivate_user=self.deactivate_user_script,
            reactivate_user=self.reactivate_user_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.lever.levermock")

__all__ = [
    "Mock",
    "list_opportunities_listed",
    "list_opportunities_provider_rejected",
    "list_opportunities_invalid_response",
    "list_opportunities_defect",
    "list_opportunities_retry",
    "list_opportunities_listed_default",
    "get_opportunity_found",
    "get_opportunity_not_found",
    "get_opportunity_provider_rejected",
    "get_opportunity_invalid_response",
    "get_opportunity_defect",
    "get_opportunity_retry",
    "get_opportunity_found_default",
    "update_opportunity_stage_updated",
    "update_opportunity_stage_not_found",
    "update_opportunity_stage_provider_rejected",
    "update_opportunity_stage_invalid_response",
    "update_opportunity_stage_defect",
    "update_opportunity_stage_retry",
    "update_opportunity_stage_updated_default",
    "set_opportunity_archive_state_updated",
    "set_opportunity_archive_state_not_found",
    "set_opportunity_archive_state_provider_rejected",
    "set_opportunity_archive_state_invalid_response",
    "set_opportunity_archive_state_defect",
    "set_opportunity_archive_state_retry",
    "set_opportunity_archive_state_archived_default",
    "create_opportunity_created",
    "create_opportunity_provider_rejected",
    "create_opportunity_uncertain",
    "create_opportunity_defect",
    "create_opportunity_retry",
    "create_opportunity_created_default",
    "get_posting_found",
    "get_posting_not_found",
    "get_posting_provider_rejected",
    "get_posting_invalid_response",
    "get_posting_defect",
    "get_posting_retry",
    "get_posting_found_default",
    "list_postings_listed",
    "list_postings_provider_rejected",
    "list_postings_invalid_response",
    "list_postings_defect",
    "list_postings_retry",
    "list_postings_listed_default",
    "create_posting_created",
    "create_posting_provider_rejected",
    "create_posting_uncertain",
    "create_posting_defect",
    "create_posting_retry",
    "create_posting_created_default",
    "update_posting_updated",
    "update_posting_not_found",
    "update_posting_provider_rejected",
    "update_posting_defect",
    "update_posting_retry",
    "update_posting_updated_default",
    "get_note_found",
    "get_note_not_found",
    "get_note_provider_rejected",
    "get_note_invalid_response",
    "get_note_defect",
    "get_note_retry",
    "get_note_found_default",
    "list_notes_listed",
    "list_notes_provider_rejected",
    "list_notes_invalid_response",
    "list_notes_defect",
    "list_notes_retry",
    "list_notes_listed_default",
    "create_note_created",
    "create_note_provider_rejected",
    "create_note_uncertain",
    "create_note_defect",
    "create_note_retry",
    "create_note_created_default",
    "update_note_updated",
    "update_note_not_found",
    "update_note_provider_rejected",
    "update_note_defect",
    "update_note_retry",
    "update_note_updated_default",
    "delete_note_deleted",
    "delete_note_provider_rejected",
    "delete_note_defect",
    "delete_note_retry",
    "delete_note_deleted_default",
    "get_interview_found",
    "get_interview_not_found",
    "get_interview_provider_rejected",
    "get_interview_invalid_response",
    "get_interview_defect",
    "get_interview_retry",
    "get_interview_found_default",
    "list_interviews_listed",
    "list_interviews_provider_rejected",
    "list_interviews_invalid_response",
    "list_interviews_defect",
    "list_interviews_retry",
    "list_interviews_listed_default",
    "create_interview_created",
    "create_interview_provider_rejected",
    "create_interview_uncertain",
    "create_interview_defect",
    "create_interview_retry",
    "create_interview_created_default",
    "update_interview_updated",
    "update_interview_not_found",
    "update_interview_provider_rejected",
    "update_interview_defect",
    "update_interview_retry",
    "update_interview_updated_default",
    "delete_interview_deleted",
    "delete_interview_provider_rejected",
    "delete_interview_defect",
    "delete_interview_retry",
    "delete_interview_deleted_default",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_found_default",
    "list_users_listed",
    "list_users_provider_rejected",
    "list_users_invalid_response",
    "list_users_defect",
    "list_users_retry",
    "list_users_listed_default",
    "create_user_created",
    "create_user_provider_rejected",
    "create_user_uncertain",
    "create_user_defect",
    "create_user_retry",
    "create_user_created_default",
    "update_user_updated",
    "update_user_not_found",
    "update_user_provider_rejected",
    "update_user_defect",
    "update_user_retry",
    "update_user_updated_default",
    "deactivate_user_updated",
    "deactivate_user_not_found",
    "deactivate_user_provider_rejected",
    "deactivate_user_defect",
    "deactivate_user_retry",
    "deactivate_user_updated_default",
    "reactivate_user_updated",
    "reactivate_user_not_found",
    "reactivate_user_provider_rejected",
    "reactivate_user_defect",
    "reactivate_user_retry",
    "reactivate_user_updated_default",
]
