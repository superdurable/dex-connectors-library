# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Lever mutation Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.lever import (
    Connection,
    CreatedOpportunity,
    CreateInterviewInput,
    CreateNoteInput,
    CreateOpportunityInput,
    CreatePostingInput,
    CreateUserInput,
    DeleteInterviewInput,
    DeleteNoteInput,
    InterviewIdentity,
    InterviewSummary,
    NoteIdentity,
    OpportunityArchiveState,
    OpportunityStage,
    Posting,
    SetOpportunityArchiveStateInput,
    SetUserActivationInput,
    UpdateInterviewInput,
    UpdateNoteInput,
    UpdateOpportunityStageInput,
    UpdatePostingInput,
    UpdateUserInput,
    UserSummary,
    new_create_interview_step,
    new_create_note_step,
    new_create_opportunity_step,
    new_create_posting_step,
    new_create_user_step,
    new_deactivate_user_step,
    new_delete_interview_step,
    new_delete_note_step,
    new_reactivate_user_step,
    new_set_opportunity_archive_state_step,
    new_update_interview_step,
    new_update_note_step,
    new_update_opportunity_stage_step,
    new_update_posting_step,
    new_update_user_step,
)

CONNECTION_NAME = "lever"


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _UpdateOpportunityStageCompleted(dex.Step[MutationResult[OpportunityStage]]):
    def get_step_type(self) -> str:
        return "LeverUpdateOpportunityStageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OpportunityStage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOpportunityStageFlow(dex.Flow[UpdateOpportunityStageInput]):
    """Replace an opportunity's current stage with a selected stage UID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOpportunityStageCompleted()
        self._operation = new_update_opportunity_stage_step(
            step_type="LeverUpdateOpportunityStage",
            step_input_type=UpdateOpportunityStageInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Replace an opportunity's current stage with a selected stage UID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverUpdateOpportunityStagePython"

    def get_steps(self) -> dex.StepList[UpdateOpportunityStageInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _SetOpportunityArchiveStateCompleted(dex.Step[MutationResult[OpportunityArchiveState]]):
    def get_step_type(self) -> str:
        return "LeverSetOpportunityArchiveStateCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[OpportunityArchiveState]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetOpportunityArchiveStateFlow(dex.Flow[SetOpportunityArchiveStateInput]):
    """Archive an opportunity or clear its archive reason."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetOpportunityArchiveStateCompleted()
        self._operation = new_set_opportunity_archive_state_step(
            step_type="LeverSetOpportunityArchiveState",
            step_input_type=SetOpportunityArchiveStateInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Archive an opportunity or clear its archive reason.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverSetOpportunityArchiveStatePython"

    def get_steps(self) -> dex.StepList[SetOpportunityArchiveStateInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _UpdatePostingCompleted(dex.Step[MutationResult[Posting]]):
    def get_step_type(self) -> str:
        return "LeverUpdatePostingCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Posting]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePostingFlow(dex.Flow[UpdatePostingInput]):
    """Set a posting's title and state to absolute values."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePostingCompleted()
        self._operation = new_update_posting_step(
            step_type="LeverUpdatePosting",
            step_input_type=UpdatePostingInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Set a posting's title and state to absolute values.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverUpdatePostingPython"

    def get_steps(self) -> dex.StepList[UpdatePostingInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _UpdateNoteCompleted(dex.Step[MutationResult[NoteIdentity]]):
    def get_step_type(self) -> str:
        return "LeverUpdateNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[NoteIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateNoteFlow(dex.Flow[UpdateNoteInput]):
    """Replace all comments of an API-created note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateNoteCompleted()
        self._operation = new_update_note_step(
            step_type="LeverUpdateNote",
            step_input_type=UpdateNoteInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Replace all comments of an API-created note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverUpdateNotePython"

    def get_steps(self) -> dex.StepList[UpdateNoteInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _DeleteNoteCompleted(dex.Step[MutationResult[NoteIdentity]]):
    def get_step_type(self) -> str:
        return "LeverDeleteNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[NoteIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteNoteFlow(dex.Flow[DeleteNoteInput]):
    """Delete an API-created opportunity note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteNoteCompleted()
        self._operation = new_delete_note_step(
            step_type="LeverDeleteNote",
            step_input_type=DeleteNoteInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Delete an API-created opportunity note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverDeleteNotePython"

    def get_steps(self) -> dex.StepList[DeleteNoteInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _UpdateInterviewCompleted(dex.Step[MutationResult[InterviewSummary]]):
    def get_step_type(self) -> str:
        return "LeverUpdateInterviewCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InterviewSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInterviewFlow(dex.Flow[UpdateInterviewInput]):
    """Replace the schedule and metadata of an externally managed interview."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateInterviewCompleted()
        self._operation = new_update_interview_step(
            step_type="LeverUpdateInterview",
            step_input_type=UpdateInterviewInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Replace the schedule and metadata of an externally managed interview.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverUpdateInterviewPython"

    def get_steps(self) -> dex.StepList[UpdateInterviewInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _DeleteInterviewCompleted(dex.Step[MutationResult[InterviewIdentity]]):
    def get_step_type(self) -> str:
        return "LeverDeleteInterviewCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InterviewIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInterviewFlow(dex.Flow[DeleteInterviewInput]):
    """Delete an interview from an externally managed panel."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteInterviewCompleted()
        self._operation = new_delete_interview_step(
            step_type="LeverDeleteInterview",
            step_input_type=DeleteInterviewInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Delete an interview from an externally managed panel.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverDeleteInterviewPython"

    def get_steps(self) -> dex.StepList[DeleteInterviewInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _UpdateUserCompleted(dex.Step[MutationResult[UserSummary]]):
    def get_step_type(self) -> str:
        return "LeverUpdateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateUserFlow(dex.Flow[UpdateUserInput]):
    """Replace a Lever user's name, email, role, and optional directory fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateUserCompleted()
        self._operation = new_update_user_step(
            step_type="LeverUpdateUser",
            step_input_type=UpdateUserInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Replace a Lever user's name, email, role, and optional directory fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverUpdateUserPython"

    def get_steps(self) -> dex.StepList[UpdateUserInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _DeactivateUserCompleted(dex.Step[MutationResult[UserSummary]]):
    def get_step_type(self) -> str:
        return "LeverDeactivateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeactivateUserFlow(dex.Flow[SetUserActivationInput]):
    """Disable login for one Lever user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeactivateUserCompleted()
        self._operation = new_deactivate_user_step(
            step_type="LeverDeactivateUser",
            step_input_type=SetUserActivationInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Disable login for one Lever user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverDeactivateUserPython"

    def get_steps(self) -> dex.StepList[SetUserActivationInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _ReactivateUserCompleted(dex.Step[MutationResult[UserSummary]]):
    def get_step_type(self) -> str:
        return "LeverReactivateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ReactivateUserFlow(dex.Flow[SetUserActivationInput]):
    """Restore login for one Lever user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ReactivateUserCompleted()
        self._operation = new_reactivate_user_step(
            step_type="LeverReactivateUser",
            step_input_type=SetUserActivationInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Restore login for one Lever user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverReactivateUserPython"

    def get_steps(self) -> dex.StepList[SetUserActivationInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _CreateOpportunityCompleted(dex.Step[MutationResult[CreatedOpportunity]]):
    def get_step_type(self) -> str:
        return "LeverCreateOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedOpportunity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOpportunityFlow(dex.Flow[CreateOpportunityInput]):
    """Create one candidate opportunity using a name and email address."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOpportunityCompleted()
        self._operation = new_create_opportunity_step(
            step_type="LeverCreateOpportunity",
            step_input_type=CreateOpportunityInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Create one candidate opportunity using a name and email address.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverCreateOpportunityPython"

    def get_steps(self) -> dex.StepList[CreateOpportunityInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _CreatePostingCompleted(dex.Step[MutationResult[Posting]]):
    def get_step_type(self) -> str:
        return "LeverCreatePostingCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Posting]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePostingFlow(dex.Flow[CreatePostingInput]):
    """Create a draft posting with team, department, and location."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePostingCompleted()
        self._operation = new_create_posting_step(
            step_type="LeverCreatePosting",
            step_input_type=CreatePostingInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Create a draft posting with team, department, and location.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverCreatePostingPython"

    def get_steps(self) -> dex.StepList[CreatePostingInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _CreateNoteCompleted(dex.Step[MutationResult[NoteIdentity]]):
    def get_step_type(self) -> str:
        return "LeverCreateNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[NoteIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateNoteFlow(dex.Flow[CreateNoteInput]):
    """Create a note on one opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateNoteCompleted()
        self._operation = new_create_note_step(
            step_type="LeverCreateNote",
            step_input_type=CreateNoteInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Create a note on one opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverCreateNotePython"

    def get_steps(self) -> dex.StepList[CreateNoteInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _CreateInterviewCompleted(dex.Step[MutationResult[InterviewSummary]]):
    def get_step_type(self) -> str:
        return "LeverCreateInterviewCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InterviewSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInterviewFlow(dex.Flow[CreateInterviewInput]):
    """Schedule an interview on an externally managed panel."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateInterviewCompleted()
        self._operation = new_create_interview_step(
            step_type="LeverCreateInterview",
            step_input_type=CreateInterviewInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Schedule an interview on an externally managed panel.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverCreateInterviewPython"

    def get_steps(self) -> dex.StepList[CreateInterviewInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:lever group-label:"Lever"
# dex:explanation text:"Return the successful result."
class _CreateUserCompleted(dex.Step[MutationResult[UserSummary]]):
    def get_step_type(self) -> str:
        return "LeverCreateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateUserFlow(dex.Flow[CreateUserInput]):
    """Create a Lever user with an explicit access role."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateUserCompleted()
        self._operation = new_create_user_step(
            step_type="LeverCreateUser",
            step_input_type=CreateUserInput,
            annotations={
                "groupId": "lever",
                "groupLabel": "Lever",
                "explanation": "Create a Lever user with an explicit access role.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "LeverCreateUserPython"

    def get_steps(self) -> dex.StepList[CreateUserInput]:
        """Register the Lever operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
