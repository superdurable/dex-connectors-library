# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable MeisterTask metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meistertask import (
    ChecklistItemsPage,
    ChecklistItemSummary,
    ChecklistSummary,
    CommentsPage,
    CommentSummary,
    Connection,
    GetChecklistInput,
    GetChecklistItemInput,
    GetCommentInput,
    GetProjectInput,
    GetSectionInput,
    ListChecklistItemsInput,
    ListCommentsInput,
    ListProjectLabelsInput,
    ListProjectsInput,
    ListSectionsInput,
    ListTaskChecklistsInput,
    ListTaskLabelsInput,
    ListTasksInput,
    ProjectLabels,
    ProjectsPage,
    ProjectSummary,
    SectionsPage,
    SectionSummary,
    TaskChecklistsPage,
    TaskLabels,
    TasksPage,
    new_get_checklist_item_step,
    new_get_checklist_step,
    new_get_comment_step,
    new_get_project_step,
    new_get_section_step,
    new_list_checklist_items_step,
    new_list_comments_step,
    new_list_project_labels_step,
    new_list_projects_step,
    new_list_sections_step,
    new_list_task_checklists_step,
    new_list_task_labels_step,
    new_list_tasks_step,
)

CONNECTION_NAME = "meistertask"


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListChecklistItemsCompleted(dex.Step[QueryResult[ChecklistItemsPage]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListChecklistItemsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChecklistItemsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListChecklistItemsFlow(dex.Flow[ListChecklistItemsInput]):
    """Read MeisterTask t checklist items."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListChecklistItemsCompleted()
        self._operation = new_list_checklist_items_step(
            step_type="MeisterTaskListChecklistItems",
            step_input_type=ListChecklistItemsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t checklist items.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListChecklistItemsPython"

    def get_steps(self) -> dex.StepList[ListChecklistItemsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _GetChecklistItemCompleted(dex.Step[QueryResult[ChecklistItemSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskGetChecklistItemCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChecklistItemSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChecklistItemFlow(dex.Flow[GetChecklistItemInput]):
    """Read MeisterTask checklist item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChecklistItemCompleted()
        self._operation = new_get_checklist_item_step(
            step_type="MeisterTaskGetChecklistItem",
            step_input_type=GetChecklistItemInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask checklist item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskGetChecklistItemPython"

    def get_steps(self) -> dex.StepList[GetChecklistItemInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListTaskChecklistsCompleted(dex.Step[QueryResult[TaskChecklistsPage]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListTaskChecklistsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TaskChecklistsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTaskChecklistsFlow(dex.Flow[ListTaskChecklistsInput]):
    """Read MeisterTask t task checklists."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTaskChecklistsCompleted()
        self._operation = new_list_task_checklists_step(
            step_type="MeisterTaskListTaskChecklists",
            step_input_type=ListTaskChecklistsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t task checklists.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListTaskChecklistsPython"

    def get_steps(self) -> dex.StepList[ListTaskChecklistsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _GetChecklistCompleted(dex.Step[QueryResult[ChecklistSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskGetChecklistCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChecklistSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChecklistFlow(dex.Flow[GetChecklistInput]):
    """Read MeisterTask checklist."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChecklistCompleted()
        self._operation = new_get_checklist_step(
            step_type="MeisterTaskGetChecklist",
            step_input_type=GetChecklistInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask checklist.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskGetChecklistPython"

    def get_steps(self) -> dex.StepList[GetChecklistInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListProjectLabelsCompleted(dex.Step[QueryResult[ProjectLabels]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListProjectLabelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectLabels]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectLabelsFlow(dex.Flow[ListProjectLabelsInput]):
    """Read MeisterTask t project labels."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectLabelsCompleted()
        self._operation = new_list_project_labels_step(
            step_type="MeisterTaskListProjectLabels",
            step_input_type=ListProjectLabelsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t project labels.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListProjectLabelsPython"

    def get_steps(self) -> dex.StepList[ListProjectLabelsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListTaskLabelsCompleted(dex.Step[QueryResult[TaskLabels]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListTaskLabelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TaskLabels]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTaskLabelsFlow(dex.Flow[ListTaskLabelsInput]):
    """Read MeisterTask t task labels."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTaskLabelsCompleted()
        self._operation = new_list_task_labels_step(
            step_type="MeisterTaskListTaskLabels",
            step_input_type=ListTaskLabelsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t task labels.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListTaskLabelsPython"

    def get_steps(self) -> dex.StepList[ListTaskLabelsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListCommentsCompleted(dex.Step[QueryResult[CommentsPage]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListCommentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CommentsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCommentsFlow(dex.Flow[ListCommentsInput]):
    """Read MeisterTask t comments."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCommentsCompleted()
        self._operation = new_list_comments_step(
            step_type="MeisterTaskListComments",
            step_input_type=ListCommentsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t comments.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListCommentsPython"

    def get_steps(self) -> dex.StepList[ListCommentsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _GetCommentCompleted(dex.Step[QueryResult[CommentSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskGetCommentCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CommentSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCommentFlow(dex.Flow[GetCommentInput]):
    """Read MeisterTask comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCommentCompleted()
        self._operation = new_get_comment_step(
            step_type="MeisterTaskGetComment",
            step_input_type=GetCommentInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskGetCommentPython"

    def get_steps(self) -> dex.StepList[GetCommentInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListSectionsCompleted(dex.Step[QueryResult[SectionsPage]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListSectionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SectionsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSectionsFlow(dex.Flow[ListSectionsInput]):
    """Read MeisterTask t sections."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSectionsCompleted()
        self._operation = new_list_sections_step(
            step_type="MeisterTaskListSections",
            step_input_type=ListSectionsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t sections.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListSectionsPython"

    def get_steps(self) -> dex.StepList[ListSectionsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _GetSectionCompleted(dex.Step[QueryResult[SectionSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskGetSectionCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SectionSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSectionFlow(dex.Flow[GetSectionInput]):
    """Read MeisterTask section."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSectionCompleted()
        self._operation = new_get_section_step(
            step_type="MeisterTaskGetSection",
            step_input_type=GetSectionInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask section.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskGetSectionPython"

    def get_steps(self) -> dex.StepList[GetSectionInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListProjectsCompleted(dex.Step[QueryResult[ProjectsPage]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectsFlow(dex.Flow[ListProjectsInput]):
    """Read MeisterTask t projects."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectsCompleted()
        self._operation = new_list_projects_step(
            step_type="MeisterTaskListProjects",
            step_input_type=ListProjectsInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t projects.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListProjectsPython"

    def get_steps(self) -> dex.StepList[ListProjectsInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _GetProjectCompleted(dex.Step[QueryResult[ProjectSummary]]):
    def get_step_type(self) -> str:
        return "MeisterTaskGetProjectCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectFlow(dex.Flow[GetProjectInput]):
    """Read MeisterTask project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectCompleted()
        self._operation = new_get_project_step(
            step_type="MeisterTaskGetProject",
            step_input_type=GetProjectInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskGetProjectPython"

    def get_steps(self) -> dex.StepList[GetProjectInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:meistertask group-label:"MeisterTask"
# dex:explanation text:"Return the successful result."
class _ListTasksCompleted(dex.Step[QueryResult[TasksPage]]):
    def get_step_type(self) -> str:
        return "MeisterTaskListTasksCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TasksPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTasksFlow(dex.Flow[ListTasksInput]):
    """Read MeisterTask t tasks."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTasksCompleted()
        self._operation = new_list_tasks_step(
            step_type="MeisterTaskListTasks",
            step_input_type=ListTasksInput,
            annotations={
                "groupId": "meistertask",
                "groupLabel": "MeisterTask",
                "explanation": "Read MeisterTask t tasks.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "MeisterTaskListTasksPython"

    def get_steps(self) -> dex.StepList[ListTasksInput]:
        """Register the MeisterTask operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
