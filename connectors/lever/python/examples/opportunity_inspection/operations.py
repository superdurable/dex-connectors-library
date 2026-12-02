# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Lever metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.lever import (
    Connection,
    GetInterviewInput,
    GetNoteInput,
    GetPostingInput,
    GetUserInput,
    InterviewsPage,
    InterviewSummary,
    ListInterviewsInput,
    ListNotesInput,
    ListOpportunitiesInput,
    ListPostingsInput,
    ListUsersInput,
    NotesPage,
    NoteSummary,
    OpportunitiesPage,
    Posting,
    PostingsPage,
    UsersPage,
    UserSummary,
    new_get_interview_step,
    new_get_note_step,
    new_get_posting_step,
    new_get_user_step,
    new_list_interviews_step,
    new_list_notes_step,
    new_list_opportunities_step,
    new_list_postings_step,
    new_list_users_step,
)

CONNECTION_NAME = "lever"


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _ListOpportunitiesCompleted(dex.Step[QueryResult[OpportunitiesPage]]):
    def get_step_type(self) -> str:
        return "LeverListOpportunitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunitiesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOpportunitiesFlow(dex.Flow[ListOpportunitiesInput]):
    """List one page of opportunities with optional email and stage filters."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOpportunitiesCompleted()
        self._operation = new_list_opportunities_step(
            step_type="LeverListOpportunities",
            step_input_type=ListOpportunitiesInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "List one page of opportunities with optional email and stage filters.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverListOpportunitiesPython"

    def get_steps(self) -> dex.StepList[ListOpportunitiesInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _GetPostingCompleted(dex.Step[QueryResult[Posting]]):
    def get_step_type(self) -> str:
        return "LeverGetPostingCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Posting]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPostingFlow(dex.Flow[GetPostingInput]):
    """Read selected fields of one Lever job posting."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPostingCompleted()
        self._operation = new_get_posting_step(
            step_type="LeverGetPosting",
            step_input_type=GetPostingInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Read selected fields of one Lever job posting.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverGetPostingPython"

    def get_steps(self) -> dex.StepList[GetPostingInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _ListPostingsCompleted(dex.Step[QueryResult[PostingsPage]]):
    def get_step_type(self) -> str:
        return "LeverListPostingsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PostingsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPostingsFlow(dex.Flow[ListPostingsInput]):
    """List selected fields of Lever job postings, optionally filtered by state."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPostingsCompleted()
        self._operation = new_list_postings_step(
            step_type="LeverListPostings",
            step_input_type=ListPostingsInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "List selected fields of Lever job postings, optionally filtered by state.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverListPostingsPython"

    def get_steps(self) -> dex.StepList[ListPostingsInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _GetNoteCompleted(dex.Step[QueryResult[NoteSummary]]):
    def get_step_type(self) -> str:
        return "LeverGetNoteCompleted"

    def execute(self, context: dex.Context, input: QueryResult[NoteSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetNoteFlow(dex.Flow[GetNoteInput]):
    """Read the metadata of one opportunity note without exposing its text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetNoteCompleted()
        self._operation = new_get_note_step(
            step_type="LeverGetNote",
            step_input_type=GetNoteInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Read the metadata of one opportunity note without exposing its text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverGetNotePython"

    def get_steps(self) -> dex.StepList[GetNoteInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _ListNotesCompleted(dex.Step[QueryResult[NotesPage]]):
    def get_step_type(self) -> str:
        return "LeverListNotesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[NotesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListNotesFlow(dex.Flow[ListNotesInput]):
    """List metadata for one opportunity's notes without exposing note text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListNotesCompleted()
        self._operation = new_list_notes_step(
            step_type="LeverListNotes",
            step_input_type=ListNotesInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "List metadata for one opportunity's notes without exposing note text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverListNotesPython"

    def get_steps(self) -> dex.StepList[ListNotesInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _GetInterviewCompleted(dex.Step[QueryResult[InterviewSummary]]):
    def get_step_type(self) -> str:
        return "LeverGetInterviewCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InterviewSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInterviewFlow(dex.Flow[GetInterviewInput]):
    """Read schedule metadata for one interview."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInterviewCompleted()
        self._operation = new_get_interview_step(
            step_type="LeverGetInterview",
            step_input_type=GetInterviewInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Read schedule metadata for one interview.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverGetInterviewPython"

    def get_steps(self) -> dex.StepList[GetInterviewInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _ListInterviewsCompleted(dex.Step[QueryResult[InterviewsPage]]):
    def get_step_type(self) -> str:
        return "LeverListInterviewsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InterviewsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInterviewsFlow(dex.Flow[ListInterviewsInput]):
    """List interview schedule metadata for one opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInterviewsCompleted()
        self._operation = new_list_interviews_step(
            step_type="LeverListInterviews",
            step_input_type=ListInterviewsInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "List interview schedule metadata for one opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverListInterviewsPython"

    def get_steps(self) -> dex.StepList[ListInterviewsInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _GetUserCompleted(dex.Step[QueryResult[UserSummary]]):
    def get_step_type(self) -> str:
        return "LeverGetUserCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserFlow(dex.Flow[GetUserInput]):
    """Read role and activation state for one Lever user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserCompleted()
        self._operation = new_get_user_step(
            step_type="LeverGetUser",
            step_input_type=GetUserInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Read role and activation state for one Lever user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverGetUserPython"

    def get_steps(self) -> dex.StepList[GetUserInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _ListUsersCompleted(dex.Step[QueryResult[UsersPage]]):
    def get_step_type(self) -> str:
        return "LeverListUsersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UsersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUsersFlow(dex.Flow[ListUsersInput]):
    """List Lever user role and activation metadata, optionally by email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUsersCompleted()
        self._operation = new_list_users_step(
            step_type="LeverListUsers",
            step_input_type=ListUsersInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "List Lever user role and activation metadata, optionally by email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverListUsersPython"

    def get_steps(self) -> dex.StepList[ListUsersInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
