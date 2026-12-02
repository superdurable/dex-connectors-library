# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetInterviewInput, GetNoteInput, GetOpportunityInput, GetPostingInput, GetUserInput, InterviewSummary, InterviewsPage, ListInterviewsInput, ListNotesInput, ListOpportunitiesInput, ListPostingsInput, ListUsersInput, NoteSummary, NotesPage, OpportunitiesPage, OpportunityStage, Posting, PostingsPage, UserSummary, UsersPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_INTERVIEW_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_POSTING_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_INTERVIEWS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_POSTINGS_DEFINITION, LIST_USERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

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


class Mock:

    def __init__(self, connection_name: str = "lever") -> None:
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunitiesPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.get_opportunity_script: Query[GetOpportunityInput, OpportunityStage] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.get_posting_script: Query[GetPostingInput, Posting] = Query(GET_POSTING_DEFINITION)
        self.get_posting_script.default(get_posting_found_default())
        self.list_postings_script: Query[ListPostingsInput, PostingsPage] = Query(LIST_POSTINGS_DEFINITION)
        self.list_postings_script.default(list_postings_listed_default())
        self.get_note_script: Query[GetNoteInput, NoteSummary] = Query(GET_NOTE_DEFINITION)
        self.get_note_script.default(get_note_found_default())
        self.list_notes_script: Query[ListNotesInput, NotesPage] = Query(LIST_NOTES_DEFINITION)
        self.list_notes_script.default(list_notes_listed_default())
        self.get_interview_script: Query[GetInterviewInput, InterviewSummary] = Query(GET_INTERVIEW_DEFINITION)
        self.get_interview_script.default(get_interview_found_default())
        self.list_interviews_script: Query[ListInterviewsInput, InterviewsPage] = Query(LIST_INTERVIEWS_DEFINITION)
        self.list_interviews_script.default(list_interviews_listed_default())
        self.get_user_script: Query[GetUserInput, UserSummary] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_found_default())
        self.list_users_script: Query[ListUsersInput, UsersPage] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_listed_default())
        self._connection = new_connection_with_operations(
            list_opportunities=self.list_opportunities_script,
            get_opportunity=self.get_opportunity_script,
            get_posting=self.get_posting_script,
            list_postings=self.list_postings_script,
            get_note=self.get_note_script,
            list_notes=self.list_notes_script,
            get_interview=self.get_interview_script,
            list_interviews=self.list_interviews_script,
            get_user=self.get_user_script,
            list_users=self.list_users_script,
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
]
