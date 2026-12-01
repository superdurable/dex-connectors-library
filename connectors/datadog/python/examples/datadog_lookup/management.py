# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Datadog monitor management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.datadog import (
    Connection,
    CreateMonitorInput,
    DeletedMonitor,
    DeleteMonitorInput,
    GetMonitorInput,
    Monitor,
    UpdateMonitorInput,
    new_create_monitor_step,
    new_delete_monitor_step,
    new_get_monitor_step,
    new_update_monitor_step,
)

CONNECTION_NAME = "datadog"


# dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
# dex:explanation text:"Return the created result."
class _CreateMonitorCompleted(dex.Step[MutationResult[Monitor]]):
    def execute(self, context: dex.Context, input: MutationResult[Monitor]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateMonitorFlow(dex.Flow[CreateMonitorInput]):
    """Create one metric alert monitor and return its metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateMonitorCompleted()
        self._operation = new_create_monitor_step(
            step_type="DatadogCreateMonitor",
            step_input_type=CreateMonitorInput,
            annotations={
                "groupId": "datadog-monitors",
                "groupLabel": "Datadog Monitors",
                "explanation": "Create one metric alert monitor and return its metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatadogCreateMonitorPython"

    def get_steps(self) -> dex.StepList[CreateMonitorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
# dex:explanation text:"Return the found result."
class _GetMonitorCompleted(dex.Step[QueryResult[Monitor]]):
    def execute(self, context: dex.Context, input: QueryResult[Monitor]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetMonitorFlow(dex.Flow[GetMonitorInput]):
    """Read one monitor by its numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetMonitorCompleted()
        self._operation = new_get_monitor_step(
            step_type="DatadogGetMonitor",
            step_input_type=GetMonitorInput,
            annotations={
                "groupId": "datadog-monitors",
                "groupLabel": "Datadog Monitors",
                "explanation": "Read one monitor by its numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatadogGetMonitorPython"

    def get_steps(self) -> dex.StepList[GetMonitorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
# dex:explanation text:"Return the updated result."
class _UpdateMonitorCompleted(dex.Step[MutationResult[Monitor]]):
    def execute(self, context: dex.Context, input: MutationResult[Monitor]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateMonitorFlow(dex.Flow[UpdateMonitorInput]):
    """Set the supplied fields on one monitor."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateMonitorCompleted()
        self._operation = new_update_monitor_step(
            step_type="DatadogUpdateMonitor",
            step_input_type=UpdateMonitorInput,
            annotations={
                "groupId": "datadog-monitors",
                "groupLabel": "Datadog Monitors",
                "explanation": "Set the supplied fields on one monitor.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatadogUpdateMonitorPython"

    def get_steps(self) -> dex.StepList[UpdateMonitorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
# dex:explanation text:"Return the deleted result."
class _DeleteMonitorCompleted(dex.Step[MutationResult[DeletedMonitor]]):
    def execute(self, context: dex.Context, input: MutationResult[DeletedMonitor]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteMonitorFlow(dex.Flow[DeleteMonitorInput]):
    """Delete the specified monitor and confirm its identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteMonitorCompleted()
        self._operation = new_delete_monitor_step(
            step_type="DatadogDeleteMonitor",
            step_input_type=DeleteMonitorInput,
            annotations={
                "groupId": "datadog-monitors",
                "groupLabel": "Datadog Monitors",
                "explanation": "Delete the specified monitor and confirm its identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatadogDeleteMonitorPython"

    def get_steps(self) -> dex.StepList[DeleteMonitorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
