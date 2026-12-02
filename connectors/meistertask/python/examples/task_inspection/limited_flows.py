# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable MeisterTask metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.meistertask import (
    AddTaskLabelInput,
    ChecklistItemSummary,
    ChecklistSummary,
    CommentSummary,
    Connection,
    CreateChecklistItemInput,
    CreateCommentInput,
    CreateProjectInput,
    CreateSectionInput,
    CreateTaskChecklistInput,
    CreateTaskInput,
    ProjectSummary,
    SectionSummary,
    TaskLabelSummary,
    TaskSummary,
    new_add_task_label_step,
    new_create_checklist_item_step,
    new_create_comment_step,
    new_create_project_step,
    new_create_section_step,
    new_create_task_checklist_step,
    new_create_task_step,
)

CONNECTION_NAME = "meistertask"


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _CreateChecklistItemCompleted(dex.Step[MutationResult[ChecklistItemSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskCreateChecklistItemCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChecklistItemSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateChecklistItemFlow(dex.Flow[CreateChecklistItemInput]):
    """Create a MeisterTask checklistitem."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateChecklistItemCompleted()
        self._operation = new_create_checklist_item_step(
            step_type="MeisterTaskCreateChecklistItem",
            step_input_type=CreateChecklistItemInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Create a MeisterTask checklistitem.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskCreateChecklistItemPython"

    def get_steps(self) -> dex.StepList[CreateChecklistItemInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _CreateTaskChecklistCompleted(dex.Step[MutationResult[ChecklistSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskCreateTaskChecklistCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChecklistSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTaskChecklistFlow(dex.Flow[CreateTaskChecklistInput]):
    """Create a MeisterTask checklist."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTaskChecklistCompleted()
        self._operation = new_create_task_checklist_step(
            step_type="MeisterTaskCreateTaskChecklist",
            step_input_type=CreateTaskChecklistInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Create a MeisterTask checklist.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskCreateTaskChecklistPython"

    def get_steps(self) -> dex.StepList[CreateTaskChecklistInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _AddTaskLabelCompleted(dex.Step[MutationResult[TaskLabelSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskAddTaskLabelCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskLabelSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddTaskLabelFlow(dex.Flow[AddTaskLabelInput]):
    """Attach a label to a MeisterTask task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddTaskLabelCompleted()
        self._operation = new_add_task_label_step(
            step_type="MeisterTaskAddTaskLabel",
            step_input_type=AddTaskLabelInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Attach a label to a MeisterTask task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskAddTaskLabelPython"

    def get_steps(self) -> dex.StepList[AddTaskLabelInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _CreateCommentCompleted(dex.Step[MutationResult[CommentSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskCreateCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CommentSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCommentFlow(dex.Flow[CreateCommentInput]):
    """Create a MeisterTask comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCommentCompleted()
        self._operation = new_create_comment_step(
            step_type="MeisterTaskCreateComment",
            step_input_type=CreateCommentInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Create a MeisterTask comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskCreateCommentPython"

    def get_steps(self) -> dex.StepList[CreateCommentInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _CreateSectionCompleted(dex.Step[MutationResult[SectionSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskCreateSectionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SectionSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSectionFlow(dex.Flow[CreateSectionInput]):
    """Create a MeisterTask section."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSectionCompleted()
        self._operation = new_create_section_step(
            step_type="MeisterTaskCreateSection",
            step_input_type=CreateSectionInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Create a MeisterTask section.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskCreateSectionPython"

    def get_steps(self) -> dex.StepList[CreateSectionInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _CreateProjectCompleted(dex.Step[MutationResult[ProjectSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskCreateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProjectFlow(dex.Flow[CreateProjectInput]):
    """Create a MeisterTask project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProjectCompleted()
        self._operation = new_create_project_step(
            step_type="MeisterTaskCreateProject",
            step_input_type=CreateProjectInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Create a MeisterTask project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskCreateProjectPython"

    def get_steps(self) -> dex.StepList[CreateProjectInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _CreateTaskCompleted(dex.Step[MutationResult[TaskSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskCreateTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTaskFlow(dex.Flow[CreateTaskInput]):
    """Create a MeisterTask task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTaskCompleted()
        self._operation = new_create_task_step(
            step_type="MeisterTaskCreateTask",
            step_input_type=CreateTaskInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Create a MeisterTask task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskCreateTaskPython"

    def get_steps(self) -> dex.StepList[CreateTaskInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
