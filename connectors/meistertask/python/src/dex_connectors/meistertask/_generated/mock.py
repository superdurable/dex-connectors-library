# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AddTaskLabelInput, ChecklistItemSummary, ChecklistItemsPage, ChecklistSummary, CommentSummary, CommentsPage, CreateChecklistItemInput, CreateCommentInput, CreateProjectInput, CreateSectionInput, CreateTaskChecklistInput, CreateTaskInput, DeleteChecklistInput, DeleteChecklistItemInput, DeleteCommentInput, DeletedChecklist, DeletedChecklistItem, DeletedComment, GetChecklistInput, GetChecklistItemInput, GetCommentInput, GetProjectInput, GetSectionInput, GetTaskInput, ListChecklistItemsInput, ListCommentsInput, ListProjectLabelsInput, ListProjectsInput, ListSectionsInput, ListTaskChecklistsInput, ListTaskLabelsInput, ListTasksInput, ProjectLabelSummary, ProjectLabels, ProjectSummary, ProjectsPage, RemoveTaskLabelInput, RemovedTaskLabel, SectionSummary, SectionsPage, TaskChecklistsPage, TaskLabelSummary, TaskLabels, TaskSummary, TasksPage, UpdateChecklistInput, UpdateChecklistItemInput, UpdateProjectInput, UpdateSectionInput, UpdateTaskInput
from .definitions import CONNECTOR_ID, ADDED, ADD_TASK_LABEL_DEFINITION, CREATED, CREATE_CHECKLIST_ITEM_DEFINITION, CREATE_COMMENT_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_SECTION_DEFINITION, CREATE_TASK_CHECKLIST_DEFINITION, CREATE_TASK_DEFINITION, DEFECT, DELETED, DELETE_CHECKLIST_DEFINITION, DELETE_CHECKLIST_ITEM_DEFINITION, DELETE_COMMENT_DEFINITION, FOUND, GET_CHECKLIST_DEFINITION, GET_CHECKLIST_ITEM_DEFINITION, GET_COMMENT_DEFINITION, GET_PROJECT_DEFINITION, GET_SECTION_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CHECKLIST_ITEMS_DEFINITION, LIST_COMMENTS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_LABELS_DEFINITION, LIST_SECTIONS_DEFINITION, LIST_TASKS_DEFINITION, LIST_TASK_CHECKLISTS_DEFINITION, LIST_TASK_LABELS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_TASK_LABEL_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CHECKLIST_DEFINITION, UPDATE_CHECKLIST_ITEM_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_SECTION_DEFINITION, UPDATE_TASK_DEFINITION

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

def update_checklist_item_updated(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_checklist_item_updated, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_item_not_found(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_checklist_item_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_item_provider_rejected(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_checklist_item_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_item_invalid_response(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_checklist_item_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_item_defect(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_checklist_item_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistItemSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_checklist_item_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_item_updated_default() -> Case[ChecklistItemSummary]:
    return Case.branch_result(UPDATED, ChecklistItemSummary(id='27', checklist_id='20', name='Step One', status='5'))

setattr(update_checklist_item_updated_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_item_deleted(value: DeletedChecklistItem, failure: Failure | None = None) -> Case[DeletedChecklistItem]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_checklist_item_deleted, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_item_not_found(value: DeletedChecklistItem, failure: Failure | None = None) -> Case[DeletedChecklistItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_checklist_item_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_item_provider_rejected(value: DeletedChecklistItem, failure: Failure | None = None) -> Case[DeletedChecklistItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_checklist_item_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_item_defect(value: DeletedChecklistItem, failure: Failure | None = None) -> Case[DeletedChecklistItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_checklist_item_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedChecklistItem]:
    return Case.retry(failure, after_seconds)

setattr(delete_checklist_item_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_item_deleted_default() -> Case[DeletedChecklistItem]:
    return Case.branch_result(DELETED, DeletedChecklistItem(checklist_item_id='27'))

setattr(delete_checklist_item_deleted_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_checklist_item_created(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_checklist_item_created, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_checklist_item_provider_rejected(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_checklist_item_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_checklist_item_uncertain(value: ChecklistItemSummary, failure: Failure) -> Case[ChecklistItemSummary]:
    return Case.uncertain(value, failure)

setattr(create_checklist_item_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_checklist_item_defect(value: ChecklistItemSummary, failure: Failure | None = None) -> Case[ChecklistItemSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_checklist_item_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_checklist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistItemSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_checklist_item_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_checklist_item_created_default() -> Case[ChecklistItemSummary]:
    return Case.branch_result(CREATED, ChecklistItemSummary(id='27', checklist_id='20', name='Step One', status='1'))

setattr(create_checklist_item_created_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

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

def update_checklist_updated(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_checklist_updated, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_not_found(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_checklist_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_provider_rejected(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_checklist_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_invalid_response(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_checklist_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_defect(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_checklist_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_checklist_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_checklist_updated_default() -> Case[ChecklistSummary]:
    return Case.branch_result(UPDATED, ChecklistSummary(id='20', task_id='15', name='Updated Steps'))

setattr(update_checklist_updated_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_deleted(value: DeletedChecklist, failure: Failure | None = None) -> Case[DeletedChecklist]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_checklist_deleted, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_not_found(value: DeletedChecklist, failure: Failure | None = None) -> Case[DeletedChecklist]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_checklist_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_provider_rejected(value: DeletedChecklist, failure: Failure | None = None) -> Case[DeletedChecklist]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_checklist_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_defect(value: DeletedChecklist, failure: Failure | None = None) -> Case[DeletedChecklist]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_checklist_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedChecklist]:
    return Case.retry(failure, after_seconds)

setattr(delete_checklist_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_checklist_deleted_default() -> Case[DeletedChecklist]:
    return Case.branch_result(DELETED, DeletedChecklist(checklist_id='20'))

setattr(delete_checklist_deleted_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_checklist_created(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_checklist_created, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_checklist_provider_rejected(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_checklist_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_checklist_uncertain(value: ChecklistSummary, failure: Failure) -> Case[ChecklistSummary]:
    return Case.uncertain(value, failure)

setattr(create_task_checklist_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_checklist_defect(value: ChecklistSummary, failure: Failure | None = None) -> Case[ChecklistSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_checklist_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_checklist_retry(failure: Failure, after_seconds: float = 0) -> Case[ChecklistSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_task_checklist_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_checklist_created_default() -> Case[ChecklistSummary]:
    return Case.branch_result(CREATED, ChecklistSummary(id='20', task_id='15', name='Steps'))

setattr(create_task_checklist_created_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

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

def remove_task_label_removed(value: RemovedTaskLabel, failure: Failure | None = None) -> Case[RemovedTaskLabel]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_task_label_removed, '__module__', "dex_connectors.meistertask.meistertaskmock")

def remove_task_label_not_found(value: RemovedTaskLabel, failure: Failure | None = None) -> Case[RemovedTaskLabel]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_task_label_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def remove_task_label_provider_rejected(value: RemovedTaskLabel, failure: Failure | None = None) -> Case[RemovedTaskLabel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_task_label_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def remove_task_label_defect(value: RemovedTaskLabel, failure: Failure | None = None) -> Case[RemovedTaskLabel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_task_label_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def remove_task_label_retry(failure: Failure, after_seconds: float = 0) -> Case[RemovedTaskLabel]:
    return Case.retry(failure, after_seconds)

setattr(remove_task_label_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def remove_task_label_removed_default() -> Case[RemovedTaskLabel]:
    return Case.branch_result(REMOVED, RemovedTaskLabel(task_label_id='364'))

setattr(remove_task_label_removed_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def add_task_label_added(value: TaskLabelSummary, failure: Failure | None = None) -> Case[TaskLabelSummary]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_task_label_added, '__module__', "dex_connectors.meistertask.meistertaskmock")

def add_task_label_provider_rejected(value: TaskLabelSummary, failure: Failure | None = None) -> Case[TaskLabelSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_task_label_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def add_task_label_uncertain(value: TaskLabelSummary, failure: Failure) -> Case[TaskLabelSummary]:
    return Case.uncertain(value, failure)

setattr(add_task_label_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def add_task_label_defect(value: TaskLabelSummary, failure: Failure | None = None) -> Case[TaskLabelSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_task_label_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def add_task_label_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskLabelSummary]:
    return Case.retry(failure, after_seconds)

setattr(add_task_label_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def add_task_label_added_default() -> Case[TaskLabelSummary]:
    return Case.branch_result(ADDED, TaskLabelSummary(id='364', task_id='15', label_id='25'))

setattr(add_task_label_added_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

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

def delete_comment_deleted(value: DeletedComment, failure: Failure | None = None) -> Case[DeletedComment]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_comment_deleted, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_comment_not_found(value: DeletedComment, failure: Failure | None = None) -> Case[DeletedComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_comment_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_comment_provider_rejected(value: DeletedComment, failure: Failure | None = None) -> Case[DeletedComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_comment_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_comment_defect(value: DeletedComment, failure: Failure | None = None) -> Case[DeletedComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_comment_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedComment]:
    return Case.retry(failure, after_seconds)

setattr(delete_comment_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def delete_comment_deleted_default() -> Case[DeletedComment]:
    return Case.branch_result(DELETED, DeletedComment(comment_id='2'))

setattr(delete_comment_deleted_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_comment_created(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_comment_created, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_comment_provider_rejected(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_comment_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_comment_uncertain(value: CommentSummary, failure: Failure) -> Case[CommentSummary]:
    return Case.uncertain(value, failure)

setattr(create_comment_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_comment_defect(value: CommentSummary, failure: Failure | None = None) -> Case[CommentSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_comment_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[CommentSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_comment_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_comment_created_default() -> Case[CommentSummary]:
    return Case.branch_result(CREATED, CommentSummary(id='2', task_id='15', person_id='7'))

setattr(create_comment_created_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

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

def update_section_updated(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_section_updated, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_section_not_found(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_section_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_section_provider_rejected(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_section_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_section_invalid_response(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_section_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_section_defect(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_section_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_section_retry(failure: Failure, after_seconds: float = 0) -> Case[SectionSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_section_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_section_updated_default() -> Case[SectionSummary]:
    return Case.branch_result(UPDATED, SectionSummary(id='72', name='Updated Section', status='1', project_id='123'))

setattr(update_section_updated_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_section_created(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_section_created, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_section_provider_rejected(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_section_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_section_uncertain(value: SectionSummary, failure: Failure) -> Case[SectionSummary]:
    return Case.uncertain(value, failure)

setattr(create_section_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_section_defect(value: SectionSummary, failure: Failure | None = None) -> Case[SectionSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_section_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_section_retry(failure: Failure, after_seconds: float = 0) -> Case[SectionSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_section_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_section_created_default() -> Case[SectionSummary]:
    return Case.branch_result(CREATED, SectionSummary(id='72', name='Example Section', status='1', project_id='123'))

setattr(create_section_created_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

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

def update_project_updated(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_project_not_found(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_project_provider_rejected(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_project_invalid_response(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_project_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_project_defect(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_project_updated_default() -> Case[ProjectSummary]:
    return Case.branch_result(UPDATED, ProjectSummary(id='123', name='Updated Project', status='1'))

setattr(update_project_updated_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_project_created(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_project_provider_rejected(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_project_uncertain(value: ProjectSummary, failure: Failure) -> Case[ProjectSummary]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_project_defect(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_project_created_default() -> Case[ProjectSummary]:
    return Case.branch_result(CREATED, ProjectSummary(id='123', name='Example Project', status='1'))

setattr(create_project_created_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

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

def update_task_updated(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_task_updated, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_task_not_found(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_task_not_found, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_task_provider_rejected(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_task_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_task_invalid_response(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_task_invalid_response, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_task_defect(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_task_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_task_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def update_task_updated_default() -> Case[TaskSummary]:
    return Case.branch_result(UPDATED, TaskSummary(id='15', name='Updated Task Name', status='1'))

setattr(update_task_updated_default, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_created(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_created, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_provider_rejected(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_provider_rejected, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_uncertain(value: TaskSummary, failure: Failure) -> Case[TaskSummary]:
    return Case.uncertain(value, failure)

setattr(create_task_uncertain, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_defect(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_defect, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_task_retry, '__module__', "dex_connectors.meistertask.meistertaskmock")

def create_task_created_default() -> Case[TaskSummary]:
    return Case.branch_result(CREATED, TaskSummary(id='15', name='Task Name', status='1'))

setattr(create_task_created_default, '__module__', "dex_connectors.meistertask.meistertaskmock")


class Mock:

    def __init__(self, connection_name: str = "meistertask") -> None:
        self.list_checklist_items_script: Query[ListChecklistItemsInput, ChecklistItemsPage] = Query(LIST_CHECKLIST_ITEMS_DEFINITION)
        self.list_checklist_items_script.default(list_checklist_items_listed_default())
        self.get_checklist_item_script: Query[GetChecklistItemInput, ChecklistItemSummary] = Query(GET_CHECKLIST_ITEM_DEFINITION)
        self.get_checklist_item_script.default(get_checklist_item_found_default())
        self.update_checklist_item_script: Mutation[UpdateChecklistItemInput, ChecklistItemSummary] = Mutation(UPDATE_CHECKLIST_ITEM_DEFINITION)
        self.update_checklist_item_script.default(update_checklist_item_updated_default())
        self.delete_checklist_item_script: Mutation[DeleteChecklistItemInput, DeletedChecklistItem] = Mutation(DELETE_CHECKLIST_ITEM_DEFINITION)
        self.delete_checklist_item_script.default(delete_checklist_item_deleted_default())
        self.create_checklist_item_script: Mutation[CreateChecklistItemInput, ChecklistItemSummary] = Mutation(CREATE_CHECKLIST_ITEM_DEFINITION)
        self.create_checklist_item_script.default(create_checklist_item_created_default())
        self.list_task_checklists_script: Query[ListTaskChecklistsInput, TaskChecklistsPage] = Query(LIST_TASK_CHECKLISTS_DEFINITION)
        self.list_task_checklists_script.default(list_task_checklists_listed_default())
        self.get_checklist_script: Query[GetChecklistInput, ChecklistSummary] = Query(GET_CHECKLIST_DEFINITION)
        self.get_checklist_script.default(get_checklist_found_default())
        self.update_checklist_script: Mutation[UpdateChecklistInput, ChecklistSummary] = Mutation(UPDATE_CHECKLIST_DEFINITION)
        self.update_checklist_script.default(update_checklist_updated_default())
        self.delete_checklist_script: Mutation[DeleteChecklistInput, DeletedChecklist] = Mutation(DELETE_CHECKLIST_DEFINITION)
        self.delete_checklist_script.default(delete_checklist_deleted_default())
        self.create_task_checklist_script: Mutation[CreateTaskChecklistInput, ChecklistSummary] = Mutation(CREATE_TASK_CHECKLIST_DEFINITION)
        self.create_task_checklist_script.default(create_task_checklist_created_default())
        self.list_project_labels_script: Query[ListProjectLabelsInput, ProjectLabels] = Query(LIST_PROJECT_LABELS_DEFINITION)
        self.list_project_labels_script.default(list_project_labels_listed_default())
        self.list_task_labels_script: Query[ListTaskLabelsInput, TaskLabels] = Query(LIST_TASK_LABELS_DEFINITION)
        self.list_task_labels_script.default(list_task_labels_listed_default())
        self.remove_task_label_script: Mutation[RemoveTaskLabelInput, RemovedTaskLabel] = Mutation(REMOVE_TASK_LABEL_DEFINITION)
        self.remove_task_label_script.default(remove_task_label_removed_default())
        self.add_task_label_script: Mutation[AddTaskLabelInput, TaskLabelSummary] = Mutation(ADD_TASK_LABEL_DEFINITION)
        self.add_task_label_script.default(add_task_label_added_default())
        self.list_comments_script: Query[ListCommentsInput, CommentsPage] = Query(LIST_COMMENTS_DEFINITION)
        self.list_comments_script.default(list_comments_listed_default())
        self.get_comment_script: Query[GetCommentInput, CommentSummary] = Query(GET_COMMENT_DEFINITION)
        self.get_comment_script.default(get_comment_found_default())
        self.delete_comment_script: Mutation[DeleteCommentInput, DeletedComment] = Mutation(DELETE_COMMENT_DEFINITION)
        self.delete_comment_script.default(delete_comment_deleted_default())
        self.create_comment_script: Mutation[CreateCommentInput, CommentSummary] = Mutation(CREATE_COMMENT_DEFINITION)
        self.create_comment_script.default(create_comment_created_default())
        self.list_sections_script: Query[ListSectionsInput, SectionsPage] = Query(LIST_SECTIONS_DEFINITION)
        self.list_sections_script.default(list_sections_listed_default())
        self.get_section_script: Query[GetSectionInput, SectionSummary] = Query(GET_SECTION_DEFINITION)
        self.get_section_script.default(get_section_found_default())
        self.update_section_script: Mutation[UpdateSectionInput, SectionSummary] = Mutation(UPDATE_SECTION_DEFINITION)
        self.update_section_script.default(update_section_updated_default())
        self.create_section_script: Mutation[CreateSectionInput, SectionSummary] = Mutation(CREATE_SECTION_DEFINITION)
        self.create_section_script.default(create_section_created_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectsPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.get_project_script: Query[GetProjectInput, ProjectSummary] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.update_project_script: Mutation[UpdateProjectInput, ProjectSummary] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_updated_default())
        self.create_project_script: Mutation[CreateProjectInput, ProjectSummary] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_created_default())
        self.list_tasks_script: Query[ListTasksInput, TasksPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self.get_task_script: Query[GetTaskInput, TaskSummary] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self.update_task_script: Mutation[UpdateTaskInput, TaskSummary] = Mutation(UPDATE_TASK_DEFINITION)
        self.update_task_script.default(update_task_updated_default())
        self.create_task_script: Mutation[CreateTaskInput, TaskSummary] = Mutation(CREATE_TASK_DEFINITION)
        self.create_task_script.default(create_task_created_default())
        self._connection = new_connection_with_operations(
            list_checklist_items=self.list_checklist_items_script,
            get_checklist_item=self.get_checklist_item_script,
            update_checklist_item=self.update_checklist_item_script,
            delete_checklist_item=self.delete_checklist_item_script,
            create_checklist_item=self.create_checklist_item_script,
            list_task_checklists=self.list_task_checklists_script,
            get_checklist=self.get_checklist_script,
            update_checklist=self.update_checklist_script,
            delete_checklist=self.delete_checklist_script,
            create_task_checklist=self.create_task_checklist_script,
            list_project_labels=self.list_project_labels_script,
            list_task_labels=self.list_task_labels_script,
            remove_task_label=self.remove_task_label_script,
            add_task_label=self.add_task_label_script,
            list_comments=self.list_comments_script,
            get_comment=self.get_comment_script,
            delete_comment=self.delete_comment_script,
            create_comment=self.create_comment_script,
            list_sections=self.list_sections_script,
            get_section=self.get_section_script,
            update_section=self.update_section_script,
            create_section=self.create_section_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            update_project=self.update_project_script,
            create_project=self.create_project_script,
            list_tasks=self.list_tasks_script,
            get_task=self.get_task_script,
            update_task=self.update_task_script,
            create_task=self.create_task_script,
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
    "update_checklist_item_updated",
    "update_checklist_item_not_found",
    "update_checklist_item_provider_rejected",
    "update_checklist_item_invalid_response",
    "update_checklist_item_defect",
    "update_checklist_item_retry",
    "update_checklist_item_updated_default",
    "delete_checklist_item_deleted",
    "delete_checklist_item_not_found",
    "delete_checklist_item_provider_rejected",
    "delete_checklist_item_defect",
    "delete_checklist_item_retry",
    "delete_checklist_item_deleted_default",
    "create_checklist_item_created",
    "create_checklist_item_provider_rejected",
    "create_checklist_item_uncertain",
    "create_checklist_item_defect",
    "create_checklist_item_retry",
    "create_checklist_item_created_default",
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
    "update_checklist_updated",
    "update_checklist_not_found",
    "update_checklist_provider_rejected",
    "update_checklist_invalid_response",
    "update_checklist_defect",
    "update_checklist_retry",
    "update_checklist_updated_default",
    "delete_checklist_deleted",
    "delete_checklist_not_found",
    "delete_checklist_provider_rejected",
    "delete_checklist_defect",
    "delete_checklist_retry",
    "delete_checklist_deleted_default",
    "create_task_checklist_created",
    "create_task_checklist_provider_rejected",
    "create_task_checklist_uncertain",
    "create_task_checklist_defect",
    "create_task_checklist_retry",
    "create_task_checklist_created_default",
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
    "remove_task_label_removed",
    "remove_task_label_not_found",
    "remove_task_label_provider_rejected",
    "remove_task_label_defect",
    "remove_task_label_retry",
    "remove_task_label_removed_default",
    "add_task_label_added",
    "add_task_label_provider_rejected",
    "add_task_label_uncertain",
    "add_task_label_defect",
    "add_task_label_retry",
    "add_task_label_added_default",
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
    "delete_comment_deleted",
    "delete_comment_not_found",
    "delete_comment_provider_rejected",
    "delete_comment_defect",
    "delete_comment_retry",
    "delete_comment_deleted_default",
    "create_comment_created",
    "create_comment_provider_rejected",
    "create_comment_uncertain",
    "create_comment_defect",
    "create_comment_retry",
    "create_comment_created_default",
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
    "update_section_updated",
    "update_section_not_found",
    "update_section_provider_rejected",
    "update_section_invalid_response",
    "update_section_defect",
    "update_section_retry",
    "update_section_updated_default",
    "create_section_created",
    "create_section_provider_rejected",
    "create_section_uncertain",
    "create_section_defect",
    "create_section_retry",
    "create_section_created_default",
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
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_invalid_response",
    "update_project_defect",
    "update_project_retry",
    "update_project_updated_default",
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_uncertain",
    "create_project_defect",
    "create_project_retry",
    "create_project_created_default",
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
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_invalid_response",
    "update_task_defect",
    "update_task_retry",
    "update_task_updated_default",
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_uncertain",
    "create_task_defect",
    "create_task_retry",
    "create_task_created_default",
]
