# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ChecklistItemSummary, ChecklistItemsPage, ChecklistSummary, CommentSummary, CommentsPage, GetChecklistInput, GetChecklistItemInput, GetCommentInput, GetProjectInput, GetSectionInput, GetTaskInput, ListChecklistItemsInput, ListCommentsInput, ListProjectLabelsInput, ListProjectsInput, ListSectionsInput, ListTaskChecklistsInput, ListTaskLabelsInput, ListTasksInput, ProjectLabelSummary, ProjectLabels, ProjectSummary, ProjectsPage, SectionSummary, SectionsPage, TaskChecklistsPage, TaskLabelSummary, TaskLabels, TaskSummary, TasksPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CHECKLIST_DEFINITION, GET_CHECKLIST_ITEM_DEFINITION, GET_COMMENT_DEFINITION, GET_PROJECT_DEFINITION, GET_SECTION_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CHECKLIST_ITEMS_DEFINITION, LIST_COMMENTS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_LABELS_DEFINITION, LIST_SECTIONS_DEFINITION, LIST_TASKS_DEFINITION, LIST_TASK_CHECKLISTS_DEFINITION, LIST_TASK_LABELS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_checklist_items_listed(value: ChecklistItemsPage, failure: Failure | None = None) -> Case[ChecklistItemsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_checklist_items_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_checklist_items_provider_rejected(value: ChecklistItemsPage, failure: Failure | None = None) -> Case[ChecklistItemsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_checklist_items_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_checklist_items_invalid_response(value: ChecklistItemsPage, failure: Failure | None = None) -> Case[ChecklistItemsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_checklist_items_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_checklist_items_defect(value: ChecklistItemsPage, failure: Failure | None = None) -> Case[ChecklistItemsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_checklist_items_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_checklist_items_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistItemsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_checklist_items_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_checklist_items_listed_default() -> Case[ChecklistItemsPage]:
    return Case.branch_result(LISTED, ChecklistItemsPage(items=(ChecklistItemSummary(id='27', checklist_id='20', name='Step One', status='1'),), page=1))

setattr(list_checklist_items_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_found(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_checklist_item_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_not_found(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_checklist_item_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_provider_rejected(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_checklist_item_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_invalid_response(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_checklist_item_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_defect(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_checklist_item_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistItemSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_checklist_item_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_item_found_default() -> Case[ChecklistItemSummary]:
    return Case.branch_result(FOUND, ChecklistItemSummary(id='27', checklist_id='20', name='Step One', status='1'))

setattr(get_checklist_item_found_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_checklists_listed(value: TaskChecklistsPage, failure: Failure | None = None) -> Case[TaskChecklistsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_task_checklists_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_checklists_provider_rejected(value: TaskChecklistsPage, failure: Failure | None = None) -> Case[TaskChecklistsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_task_checklists_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_checklists_invalid_response(value: TaskChecklistsPage, failure: Failure | None = None) -> Case[TaskChecklistsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_task_checklists_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_checklists_defect(value: TaskChecklistsPage, failure: Failure | None = None) -> Case[TaskChecklistsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_task_checklists_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_checklists_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskChecklistsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_task_checklists_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_checklists_listed_default() -> Case[TaskChecklistsPage]:
    return Case.branch_result(LISTED, TaskChecklistsPage(checklists=(ChecklistSummary(id='20', task_id='15', name='Steps'),), page=1))

setattr(list_task_checklists_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_found(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_checklist_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_not_found(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_checklist_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_provider_rejected(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_checklist_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_invalid_response(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_checklist_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_defect(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_checklist_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_checklist_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_checklist_found_default() -> Case[ChecklistSummary]:
    return Case.branch_result(FOUND, ChecklistSummary(id='20', task_id='15', name='Steps'))

setattr(get_checklist_found_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_project_labels_listed(value: ProjectLabels, failure: Failure | None = None) -> Case[ProjectLabels]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_project_labels_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_project_labels_provider_rejected(value: ProjectLabels, failure: Failure | None = None) -> Case[ProjectLabels]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_project_labels_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_project_labels_invalid_response(value: ProjectLabels, failure: Failure | None = None) -> Case[ProjectLabels]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_project_labels_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_project_labels_defect(value: ProjectLabels, failure: Failure | None = None) -> Case[ProjectLabels]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_project_labels_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_project_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectLabels]:
    return Case.retry(failure, after_seconds)

setattr(list_project_labels_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_project_labels_listed_default() -> Case[ProjectLabels]:
    return Case.branch_result(LISTED, ProjectLabels(labels=(ProjectLabelSummary(id='25', project_id='123', name='Priority'),), project_id='123'))

setattr(list_project_labels_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_labels_listed(value: TaskLabels, failure: Failure | None = None) -> Case[TaskLabels]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_task_labels_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_labels_provider_rejected(value: TaskLabels, failure: Failure | None = None) -> Case[TaskLabels]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_task_labels_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_labels_invalid_response(value: TaskLabels, failure: Failure | None = None) -> Case[TaskLabels]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_task_labels_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_labels_defect(value: TaskLabels, failure: Failure | None = None) -> Case[TaskLabels]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_task_labels_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskLabels]:
    return Case.retry(failure, after_seconds)

setattr(list_task_labels_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_task_labels_listed_default() -> Case[TaskLabels]:
    return Case.branch_result(LISTED, TaskLabels(labels=(TaskLabelSummary(id='364', task_id='15', label_id='25'),), task_id='15'))

setattr(list_task_labels_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_comments_listed(value: CommentsPage, failure: Failure | None = None) -> Case[CommentsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_comments_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_comments_provider_rejected(value: CommentsPage, failure: Failure | None = None) -> Case[CommentsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_comments_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_comments_invalid_response(value: CommentsPage, failure: Failure | None = None) -> Case[CommentsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_comments_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_comments_defect(value: CommentsPage, failure: Failure | None = None) -> Case[CommentsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_comments_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_comments_retry(failure: Failure, after_seconds: float = 0) -> Case[CommentsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_comments_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_comments_listed_default() -> Case[CommentsPage]:
    return Case.branch_result(LISTED, CommentsPage(comments=(CommentSummary(id='2', task_id='15', person_id='7'),), page=1))

setattr(list_comments_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_found(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_comment_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_not_found(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_comment_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_provider_rejected(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_comment_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_invalid_response(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_comment_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_defect(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_comment_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[CommentSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_comment_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_comment_found_default() -> Case[CommentSummary]:
    return Case.branch_result(FOUND, CommentSummary(id='2', task_id='15', person_id='7'))

setattr(get_comment_found_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_sections_listed(value: SectionsPage, failure: Failure | None = None) -> Case[SectionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sections_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_sections_provider_rejected(value: SectionsPage, failure: Failure | None = None) -> Case[SectionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sections_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_sections_invalid_response(value: SectionsPage, failure: Failure | None = None) -> Case[SectionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sections_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_sections_defect(value: SectionsPage, failure: Failure | None = None) -> Case[SectionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sections_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_sections_retry(failure: Failure, after_seconds: float = 0) -> Case[SectionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sections_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_sections_listed_default() -> Case[SectionsPage]:
    return Case.branch_result(LISTED, SectionsPage(sections=(SectionSummary(id='72', name='Example Section', status='1', project_id='123'),), page=1))

setattr(list_sections_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_found(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_section_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_not_found(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_section_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_provider_rejected(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_section_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_invalid_response(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_section_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_defect(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_section_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_retry(failure: Failure, after_seconds: float = 0) -> Case[SectionSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_section_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_section_found_default() -> Case[SectionSummary]:
    return Case.branch_result(FOUND, SectionSummary(id='72', name='Example Section', status='1', project_id='123'))

setattr(get_section_found_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_projects_listed(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_projects_provider_rejected(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_projects_invalid_response(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_projects_defect(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_projects_listed_default() -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, ProjectsPage(projects=(ProjectSummary(id='123', name='Example Project', status='1'),), page=1))

setattr(list_projects_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_found(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_not_found(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_provider_rejected(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_invalid_response(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_defect(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_project_found_default() -> Case[ProjectSummary]:
    return Case.branch_result(FOUND, ProjectSummary(id='123', name='Example Project', status='1'))

setattr(get_project_found_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_tasks_listed(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tasks_listed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_tasks_provider_rejected(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_tasks_invalid_response(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_tasks_defect(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TasksPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def list_tasks_listed_default() -> Case[TasksPage]:
    return Case.branch_result(LISTED, TasksPage(tasks=(TaskSummary(id='15', name='Task Name', status='1'),), page=1))

setattr(list_tasks_listed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_found(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_task_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_not_found(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_provider_rejected(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_invalid_response(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_defect(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def get_task_found_default() -> Case[TaskSummary]:
    return Case.branch_result(FOUND, TaskSummary(id='15', name='Task Name', status='1'))

setattr(get_task_found_default, '__module__', "dex_connectors.meistertask.meistertaskmock")


class Mock:

    def __init__(self, connection_name: str = "meistertask") -> None:
        self.list_checklist_items_script: Query[ListChecklistItemsInput, ChecklistItemsPage] = Query(LIST_CHECKLIST_ITEMS_DEFINITION)
        self.list_checklist_items_script.default(list_checklist_items_listed_default())
        self.get_checklist_item_script: Query[GetChecklistItemInput, ChecklistItemSummary] = Query(GET_CHECKLIST_ITEM_DEFINITION)
        self.get_checklist_item_script.default(get_checklist_item_found_default())
        self.list_task_checklists_script: Query[ListTaskChecklistsInput, TaskChecklistsPage] = Query(LIST_TASK_CHECKLISTS_DEFINITION)
        self.list_task_checklists_script.default(list_task_checklists_listed_default())
        self.get_checklist_script: Query[GetChecklistInput, ChecklistSummary] = Query(GET_CHECKLIST_DEFINITION)
        self.get_checklist_script.default(get_checklist_found_default())
        self.list_project_labels_script: Query[ListProjectLabelsInput, ProjectLabels] = Query(LIST_PROJECT_LABELS_DEFINITION)
        self.list_project_labels_script.default(list_project_labels_listed_default())
        self.list_task_labels_script: Query[ListTaskLabelsInput, TaskLabels] = Query(LIST_TASK_LABELS_DEFINITION)
        self.list_task_labels_script.default(list_task_labels_listed_default())
        self.list_comments_script: Query[ListCommentsInput, CommentsPage] = Query(LIST_COMMENTS_DEFINITION)
        self.list_comments_script.default(list_comments_listed_default())
        self.get_comment_script: Query[GetCommentInput, CommentSummary] = Query(GET_COMMENT_DEFINITION)
        self.get_comment_script.default(get_comment_found_default())
        self.list_sections_script: Query[ListSectionsInput, SectionsPage] = Query(LIST_SECTIONS_DEFINITION)
        self.list_sections_script.default(list_sections_listed_default())
        self.get_section_script: Query[GetSectionInput, SectionSummary] = Query(GET_SECTION_DEFINITION)
        self.get_section_script.default(get_section_found_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectsPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.get_project_script: Query[GetProjectInput, ProjectSummary] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.list_tasks_script: Query[ListTasksInput, TasksPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self.get_task_script: Query[GetTaskInput, TaskSummary] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self._connection = new_connection_with_operations(
            list_checklist_items=self.list_checklist_items_script,
            get_checklist_item=self.get_checklist_item_script,
            list_task_checklists=self.list_task_checklists_script,
            get_checklist=self.get_checklist_script,
            list_project_labels=self.list_project_labels_script,
            list_task_labels=self.list_task_labels_script,
            list_comments=self.list_comments_script,
            get_comment=self.get_comment_script,
            list_sections=self.list_sections_script,
            get_section=self.get_section_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            list_tasks=self.list_tasks_script,
            get_task=self.get_task_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.meistertask.meistertaskmock")

__all__ = [
    "Mock",
    "list_checklist_items_listed",
    "list_checklist_items_provider_rejected",
    "list_checklist_items_invalid_response",
    "list_checklist_items_defect",
    "list_checklist_items_retry",
    "list_checklist_items_listed_default",
    "get_checklist_item_found",
    "get_checklist_item_not_found",
    "get_checklist_item_provider_rejected",
    "get_checklist_item_invalid_response",
    "get_checklist_item_defect",
    "get_checklist_item_retry",
    "get_checklist_item_found_default",
    "list_task_checklists_listed",
    "list_task_checklists_provider_rejected",
    "list_task_checklists_invalid_response",
    "list_task_checklists_defect",
    "list_task_checklists_retry",
    "list_task_checklists_listed_default",
    "get_checklist_found",
    "get_checklist_not_found",
    "get_checklist_provider_rejected",
    "get_checklist_invalid_response",
    "get_checklist_defect",
    "get_checklist_retry",
    "get_checklist_found_default",
    "list_project_labels_listed",
    "list_project_labels_provider_rejected",
    "list_project_labels_invalid_response",
    "list_project_labels_defect",
    "list_project_labels_retry",
    "list_project_labels_listed_default",
    "list_task_labels_listed",
    "list_task_labels_provider_rejected",
    "list_task_labels_invalid_response",
    "list_task_labels_defect",
    "list_task_labels_retry",
    "list_task_labels_listed_default",
    "list_comments_listed",
    "list_comments_provider_rejected",
    "list_comments_invalid_response",
    "list_comments_defect",
    "list_comments_retry",
    "list_comments_listed_default",
    "get_comment_found",
    "get_comment_not_found",
    "get_comment_provider_rejected",
    "get_comment_invalid_response",
    "get_comment_defect",
    "get_comment_retry",
    "get_comment_found_default",
    "list_sections_listed",
    "list_sections_provider_rejected",
    "list_sections_invalid_response",
    "list_sections_defect",
    "list_sections_retry",
    "list_sections_listed_default",
    "get_section_found",
    "get_section_not_found",
    "get_section_provider_rejected",
    "get_section_invalid_response",
    "get_section_defect",
    "get_section_retry",
    "get_section_found_default",
    "list_projects_listed",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "list_projects_listed_default",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_found_default",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_listed_default",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_found_default",
]
