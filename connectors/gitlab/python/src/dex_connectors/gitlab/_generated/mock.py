# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateIssueCommentInput, CreateIssueInput, CreateReleaseInput, DeleteIssueOutput, DeleteReleaseOutput, EditIssueInput, GetIssueInput, GetProjectInput, GetReleaseInput, Issue, IssueComment, IssuesPage, ListIssuesInput, ListReleasesInput, ListRepositoryTreeInput, ListUserProjectsInput, Project, Release, ReleasesPage, RepositoryTreeEntry, RepositoryTreePage, UpdateIssueLabelsInput, UpdateReleaseInput, UserProjectsPage
from .definitions import CONNECTOR_ID, CREATED, CREATE_ISSUE_COMMENT_DEFINITION, CREATE_ISSUE_DEFINITION, CREATE_RELEASE_DEFINITION, DEFECT, DELETED, DELETE_ISSUE_DEFINITION, DELETE_RELEASE_DEFINITION, EDIT_ISSUE_DEFINITION, FOUND, GET_ISSUE_DEFINITION, GET_PROJECT_DEFINITION, GET_RELEASE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ISSUES_DEFINITION, LIST_RELEASES_DEFINITION, LIST_REPOSITORY_TREE_DEFINITION, LIST_USER_PROJECTS_DEFINITION, LOCKED, LOCK_ISSUE_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_ISSUE_LABELS_DEFINITION, UPDATE_RELEASE_DEFINITION

def create_issue_created(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_issue_created, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_issue_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_issue_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_uncertain(value: Issue, failure: Failure) -> Case[Issue]:
    return Case.uncertain(value, failure)

setattr(create_issue_uncertain, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(create_issue_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_created_default() -> Case[Issue]:
    return Case.branch_result(CREATED, Issue(id=123, iid=7, title='Review release notes', labels=(), web_url='https://gitlab.com/meridian/web/-/issues/7'))

setattr(create_issue_created_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_comment_created(value: IssueComment, failure: Failure | None = None) -> Case[IssueComment]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_issue_comment_created, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_comment_provider_rejected(value: IssueComment, failure: Failure | None = None) -> Case[IssueComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_issue_comment_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_comment_defect(value: IssueComment, failure: Failure | None = None) -> Case[IssueComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_issue_comment_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_comment_uncertain(value: IssueComment, failure: Failure) -> Case[IssueComment]:
    return Case.uncertain(value, failure)

setattr(create_issue_comment_uncertain, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[IssueComment]:
    return Case.retry(failure, after_seconds)

setattr(create_issue_comment_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_issue_comment_created_default() -> Case[IssueComment]:
    return Case.branch_result(CREATED, IssueComment(id=45, body='Reviewed'))

setattr(create_issue_comment_created_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_issue_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_issue_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_issue_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_issue_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_issue_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(get_issue_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_issue_found_default() -> Case[Issue]:
    return Case.branch_result(FOUND, Issue(id=123, iid=7, title='Review release notes', labels=(), web_url='https://gitlab.com/meridian/web/-/issues/7'))

setattr(get_issue_found_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_updated(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(UPDATED, value, failure)

setattr(edit_issue_updated, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(edit_issue_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(edit_issue_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(edit_issue_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(edit_issue_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(edit_issue_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def edit_issue_updated_default() -> Case[Issue]:
    return Case.branch_result(UPDATED, Issue(id=123, iid=7, title='Revised release notes', labels=(), web_url='https://gitlab.com/meridian/web/-/issues/7'))

setattr(edit_issue_updated_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_locked(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(LOCKED, value, failure)

setattr(lock_issue_locked, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(lock_issue_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(lock_issue_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(lock_issue_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(lock_issue_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(lock_issue_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def lock_issue_locked_default() -> Case[Issue]:
    return Case.branch_result(LOCKED, Issue(id=123, iid=7, title='Review release notes', labels=(), web_url='https://gitlab.com/meridian/web/-/issues/7'))

setattr(lock_issue_locked_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_issue_deleted(value: DeleteIssueOutput, failure: Failure | None = None) -> Case[DeleteIssueOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_issue_deleted, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_issue_not_found(value: DeleteIssueOutput, failure: Failure | None = None) -> Case[DeleteIssueOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_issue_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_issue_provider_rejected(value: DeleteIssueOutput, failure: Failure | None = None) -> Case[DeleteIssueOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_issue_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_issue_defect(value: DeleteIssueOutput, failure: Failure | None = None) -> Case[DeleteIssueOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_issue_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteIssueOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_issue_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_issue_deleted_default() -> Case[DeleteIssueOutput]:
    return Case.branch_result(DELETED, DeleteIssueOutput(project_id='meridian/web', issue_iid=7))

setattr(delete_issue_deleted_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_project_found_default() -> Case[Project]:
    return Case.branch_result(FOUND, Project(id=42, name='Meridian Web', path_with_namespace='meridian/web', web_url='https://gitlab.com/meridian/web'))

setattr(get_project_found_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_listed(value: IssuesPage, failure: Failure | None = None) -> Case[IssuesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_issues_listed, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_not_found(value: IssuesPage, failure: Failure | None = None) -> Case[IssuesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_issues_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_provider_rejected(value: IssuesPage, failure: Failure | None = None) -> Case[IssuesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_issues_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_invalid_response(value: IssuesPage, failure: Failure | None = None) -> Case[IssuesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_issues_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_defect(value: IssuesPage, failure: Failure | None = None) -> Case[IssuesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_issues_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_retry(failure: Failure, after_seconds: float = 0) -> Case[IssuesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_issues_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_issues_listed_default() -> Case[IssuesPage]:
    return Case.branch_result(LISTED, IssuesPage(issues=(Issue(id=123, iid=7, title='Review release notes', labels=('review',), web_url='https://gitlab.com/meridian/web/-/issues/7'),)))

setattr(list_issues_listed_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_updated(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_issue_labels_updated, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_not_found(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_issue_labels_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_provider_rejected(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_issue_labels_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_invalid_response(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_issue_labels_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_defect(value: Issue, failure: Failure | None = None) -> Case[Issue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_issue_labels_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[Issue]:
    return Case.retry(failure, after_seconds)

setattr(update_issue_labels_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_issue_labels_updated_default() -> Case[Issue]:
    return Case.branch_result(UPDATED, Issue(id=123, iid=7, title='Review release notes', labels=('review', 'ready'), web_url='https://gitlab.com/meridian/web/-/issues/7'))

setattr(update_issue_labels_updated_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_release_created(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_release_created, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_release_provider_rejected(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_release_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_release_defect(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_release_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_release_uncertain(value: Release, failure: Failure) -> Case[Release]:
    return Case.uncertain(value, failure)

setattr(create_release_uncertain, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_release_retry(failure: Failure, after_seconds: float = 0) -> Case[Release]:
    return Case.retry(failure, after_seconds)

setattr(create_release_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def create_release_created_default() -> Case[Release]:
    return Case.branch_result(CREATED, Release(tag_name='v1.2.0', name='Release 1.2', description='Notes'))

setattr(create_release_created_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_found(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_release_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_not_found(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_release_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_provider_rejected(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_release_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_invalid_response(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_release_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_defect(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_release_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_retry(failure: Failure, after_seconds: float = 0) -> Case[Release]:
    return Case.retry(failure, after_seconds)

setattr(get_release_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def get_release_found_default() -> Case[Release]:
    return Case.branch_result(FOUND, Release(tag_name='v1.2.0', name='Release 1.2', description='Notes'))

setattr(get_release_found_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_listed(value: ReleasesPage, failure: Failure | None = None) -> Case[ReleasesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_releases_listed, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_not_found(value: ReleasesPage, failure: Failure | None = None) -> Case[ReleasesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_releases_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_provider_rejected(value: ReleasesPage, failure: Failure | None = None) -> Case[ReleasesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_releases_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_invalid_response(value: ReleasesPage, failure: Failure | None = None) -> Case[ReleasesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_releases_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_defect(value: ReleasesPage, failure: Failure | None = None) -> Case[ReleasesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_releases_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_retry(failure: Failure, after_seconds: float = 0) -> Case[ReleasesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_releases_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_releases_listed_default() -> Case[ReleasesPage]:
    return Case.branch_result(LISTED, ReleasesPage(releases=(Release(tag_name='v1.2.0', name='Release 1.2', description='Notes'),)))

setattr(list_releases_listed_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_updated(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_release_updated, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_not_found(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_release_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_provider_rejected(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_release_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_invalid_response(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_release_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_defect(value: Release, failure: Failure | None = None) -> Case[Release]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_release_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_retry(failure: Failure, after_seconds: float = 0) -> Case[Release]:
    return Case.retry(failure, after_seconds)

setattr(update_release_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def update_release_updated_default() -> Case[Release]:
    return Case.branch_result(UPDATED, Release(tag_name='v1.2.0', name='Release 1.2 revised', description='Notes'))

setattr(update_release_updated_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_deleted(value: DeleteReleaseOutput, failure: Failure | None = None) -> Case[DeleteReleaseOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_release_deleted, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_not_found(value: DeleteReleaseOutput, failure: Failure | None = None) -> Case[DeleteReleaseOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_release_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_provider_rejected(value: DeleteReleaseOutput, failure: Failure | None = None) -> Case[DeleteReleaseOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_release_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_invalid_response(value: DeleteReleaseOutput, failure: Failure | None = None) -> Case[DeleteReleaseOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_release_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_defect(value: DeleteReleaseOutput, failure: Failure | None = None) -> Case[DeleteReleaseOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_release_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteReleaseOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_release_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def delete_release_deleted_default() -> Case[DeleteReleaseOutput]:
    return Case.branch_result(DELETED, DeleteReleaseOutput(project_id='meridian/web', tag_name='v1.2.0'))

setattr(delete_release_deleted_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_listed(value: RepositoryTreePage, failure: Failure | None = None) -> Case[RepositoryTreePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_repository_tree_listed, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_not_found(value: RepositoryTreePage, failure: Failure | None = None) -> Case[RepositoryTreePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_repository_tree_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_provider_rejected(value: RepositoryTreePage, failure: Failure | None = None) -> Case[RepositoryTreePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_repository_tree_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_invalid_response(value: RepositoryTreePage, failure: Failure | None = None) -> Case[RepositoryTreePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_repository_tree_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_defect(value: RepositoryTreePage, failure: Failure | None = None) -> Case[RepositoryTreePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_repository_tree_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_retry(failure: Failure, after_seconds: float = 0) -> Case[RepositoryTreePage]:
    return Case.retry(failure, after_seconds)

setattr(list_repository_tree_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_repository_tree_listed_default() -> Case[RepositoryTreePage]:
    return Case.branch_result(LISTED, RepositoryTreePage(entries=(RepositoryTreeEntry(id='abc123', name='main.go', path='cmd/main.go', type='blob'),)))

setattr(list_repository_tree_listed_default, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_listed(value: UserProjectsPage, failure: Failure | None = None) -> Case[UserProjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_user_projects_listed, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_not_found(value: UserProjectsPage, failure: Failure | None = None) -> Case[UserProjectsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_user_projects_not_found, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_provider_rejected(value: UserProjectsPage, failure: Failure | None = None) -> Case[UserProjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_user_projects_provider_rejected, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_invalid_response(value: UserProjectsPage, failure: Failure | None = None) -> Case[UserProjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_user_projects_invalid_response, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_defect(value: UserProjectsPage, failure: Failure | None = None) -> Case[UserProjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_user_projects_defect, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[UserProjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_user_projects_retry, '__module__', "dex_connectors.gitlab.gitlabmock")

def list_user_projects_listed_default() -> Case[UserProjectsPage]:
    return Case.branch_result(LISTED, UserProjectsPage(projects=(Project(id=123, name='web', path_with_namespace='meridian/web', web_url='https://gitlab.com/meridian/web'),)))

setattr(list_user_projects_listed_default, '__module__', "dex_connectors.gitlab.gitlabmock")


class Mock:

    def __init__(self, connection_name: str = "gitlab") -> None:
        self.create_issue_script: Mutation[CreateIssueInput, Issue] = Mutation(CREATE_ISSUE_DEFINITION)
        self.create_issue_script.default(create_issue_created_default())
        self.create_issue_comment_script: Mutation[CreateIssueCommentInput, IssueComment] = Mutation(CREATE_ISSUE_COMMENT_DEFINITION)
        self.create_issue_comment_script.default(create_issue_comment_created_default())
        self.get_issue_script: Query[GetIssueInput, Issue] = Query(GET_ISSUE_DEFINITION)
        self.get_issue_script.default(get_issue_found_default())
        self.edit_issue_script: Mutation[EditIssueInput, Issue] = Mutation(EDIT_ISSUE_DEFINITION)
        self.edit_issue_script.default(edit_issue_updated_default())
        self.lock_issue_script: Mutation[GetIssueInput, Issue] = Mutation(LOCK_ISSUE_DEFINITION)
        self.lock_issue_script.default(lock_issue_locked_default())
        self.delete_issue_script: Mutation[GetIssueInput, DeleteIssueOutput] = Mutation(DELETE_ISSUE_DEFINITION)
        self.delete_issue_script.default(delete_issue_deleted_default())
        self.get_project_script: Query[GetProjectInput, Project] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.list_issues_script: Query[ListIssuesInput, IssuesPage] = Query(LIST_ISSUES_DEFINITION)
        self.list_issues_script.default(list_issues_listed_default())
        self.update_issue_labels_script: Mutation[UpdateIssueLabelsInput, Issue] = Mutation(UPDATE_ISSUE_LABELS_DEFINITION)
        self.update_issue_labels_script.default(update_issue_labels_updated_default())
        self.create_release_script: Mutation[CreateReleaseInput, Release] = Mutation(CREATE_RELEASE_DEFINITION)
        self.create_release_script.default(create_release_created_default())
        self.get_release_script: Query[GetReleaseInput, Release] = Query(GET_RELEASE_DEFINITION)
        self.get_release_script.default(get_release_found_default())
        self.list_releases_script: Query[ListReleasesInput, ReleasesPage] = Query(LIST_RELEASES_DEFINITION)
        self.list_releases_script.default(list_releases_listed_default())
        self.update_release_script: Mutation[UpdateReleaseInput, Release] = Mutation(UPDATE_RELEASE_DEFINITION)
        self.update_release_script.default(update_release_updated_default())
        self.delete_release_script: Mutation[GetReleaseInput, DeleteReleaseOutput] = Mutation(DELETE_RELEASE_DEFINITION)
        self.delete_release_script.default(delete_release_deleted_default())
        self.list_repository_tree_script: Query[ListRepositoryTreeInput, RepositoryTreePage] = Query(LIST_REPOSITORY_TREE_DEFINITION)
        self.list_repository_tree_script.default(list_repository_tree_listed_default())
        self.list_user_projects_script: Query[ListUserProjectsInput, UserProjectsPage] = Query(LIST_USER_PROJECTS_DEFINITION)
        self.list_user_projects_script.default(list_user_projects_listed_default())
        self._connection = new_connection_with_operations(
            create_issue=self.create_issue_script,
            create_issue_comment=self.create_issue_comment_script,
            get_issue=self.get_issue_script,
            edit_issue=self.edit_issue_script,
            lock_issue=self.lock_issue_script,
            delete_issue=self.delete_issue_script,
            get_project=self.get_project_script,
            list_issues=self.list_issues_script,
            update_issue_labels=self.update_issue_labels_script,
            create_release=self.create_release_script,
            get_release=self.get_release_script,
            list_releases=self.list_releases_script,
            update_release=self.update_release_script,
            delete_release=self.delete_release_script,
            list_repository_tree=self.list_repository_tree_script,
            list_user_projects=self.list_user_projects_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.gitlab.gitlabmock")

__all__ = [
    "Mock",
    "create_issue_created",
    "create_issue_provider_rejected",
    "create_issue_defect",
    "create_issue_uncertain",
    "create_issue_retry",
    "create_issue_created_default",
    "create_issue_comment_created",
    "create_issue_comment_provider_rejected",
    "create_issue_comment_defect",
    "create_issue_comment_uncertain",
    "create_issue_comment_retry",
    "create_issue_comment_created_default",
    "get_issue_found",
    "get_issue_not_found",
    "get_issue_provider_rejected",
    "get_issue_invalid_response",
    "get_issue_defect",
    "get_issue_retry",
    "get_issue_found_default",
    "edit_issue_updated",
    "edit_issue_not_found",
    "edit_issue_provider_rejected",
    "edit_issue_invalid_response",
    "edit_issue_defect",
    "edit_issue_retry",
    "edit_issue_updated_default",
    "lock_issue_locked",
    "lock_issue_not_found",
    "lock_issue_provider_rejected",
    "lock_issue_invalid_response",
    "lock_issue_defect",
    "lock_issue_retry",
    "lock_issue_locked_default",
    "delete_issue_deleted",
    "delete_issue_not_found",
    "delete_issue_provider_rejected",
    "delete_issue_defect",
    "delete_issue_retry",
    "delete_issue_deleted_default",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_found_default",
    "list_issues_listed",
    "list_issues_not_found",
    "list_issues_provider_rejected",
    "list_issues_invalid_response",
    "list_issues_defect",
    "list_issues_retry",
    "list_issues_listed_default",
    "update_issue_labels_updated",
    "update_issue_labels_not_found",
    "update_issue_labels_provider_rejected",
    "update_issue_labels_invalid_response",
    "update_issue_labels_defect",
    "update_issue_labels_retry",
    "update_issue_labels_updated_default",
    "create_release_created",
    "create_release_provider_rejected",
    "create_release_defect",
    "create_release_uncertain",
    "create_release_retry",
    "create_release_created_default",
    "get_release_found",
    "get_release_not_found",
    "get_release_provider_rejected",
    "get_release_invalid_response",
    "get_release_defect",
    "get_release_retry",
    "get_release_found_default",
    "list_releases_listed",
    "list_releases_not_found",
    "list_releases_provider_rejected",
    "list_releases_invalid_response",
    "list_releases_defect",
    "list_releases_retry",
    "list_releases_listed_default",
    "update_release_updated",
    "update_release_not_found",
    "update_release_provider_rejected",
    "update_release_invalid_response",
    "update_release_defect",
    "update_release_retry",
    "update_release_updated_default",
    "delete_release_deleted",
    "delete_release_not_found",
    "delete_release_provider_rejected",
    "delete_release_invalid_response",
    "delete_release_defect",
    "delete_release_retry",
    "delete_release_deleted_default",
    "list_repository_tree_listed",
    "list_repository_tree_not_found",
    "list_repository_tree_provider_rejected",
    "list_repository_tree_invalid_response",
    "list_repository_tree_defect",
    "list_repository_tree_retry",
    "list_repository_tree_listed_default",
    "list_user_projects_listed",
    "list_user_projects_not_found",
    "list_user_projects_provider_rejected",
    "list_user_projects_invalid_response",
    "list_user_projects_defect",
    "list_user_projects_retry",
    "list_user_projects_listed_default",
]
