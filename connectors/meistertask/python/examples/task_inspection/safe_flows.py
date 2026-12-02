# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable MeisterTask metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.meistertask import (
    ChecklistItemSummary,
    ChecklistSummary,
    Connection,
    DeleteChecklistInput,
    DeleteChecklistItemInput,
    DeleteCommentInput,
    DeletedChecklist,
    DeletedChecklistItem,
    DeletedComment,
    ProjectSummary,
    RemovedTaskLabel,
    RemoveTaskLabelInput,
    SectionSummary,
    TaskSummary,
    UpdateChecklistInput,
    UpdateChecklistItemInput,
    UpdateProjectInput,
    UpdateSectionInput,
    UpdateTaskInput,
    new_delete_checklist_item_step,
    new_delete_checklist_step,
    new_delete_comment_step,
    new_remove_task_label_step,
    new_update_checklist_item_step,
    new_update_checklist_step,
    new_update_project_step,
    new_update_section_step,
    new_update_task_step,
)

CONNECTION_NAME = "meistertask"


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _UpdateChecklistItemCompleted(dex.Step[MutationResult[ChecklistItemSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskUpdateChecklistItemCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChecklistItemSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateChecklistItemFlow(dex.Flow[UpdateChecklistItemInput]):
    """Update a MeisterTask checklistitem."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateChecklistItemCompleted()
        self._operation = new_update_checklist_item_step(
            step_type="MeisterTaskUpdateChecklistItem",
            step_input_type=UpdateChecklistItemInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Update a MeisterTask checklistitem.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskUpdateChecklistItemPython"

    def get_steps(self) -> dex.StepList[UpdateChecklistItemInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _DeleteChecklistItemCompleted(dex.Step[MutationResult[DeletedChecklistItem]]):
    def get_step_type(self) -> str:
        return "MeisterTaskDeleteChecklistItemCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedChecklistItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteChecklistItemFlow(dex.Flow[DeleteChecklistItemInput]):
    """Remove a MeisterTask checklistitem."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteChecklistItemCompleted()
        self._operation = new_delete_checklist_item_step(
            step_type="MeisterTaskDeleteChecklistItem",
            step_input_type=DeleteChecklistItemInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Remove a MeisterTask checklistitem.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskDeleteChecklistItemPython"

    def get_steps(self) -> dex.StepList[DeleteChecklistItemInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _UpdateChecklistCompleted(dex.Step[MutationResult[ChecklistSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskUpdateChecklistCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChecklistSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateChecklistFlow(dex.Flow[UpdateChecklistInput]):
    """Update a MeisterTask checklist."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateChecklistCompleted()
        self._operation = new_update_checklist_step(
            step_type="MeisterTaskUpdateChecklist",
            step_input_type=UpdateChecklistInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Update a MeisterTask checklist.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskUpdateChecklistPython"

    def get_steps(self) -> dex.StepList[UpdateChecklistInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _DeleteChecklistCompleted(dex.Step[MutationResult[DeletedChecklist]]):
    def get_step_type(self) -> str:
        return "MeisterTaskDeleteChecklistCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedChecklist]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteChecklistFlow(dex.Flow[DeleteChecklistInput]):
    """Remove a MeisterTask checklist."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteChecklistCompleted()
        self._operation = new_delete_checklist_step(
            step_type="MeisterTaskDeleteChecklist",
            step_input_type=DeleteChecklistInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Remove a MeisterTask checklist.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskDeleteChecklistPython"

    def get_steps(self) -> dex.StepList[DeleteChecklistInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _RemoveTaskLabelCompleted(dex.Step[MutationResult[RemovedTaskLabel]]):
    def get_step_type(self) -> str:
        return "MeisterTaskRemoveTaskLabelCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RemovedTaskLabel]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveTaskLabelFlow(dex.Flow[RemoveTaskLabelInput]):
    """Remove a MeisterTask tasklabel."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveTaskLabelCompleted()
        self._operation = new_remove_task_label_step(
            step_type="MeisterTaskRemoveTaskLabel",
            step_input_type=RemoveTaskLabelInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Remove a MeisterTask tasklabel.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskRemoveTaskLabelPython"

    def get_steps(self) -> dex.StepList[RemoveTaskLabelInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _DeleteCommentCompleted(dex.Step[MutationResult[DeletedComment]]):
    def get_step_type(self) -> str:
        return "MeisterTaskDeleteCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCommentFlow(dex.Flow[DeleteCommentInput]):
    """Remove a MeisterTask comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCommentCompleted()
        self._operation = new_delete_comment_step(
            step_type="MeisterTaskDeleteComment",
            step_input_type=DeleteCommentInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Remove a MeisterTask comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskDeleteCommentPython"

    def get_steps(self) -> dex.StepList[DeleteCommentInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _UpdateSectionCompleted(dex.Step[MutationResult[SectionSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskUpdateSectionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SectionSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSectionFlow(dex.Flow[UpdateSectionInput]):
    """Update a MeisterTask section."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSectionCompleted()
        self._operation = new_update_section_step(
            step_type="MeisterTaskUpdateSection",
            step_input_type=UpdateSectionInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Update a MeisterTask section.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskUpdateSectionPython"

    def get_steps(self) -> dex.StepList[UpdateSectionInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _UpdateProjectCompleted(dex.Step[MutationResult[ProjectSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskUpdateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProjectFlow(dex.Flow[UpdateProjectInput]):
    """Update a MeisterTask project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProjectCompleted()
        self._operation = new_update_project_step(
            step_type="MeisterTaskUpdateProject",
            step_input_type=UpdateProjectInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Update a MeisterTask project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskUpdateProjectPython"

    def get_steps(self) -> dex.StepList[UpdateProjectInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _UpdateTaskCompleted(dex.Step[MutationResult[TaskSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskUpdateTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTaskFlow(dex.Flow[UpdateTaskInput]):
    """Update a MeisterTask task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTaskCompleted()
        self._operation = new_update_task_step(
            step_type="MeisterTaskUpdateTask",
            step_input_type=UpdateTaskInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Update a MeisterTask task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskUpdateTaskPython"

    def get_steps(self) -> dex.StepList[UpdateTaskInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
