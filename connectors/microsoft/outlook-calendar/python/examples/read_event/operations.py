# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable OutlookCalendar read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.microsoft_outlook_calendar import (
    Calendar,
    Connection,
    CreateCalendarInput,
    DeleteCalendarInput,
    DeleteCalendarOutput,
    DeleteEventInput,
    DeleteEventOutput,
    GetCalendarInput,
    ListCalendarsInput,
    ListCalendarsOutput,
    UpdateCalendarInput,
    new_create_calendar_step,
    new_delete_calendar_step,
    new_delete_event_step,
    new_get_calendar_step,
    new_list_calendars_step,
    new_update_calendar_step,
)

CONNECTION_NAME = "outlook-calendar-scheduler"


# dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
# dex:explanation text:"Return the listed result."
class _ListCalendarsCompleted(dex.Step[QueryResult[ListCalendarsOutput]]):
    def get_step_type(self) -> str:
        return "OutlookCalendarListCalendarsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListCalendarsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCalendarsFlow(dex.Flow[ListCalendarsInput]):
    """Read one calendar page from the connected mailbox."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCalendarsCompleted()
        self._operation = new_list_calendars_step(
            step_type="OutlookCalendarListCalendars",
            step_input_type=ListCalendarsInput,
            annotations={
                "groupId": "outlook-calendar",
                "groupLabel": "OutlookCalendar",
                "explanation": "Read one calendar page from the connected mailbox.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OutlookCalendarListCalendarsPython"

    def get_steps(self) -> dex.StepList[ListCalendarsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
# dex:explanation text:"Return the found result."
class _GetCalendarCompleted(dex.Step[QueryResult[Calendar]]):
    def get_step_type(self) -> str:
        return "OutlookCalendarGetCalendarCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Calendar]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCalendarFlow(dex.Flow[GetCalendarInput]):
    """Read a calendar by its Graph ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCalendarCompleted()
        self._operation = new_get_calendar_step(
            step_type="OutlookCalendarGetCalendar",
            step_input_type=GetCalendarInput,
            annotations={
                "groupId": "outlook-calendar",
                "groupLabel": "OutlookCalendar",
                "explanation": "Read a calendar by its Graph ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OutlookCalendarGetCalendarPython"

    def get_steps(self) -> dex.StepList[GetCalendarInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
# dex:explanation text:"Return the created result."
class _CreateCalendarCompleted(dex.Step[MutationResult[Calendar]]):
    def get_step_type(self) -> str:
        return "OutlookCalendarCreateCalendarCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Calendar]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCalendarFlow(dex.Flow[CreateCalendarInput]):
    """Create a named calendar in the connected mailbox."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCalendarCompleted()
        self._operation = new_create_calendar_step(
            step_type="OutlookCalendarCreateCalendar",
            step_input_type=CreateCalendarInput,
            annotations={
                "groupId": "outlook-calendar",
                "groupLabel": "OutlookCalendar",
                "explanation": "Create a named calendar in the connected mailbox.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OutlookCalendarCreateCalendarPython"

    def get_steps(self) -> dex.StepList[CreateCalendarInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
# dex:explanation text:"Return the updated result."
class _UpdateCalendarCompleted(dex.Step[MutationResult[Calendar]]):
    def get_step_type(self) -> str:
        return "OutlookCalendarUpdateCalendarCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Calendar]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCalendarFlow(dex.Flow[UpdateCalendarInput]):
    """Set the name of a calendar by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCalendarCompleted()
        self._operation = new_update_calendar_step(
            step_type="OutlookCalendarUpdateCalendar",
            step_input_type=UpdateCalendarInput,
            annotations={
                "groupId": "outlook-calendar",
                "groupLabel": "OutlookCalendar",
                "explanation": "Set the name of a calendar by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OutlookCalendarUpdateCalendarPython"

    def get_steps(self) -> dex.StepList[UpdateCalendarInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
# dex:explanation text:"Return the deleted result."
class _DeleteCalendarCompleted(dex.Step[MutationResult[DeleteCalendarOutput]]):
    def get_step_type(self) -> str:
        return "OutlookCalendarDeleteCalendarCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteCalendarOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCalendarFlow(dex.Flow[DeleteCalendarInput]):
    """Delete one non-default calendar by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCalendarCompleted()
        self._operation = new_delete_calendar_step(
            step_type="OutlookCalendarDeleteCalendar",
            step_input_type=DeleteCalendarInput,
            annotations={
                "groupId": "outlook-calendar",
                "groupLabel": "OutlookCalendar",
                "explanation": "Delete one non-default calendar by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OutlookCalendarDeleteCalendarPython"

    def get_steps(self) -> dex.StepList[DeleteCalendarInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
# dex:explanation text:"Return the deleted result."
class _DeleteEventCompleted(dex.Step[MutationResult[DeleteEventOutput]]):
    def get_step_type(self) -> str:
        return "OutlookCalendarDeleteEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteEventOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteEventFlow(dex.Flow[DeleteEventInput]):
    """Delete one event or occurrence by Graph ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteEventCompleted()
        self._operation = new_delete_event_step(
            step_type="OutlookCalendarDeleteEvent",
            step_input_type=DeleteEventInput,
            annotations={
                "groupId": "outlook-calendar",
                "groupLabel": "OutlookCalendar",
                "explanation": "Delete one event or occurrence by Graph ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OutlookCalendarDeleteEventPython"

    def get_steps(self) -> dex.StepList[DeleteEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
