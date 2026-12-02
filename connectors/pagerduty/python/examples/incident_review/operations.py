# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable PagerDuty read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.pagerduty import (
    Connection,
    CreateIncidentInput,
    CreateIncidentNoteInput,
    GetLogEntryInput,
    GetUserInput,
    Incident,
    IncidentNote,
    IncidentNotes,
    ListIncidentNotesInput,
    ListLogEntriesInput,
    LogEntry,
    LogEntryPage,
    UpdateIncidentInput,
    User,
    new_create_incident_note_step,
    new_create_incident_step,
    new_get_log_entry_step,
    new_get_user_step,
    new_list_incident_notes_step,
    new_list_log_entries_step,
    new_update_incident_step,
)

CONNECTION_NAME = "pagerduty"


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the listed result."
class _ListIncidentNotesCompleted(dex.Step[QueryResult[IncidentNotes]]):
    def get_step_type(self) -> str:
        return "PagerDutyListIncidentNotesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IncidentNotes]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListIncidentNotesFlow(dex.Flow[ListIncidentNotesInput]):
    """List notes on a PagerDuty incident."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListIncidentNotesCompleted()
        self._operation = new_list_incident_notes_step(
            step_type="PagerDutyListIncidentNotes",
            step_input_type=ListIncidentNotesInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "List notes on a PagerDuty incident.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyListIncidentNotesPython"

    def get_steps(self) -> dex.StepList[ListIncidentNotesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the listed result."
class _ListLogEntriesCompleted(dex.Step[QueryResult[LogEntryPage]]):
    def get_step_type(self) -> str:
        return "PagerDutyListLogEntriesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LogEntryPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListLogEntriesFlow(dex.Flow[ListLogEntriesInput]):
    """Read a page of PagerDuty log entries."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListLogEntriesCompleted()
        self._operation = new_list_log_entries_step(
            step_type="PagerDutyListLogEntries",
            step_input_type=ListLogEntriesInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "Read a page of PagerDuty log entries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyListLogEntriesPython"

    def get_steps(self) -> dex.StepList[ListLogEntriesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the found result."
class _GetLogEntryCompleted(dex.Step[QueryResult[LogEntry]]):
    def get_step_type(self) -> str:
        return "PagerDutyGetLogEntryCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LogEntry]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetLogEntryFlow(dex.Flow[GetLogEntryInput]):
    """Look up a PagerDuty log entry."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetLogEntryCompleted()
        self._operation = new_get_log_entry_step(
            step_type="PagerDutyGetLogEntry",
            step_input_type=GetLogEntryInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "Look up a PagerDuty log entry.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyGetLogEntryPython"

    def get_steps(self) -> dex.StepList[GetLogEntryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the found result."
class _GetUserCompleted(dex.Step[QueryResult[User]]):
    def get_step_type(self) -> str:
        return "PagerDutyGetUserCompleted"

    def execute(self, context: dex.Context, input: QueryResult[User]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserFlow(dex.Flow[GetUserInput]):
    """Look up a PagerDuty user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserCompleted()
        self._operation = new_get_user_step(
            step_type="PagerDutyGetUser",
            step_input_type=GetUserInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "Look up a PagerDuty user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyGetUserPython"

    def get_steps(self) -> dex.StepList[GetUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the updated result."
class _UpdateIncidentCompleted(dex.Step[MutationResult[Incident]]):
    def get_step_type(self) -> str:
        return "PagerDutyUpdateIncidentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Incident]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateIncidentFlow(dex.Flow[UpdateIncidentInput]):
    """Acknowledge or resolve a PagerDuty incident."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateIncidentCompleted()
        self._operation = new_update_incident_step(
            step_type="PagerDutyUpdateIncident",
            step_input_type=UpdateIncidentInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "Acknowledge or resolve a PagerDuty incident.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyUpdateIncidentPython"

    def get_steps(self) -> dex.StepList[UpdateIncidentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the created result."
class _CreateIncidentCompleted(dex.Step[MutationResult[Incident]]):
    def get_step_type(self) -> str:
        return "PagerDutyCreateIncidentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Incident]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateIncidentFlow(dex.Flow[CreateIncidentInput]):
    """Create an incident using a stable incident key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateIncidentCompleted()
        self._operation = new_create_incident_step(
            step_type="PagerDutyCreateIncident",
            step_input_type=CreateIncidentInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "Create an incident using a stable incident key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyCreateIncidentPython"

    def get_steps(self) -> dex.StepList[CreateIncidentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pagerduty group-label:"PagerDuty"
# dex:explanation text:"Return the created result."
class _CreateIncidentNoteCompleted(dex.Step[MutationResult[IncidentNote]]):
    def get_step_type(self) -> str:
        return "PagerDutyCreateIncidentNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[IncidentNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateIncidentNoteFlow(dex.Flow[CreateIncidentNoteInput]):
    """Attach a note to a PagerDuty incident."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateIncidentNoteCompleted()
        self._operation = new_create_incident_note_step(
            step_type="PagerDutyCreateIncidentNote",
            step_input_type=CreateIncidentNoteInput,
            annotations={
                "groupId": "pagerduty",
                "groupLabel": "PagerDuty",
                "explanation": "Attach a note to a PagerDuty incident.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PagerDutyCreateIncidentNotePython"

    def get_steps(self) -> dex.StepList[CreateIncidentNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
