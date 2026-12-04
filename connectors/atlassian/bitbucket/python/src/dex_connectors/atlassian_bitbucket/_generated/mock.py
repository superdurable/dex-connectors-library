# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Branch, BranchPage, BranchRefInput, BranchTarget, CreateBranchInput, CreatePullRequestCommentInput, CreatePullRequestInput, CreateRepositoryInput, DeleteRepositoryInput, DeletedBranch, DeletedPullRequestComment, DeletedRepository, GetPullRequestInput, GetRepositoryInput, ListBranchesInput, ListPullRequestsInput, ListRepositoriesInput, PullRequest, PullRequestActionInput, PullRequestComment, PullRequestCommentContent, PullRequestCommentIDInput, PullRequestCommentPage, PullRequestCommentResolution, PullRequestPage, Repository, RepositoryEvent, RepositoryEventReceivedTriggerConfiguration, RepositoryPage, RepositoryPushChange, UpdatePullRequestCommentInput, UpdatePullRequestTitleInput, UpdateRepositoryInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_BRANCH_DEFINITION, CREATE_PULL_REQUEST_COMMENT_DEFINITION, CREATE_PULL_REQUEST_DEFINITION, CREATE_REPOSITORY_DEFINITION, DECLINED, DECLINE_PULL_REQUEST_DEFINITION, DEFECT, DELETED, DELETE_BRANCH_DEFINITION, DELETE_PULL_REQUEST_COMMENT_DEFINITION, DELETE_REPOSITORY_DEFINITION, FOUND, GET_BRANCH_DEFINITION, GET_PULL_REQUEST_COMMENT_DEFINITION, GET_PULL_REQUEST_DEFINITION, GET_REPOSITORY_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BRANCHES_DEFINITION, LIST_PULL_REQUESTS_DEFINITION, LIST_PULL_REQUEST_COMMENTS_DEFINITION, LIST_REPOSITORIES_DEFINITION, MERGED, MERGE_PULL_REQUEST_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RESOLVED, RESOLVE_PULL_REQUEST_COMMENT_DEFINITION, UNCERTAIN, UNRESOLVED, UNRESOLVE_PULL_REQUEST_COMMENT_DEFINITION, UPDATED, UPDATE_PULL_REQUEST_COMMENT_DEFINITION, UPDATE_PULL_REQUEST_TITLE_DEFINITION, UPDATE_REPOSITORY_DEFINITION

def list_branches_listed(value: BranchPage, failure: Failure | None = None) -> Case[BranchPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_branches_listed, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_branches_not_found(value: BranchPage, failure: Failure | None = None) -> Case[BranchPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_branches_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_branches_provider_rejected(value: BranchPage, failure: Failure | None = None) -> Case[BranchPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_branches_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_branches_invalid_response(value: BranchPage, failure: Failure | None = None) -> Case[BranchPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_branches_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_branches_defect(value: BranchPage, failure: Failure | None = None) -> Case[BranchPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_branches_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_branches_retry(failure: Failure, after_seconds: float = 0) -> Case[BranchPage]:
    return Case.retry(failure, after_seconds)

setattr(list_branches_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_branches_listed_default() -> Case[BranchPage]:
    return Case.branch_result(LISTED, BranchPage(values=(Branch(name='feature/tests', target=BranchTarget(hash='0123456789abcdef0123456789abcdef01234567')),), page=1, pagelen=10))

setattr(list_branches_listed_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_found(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_branch_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_not_found(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_branch_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_provider_rejected(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_branch_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_invalid_response(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_branch_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_defect(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_branch_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_retry(failure: Failure, after_seconds: float = 0) -> Case[Branch]:
    return Case.retry(failure, after_seconds)

setattr(get_branch_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_branch_found_default() -> Case[Branch]:
    return Case.branch_result(FOUND, Branch(name='feature/tests', target=BranchTarget(hash='0123456789abcdef0123456789abcdef01234567')))

setattr(get_branch_found_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_created(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_branch_created, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_not_found(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_branch_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_provider_rejected(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_branch_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_invalid_response(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_branch_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_defect(value: Branch, failure: Failure | None = None) -> Case[Branch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_branch_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_retry(failure: Failure, after_seconds: float = 0) -> Case[Branch]:
    return Case.retry(failure, after_seconds)

setattr(create_branch_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_branch_created_default() -> Case[Branch]:
    return Case.branch_result(CREATED, Branch(name='feature/tests', target=BranchTarget(hash='0123456789abcdef0123456789abcdef01234567')))

setattr(create_branch_created_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_branch_deleted(value: DeletedBranch, failure: Failure | None = None) -> Case[DeletedBranch]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_branch_deleted, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_branch_not_found(value: DeletedBranch, failure: Failure | None = None) -> Case[DeletedBranch]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_branch_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_branch_provider_rejected(value: DeletedBranch, failure: Failure | None = None) -> Case[DeletedBranch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_branch_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_branch_defect(value: DeletedBranch, failure: Failure | None = None) -> Case[DeletedBranch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_branch_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_branch_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedBranch]:
    return Case.retry(failure, after_seconds)

setattr(delete_branch_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_branch_deleted_default() -> Case[DeletedBranch]:
    return Case.branch_result(DELETED, DeletedBranch(workspace='meridian', repository='api', name='feature/tests'))

setattr(delete_branch_deleted_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_listed(value: PullRequestCommentPage, failure: Failure | None = None) -> Case[PullRequestCommentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_pull_request_comments_listed, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_not_found(value: PullRequestCommentPage, failure: Failure | None = None) -> Case[PullRequestCommentPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_pull_request_comments_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_provider_rejected(value: PullRequestCommentPage, failure: Failure | None = None) -> Case[PullRequestCommentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_pull_request_comments_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_invalid_response(value: PullRequestCommentPage, failure: Failure | None = None) -> Case[PullRequestCommentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_pull_request_comments_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_defect(value: PullRequestCommentPage, failure: Failure | None = None) -> Case[PullRequestCommentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_pull_request_comments_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestCommentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_pull_request_comments_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_request_comments_listed_default() -> Case[PullRequestCommentPage]:
    return Case.branch_result(LISTED, PullRequestCommentPage(values=(PullRequestComment(id=3, content=PullRequestCommentContent(raw='Looks good'), deleted=False),), page=1, pagelen=10))

setattr(list_pull_request_comments_listed_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_found(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_pull_request_comment_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_not_found(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_pull_request_comment_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_provider_rejected(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_pull_request_comment_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_invalid_response(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_pull_request_comment_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_defect(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_pull_request_comment_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestComment]:
    return Case.retry(failure, after_seconds)

setattr(get_pull_request_comment_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_comment_found_default() -> Case[PullRequestComment]:
    return Case.branch_result(FOUND, PullRequestComment(id=3, content=PullRequestCommentContent(raw='Looks good'), deleted=False))

setattr(get_pull_request_comment_found_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_comment_created(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_pull_request_comment_created, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_comment_provider_rejected(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_pull_request_comment_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_comment_defect(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_pull_request_comment_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_comment_uncertain(value: PullRequestComment, failure: Failure) -> Case[PullRequestComment]:
    return Case.uncertain(value, failure)

setattr(create_pull_request_comment_uncertain, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestComment]:
    return Case.retry(failure, after_seconds)

setattr(create_pull_request_comment_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_comment_created_default() -> Case[PullRequestComment]:
    return Case.branch_result(CREATED, PullRequestComment(id=3, content=PullRequestCommentContent(raw='Looks good'), deleted=False))

setattr(create_pull_request_comment_created_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_updated(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_pull_request_comment_updated, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_not_found(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_pull_request_comment_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_provider_rejected(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_pull_request_comment_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_invalid_response(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_pull_request_comment_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_defect(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_pull_request_comment_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestComment]:
    return Case.retry(failure, after_seconds)

setattr(update_pull_request_comment_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_comment_updated_default() -> Case[PullRequestComment]:
    return Case.branch_result(UPDATED, PullRequestComment(id=3, content=PullRequestCommentContent(raw='Looks good'), deleted=False))

setattr(update_pull_request_comment_updated_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_pull_request_comment_deleted(value: DeletedPullRequestComment, failure: Failure | None = None) -> Case[DeletedPullRequestComment]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_pull_request_comment_deleted, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_pull_request_comment_not_found(value: DeletedPullRequestComment, failure: Failure | None = None) -> Case[DeletedPullRequestComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_pull_request_comment_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_pull_request_comment_provider_rejected(value: DeletedPullRequestComment, failure: Failure | None = None) -> Case[DeletedPullRequestComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_pull_request_comment_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_pull_request_comment_defect(value: DeletedPullRequestComment, failure: Failure | None = None) -> Case[DeletedPullRequestComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_pull_request_comment_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_pull_request_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedPullRequestComment]:
    return Case.retry(failure, after_seconds)

setattr(delete_pull_request_comment_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_pull_request_comment_deleted_default() -> Case[DeletedPullRequestComment]:
    return Case.branch_result(DELETED, DeletedPullRequestComment(workspace='meridian', repository='api', pull_request_id=7, comment_id=3))

setattr(delete_pull_request_comment_deleted_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_resolved(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(RESOLVED, value, failure)

setattr(resolve_pull_request_comment_resolved, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_not_found(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(resolve_pull_request_comment_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_provider_rejected(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(resolve_pull_request_comment_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_invalid_response(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(resolve_pull_request_comment_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_defect(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(resolve_pull_request_comment_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestComment]:
    return Case.retry(failure, after_seconds)

setattr(resolve_pull_request_comment_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def resolve_pull_request_comment_resolved_default() -> Case[PullRequestComment]:
    return Case.branch_result(RESOLVED, PullRequestComment(id=3, content=PullRequestCommentContent(raw='Looks good'), deleted=False, resolution=PullRequestCommentResolution(created_on='2026-01-01T00:00:00Z')))

setattr(resolve_pull_request_comment_resolved_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_unresolved(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(UNRESOLVED, value, failure)

setattr(unresolve_pull_request_comment_unresolved, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_not_found(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(unresolve_pull_request_comment_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_provider_rejected(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unresolve_pull_request_comment_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_invalid_response(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unresolve_pull_request_comment_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_defect(value: PullRequestComment, failure: Failure | None = None) -> Case[PullRequestComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unresolve_pull_request_comment_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestComment]:
    return Case.retry(failure, after_seconds)

setattr(unresolve_pull_request_comment_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def unresolve_pull_request_comment_unresolved_default() -> Case[PullRequestComment]:
    return Case.branch_result(UNRESOLVED, PullRequestComment(id=3, content=PullRequestCommentContent(raw='Looks good'), deleted=False))

setattr(unresolve_pull_request_comment_unresolved_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_created(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_pull_request_created, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_provider_rejected(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_pull_request_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_defect(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_pull_request_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_uncertain(value: PullRequest, failure: Failure) -> Case[PullRequest]:
    return Case.uncertain(value, failure)

setattr(create_pull_request_uncertain, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequest]:
    return Case.retry(failure, after_seconds)

setattr(create_pull_request_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_pull_request_created_default() -> Case[PullRequest]:
    return Case.branch_result(CREATED, PullRequest(id=8, title='Add client tests', state='OPEN'))

setattr(create_pull_request_created_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_merged(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(MERGED, value, failure)

setattr(merge_pull_request_merged, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_not_found(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(merge_pull_request_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_provider_rejected(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(merge_pull_request_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_invalid_response(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(merge_pull_request_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_defect(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(DEFECT, value, failure)

setattr(merge_pull_request_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequest]:
    return Case.retry(failure, after_seconds)

setattr(merge_pull_request_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def merge_pull_request_merged_default() -> Case[PullRequest]:
    return Case.branch_result(MERGED, PullRequest(id=7, title='Add client tests', state='MERGED'))

setattr(merge_pull_request_merged_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_declined(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(DECLINED, value, failure)

setattr(decline_pull_request_declined, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_not_found(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(decline_pull_request_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_provider_rejected(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(decline_pull_request_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_invalid_response(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(decline_pull_request_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_defect(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(DEFECT, value, failure)

setattr(decline_pull_request_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequest]:
    return Case.retry(failure, after_seconds)

setattr(decline_pull_request_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def decline_pull_request_declined_default() -> Case[PullRequest]:
    return Case.branch_result(DECLINED, PullRequest(id=7, title='Add client tests', state='DECLINED'))

setattr(decline_pull_request_declined_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_created(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_repository_created, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_not_found(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_repository_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_provider_rejected(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_repository_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_invalid_response(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_repository_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_defect(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_repository_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_retry(failure: Failure, after_seconds: float = 0) -> Case[Repository]:
    return Case.retry(failure, after_seconds)

setattr(create_repository_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def create_repository_created_default() -> Case[Repository]:
    return Case.branch_result(CREATED, Repository(uuid='{a1b2c3d4-1234-4567-89ab-1234567890ab}', name='Meridian API', full_name='meridian/api', is_private=True))

setattr(create_repository_created_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_updated(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_repository_updated, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_not_found(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_repository_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_provider_rejected(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_repository_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_invalid_response(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_repository_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_defect(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_repository_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_retry(failure: Failure, after_seconds: float = 0) -> Case[Repository]:
    return Case.retry(failure, after_seconds)

setattr(update_repository_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_repository_updated_default() -> Case[Repository]:
    return Case.branch_result(UPDATED, Repository(uuid='{a1b2c3d4-1234-4567-89ab-1234567890ab}', name='Meridian API', full_name='meridian/api', is_private=True))

setattr(update_repository_updated_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_deleted(value: DeletedRepository, failure: Failure | None = None) -> Case[DeletedRepository]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_repository_deleted, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_not_found(value: DeletedRepository, failure: Failure | None = None) -> Case[DeletedRepository]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_repository_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_provider_rejected(value: DeletedRepository, failure: Failure | None = None) -> Case[DeletedRepository]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_repository_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_invalid_response(value: DeletedRepository, failure: Failure | None = None) -> Case[DeletedRepository]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_repository_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_defect(value: DeletedRepository, failure: Failure | None = None) -> Case[DeletedRepository]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_repository_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedRepository]:
    return Case.retry(failure, after_seconds)

setattr(delete_repository_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def delete_repository_deleted_default() -> Case[DeletedRepository]:
    return Case.branch_result(DELETED, DeletedRepository(workspace='meridian', repository='api'))

setattr(delete_repository_deleted_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_found(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_repository_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_not_found(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_repository_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_provider_rejected(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_repository_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_invalid_response(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_repository_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_defect(value: Repository, failure: Failure | None = None) -> Case[Repository]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_repository_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_retry(failure: Failure, after_seconds: float = 0) -> Case[Repository]:
    return Case.retry(failure, after_seconds)

setattr(get_repository_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_repository_found_default() -> Case[Repository]:
    return Case.branch_result(FOUND, Repository(uuid='{a1b2c3d4-1234-4567-89ab-1234567890ab}', name='Meridian API', full_name='meridian/api', is_private=True))

setattr(get_repository_found_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_found(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_pull_request_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_not_found(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_pull_request_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_provider_rejected(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_pull_request_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_invalid_response(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_pull_request_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_defect(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_pull_request_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequest]:
    return Case.retry(failure, after_seconds)

setattr(get_pull_request_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def get_pull_request_found_default() -> Case[PullRequest]:
    return Case.branch_result(FOUND, PullRequest(id=7, title='Add client tests', state='OPEN'))

setattr(get_pull_request_found_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_updated(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_pull_request_title_updated, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_not_found(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_pull_request_title_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_provider_rejected(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_pull_request_title_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_invalid_response(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_pull_request_title_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_defect(value: PullRequest, failure: Failure | None = None) -> Case[PullRequest]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_pull_request_title_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequest]:
    return Case.retry(failure, after_seconds)

setattr(update_pull_request_title_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def update_pull_request_title_updated_default() -> Case[PullRequest]:
    return Case.branch_result(UPDATED, PullRequest(id=7, title='Add client and contract tests', state='OPEN'))

setattr(update_pull_request_title_updated_default, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_listed(value: RepositoryPage, failure: Failure | None = None) -> Case[RepositoryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_repositories_listed, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_not_found(value: RepositoryPage, failure: Failure | None = None) -> Case[RepositoryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_repositories_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_provider_rejected(value: RepositoryPage, failure: Failure | None = None) -> Case[RepositoryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_repositories_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_invalid_response(value: RepositoryPage, failure: Failure | None = None) -> Case[RepositoryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_repositories_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_defect(value: RepositoryPage, failure: Failure | None = None) -> Case[RepositoryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_repositories_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_retry(failure: Failure, after_seconds: float = 0) -> Case[RepositoryPage]:
    return Case.retry(failure, after_seconds)

setattr(list_repositories_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_repositories_default_answer() -> Case[RepositoryPage]:
    return Case.branch_result(LISTED, RepositoryPage(values=(Repository(uuid='{a1b2c3d4-1234-4567-89ab-1234567890ab}', name='Meridian API', full_name='meridian/api', is_private=True),), page=1, pagelen=10))

setattr(list_repositories_default_answer, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_listed(value: PullRequestPage, failure: Failure | None = None) -> Case[PullRequestPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_pull_requests_listed, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_not_found(value: PullRequestPage, failure: Failure | None = None) -> Case[PullRequestPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_pull_requests_not_found, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_provider_rejected(value: PullRequestPage, failure: Failure | None = None) -> Case[PullRequestPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_pull_requests_provider_rejected, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_invalid_response(value: PullRequestPage, failure: Failure | None = None) -> Case[PullRequestPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_pull_requests_invalid_response, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_defect(value: PullRequestPage, failure: Failure | None = None) -> Case[PullRequestPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_pull_requests_defect, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestPage]:
    return Case.retry(failure, after_seconds)

setattr(list_pull_requests_retry, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

def list_pull_requests_default_answer() -> Case[PullRequestPage]:
    return Case.branch_result(LISTED, PullRequestPage(values=(PullRequest(id=7, title='Add client tests', state='OPEN'),), page=1, pagelen=10))

setattr(list_pull_requests_default_answer, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")


class Mock:

    def __init__(self, connection_name: str = "bitbucket") -> None:
        self.list_branches_script: Query[ListBranchesInput, BranchPage] = Query(LIST_BRANCHES_DEFINITION)
        self.list_branches_script.default(list_branches_listed_default())
        self.get_branch_script: Query[BranchRefInput, Branch] = Query(GET_BRANCH_DEFINITION)
        self.get_branch_script.default(get_branch_found_default())
        self.create_branch_script: Mutation[CreateBranchInput, Branch] = Mutation(CREATE_BRANCH_DEFINITION)
        self.create_branch_script.default(create_branch_created_default())
        self.delete_branch_script: Mutation[BranchRefInput, DeletedBranch] = Mutation(DELETE_BRANCH_DEFINITION)
        self.delete_branch_script.default(delete_branch_deleted_default())
        self.list_pull_request_comments_script: Query[PullRequestActionInput, PullRequestCommentPage] = Query(LIST_PULL_REQUEST_COMMENTS_DEFINITION)
        self.list_pull_request_comments_script.default(list_pull_request_comments_listed_default())
        self.get_pull_request_comment_script: Query[PullRequestCommentIDInput, PullRequestComment] = Query(GET_PULL_REQUEST_COMMENT_DEFINITION)
        self.get_pull_request_comment_script.default(get_pull_request_comment_found_default())
        self.create_pull_request_comment_script: Mutation[CreatePullRequestCommentInput, PullRequestComment] = Mutation(CREATE_PULL_REQUEST_COMMENT_DEFINITION)
        self.create_pull_request_comment_script.default(create_pull_request_comment_created_default())
        self.update_pull_request_comment_script: Mutation[UpdatePullRequestCommentInput, PullRequestComment] = Mutation(UPDATE_PULL_REQUEST_COMMENT_DEFINITION)
        self.update_pull_request_comment_script.default(update_pull_request_comment_updated_default())
        self.delete_pull_request_comment_script: Mutation[PullRequestCommentIDInput, DeletedPullRequestComment] = Mutation(DELETE_PULL_REQUEST_COMMENT_DEFINITION)
        self.delete_pull_request_comment_script.default(delete_pull_request_comment_deleted_default())
        self.resolve_pull_request_comment_script: Mutation[PullRequestCommentIDInput, PullRequestComment] = Mutation(RESOLVE_PULL_REQUEST_COMMENT_DEFINITION)
        self.resolve_pull_request_comment_script.default(resolve_pull_request_comment_resolved_default())
        self.unresolve_pull_request_comment_script: Mutation[PullRequestCommentIDInput, PullRequestComment] = Mutation(UNRESOLVE_PULL_REQUEST_COMMENT_DEFINITION)
        self.unresolve_pull_request_comment_script.default(unresolve_pull_request_comment_unresolved_default())
        self.create_pull_request_script: Mutation[CreatePullRequestInput, PullRequest] = Mutation(CREATE_PULL_REQUEST_DEFINITION)
        self.create_pull_request_script.default(create_pull_request_created_default())
        self.merge_pull_request_script: Mutation[PullRequestActionInput, PullRequest] = Mutation(MERGE_PULL_REQUEST_DEFINITION)
        self.merge_pull_request_script.default(merge_pull_request_merged_default())
        self.decline_pull_request_script: Mutation[PullRequestActionInput, PullRequest] = Mutation(DECLINE_PULL_REQUEST_DEFINITION)
        self.decline_pull_request_script.default(decline_pull_request_declined_default())
        self.create_repository_script: Mutation[CreateRepositoryInput, Repository] = Mutation(CREATE_REPOSITORY_DEFINITION)
        self.create_repository_script.default(create_repository_created_default())
        self.update_repository_script: Mutation[UpdateRepositoryInput, Repository] = Mutation(UPDATE_REPOSITORY_DEFINITION)
        self.update_repository_script.default(update_repository_updated_default())
        self.delete_repository_script: Mutation[DeleteRepositoryInput, DeletedRepository] = Mutation(DELETE_REPOSITORY_DEFINITION)
        self.delete_repository_script.default(delete_repository_deleted_default())
        self.get_repository_script: Query[GetRepositoryInput, Repository] = Query(GET_REPOSITORY_DEFINITION)
        self.get_repository_script.default(get_repository_found_default())
        self.get_pull_request_script: Query[GetPullRequestInput, PullRequest] = Query(GET_PULL_REQUEST_DEFINITION)
        self.get_pull_request_script.default(get_pull_request_found_default())
        self.update_pull_request_title_script: Mutation[UpdatePullRequestTitleInput, PullRequest] = Mutation(UPDATE_PULL_REQUEST_TITLE_DEFINITION)
        self.update_pull_request_title_script.default(update_pull_request_title_updated_default())
        self.list_repositories_script: Query[ListRepositoriesInput, RepositoryPage] = Query(LIST_REPOSITORIES_DEFINITION)
        self.list_repositories_script.default(list_repositories_default_answer())
        self.list_pull_requests_script: Query[ListPullRequestsInput, PullRequestPage] = Query(LIST_PULL_REQUESTS_DEFINITION)
        self.list_pull_requests_script.default(list_pull_requests_default_answer())
        self._connection = new_connection_with_operations(
            list_branches=self.list_branches_script,
            get_branch=self.get_branch_script,
            create_branch=self.create_branch_script,
            delete_branch=self.delete_branch_script,
            list_pull_request_comments=self.list_pull_request_comments_script,
            get_pull_request_comment=self.get_pull_request_comment_script,
            create_pull_request_comment=self.create_pull_request_comment_script,
            update_pull_request_comment=self.update_pull_request_comment_script,
            delete_pull_request_comment=self.delete_pull_request_comment_script,
            resolve_pull_request_comment=self.resolve_pull_request_comment_script,
            unresolve_pull_request_comment=self.unresolve_pull_request_comment_script,
            create_pull_request=self.create_pull_request_script,
            merge_pull_request=self.merge_pull_request_script,
            decline_pull_request=self.decline_pull_request_script,
            create_repository=self.create_repository_script,
            update_repository=self.update_repository_script,
            delete_repository=self.delete_repository_script,
            get_repository=self.get_repository_script,
            get_pull_request=self.get_pull_request_script,
            update_pull_request_title=self.update_pull_request_title_script,
            list_repositories=self.list_repositories_script,
            list_pull_requests=self.list_pull_requests_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.atlassian_bitbucket.bitbucketmock")

__all__ = [
    "Mock",
    "list_branches_listed",
    "list_branches_not_found",
    "list_branches_provider_rejected",
    "list_branches_invalid_response",
    "list_branches_defect",
    "list_branches_retry",
    "list_branches_listed_default",
    "get_branch_found",
    "get_branch_not_found",
    "get_branch_provider_rejected",
    "get_branch_invalid_response",
    "get_branch_defect",
    "get_branch_retry",
    "get_branch_found_default",
    "create_branch_created",
    "create_branch_not_found",
    "create_branch_provider_rejected",
    "create_branch_invalid_response",
    "create_branch_defect",
    "create_branch_retry",
    "create_branch_created_default",
    "delete_branch_deleted",
    "delete_branch_not_found",
    "delete_branch_provider_rejected",
    "delete_branch_defect",
    "delete_branch_retry",
    "delete_branch_deleted_default",
    "list_pull_request_comments_listed",
    "list_pull_request_comments_not_found",
    "list_pull_request_comments_provider_rejected",
    "list_pull_request_comments_invalid_response",
    "list_pull_request_comments_defect",
    "list_pull_request_comments_retry",
    "list_pull_request_comments_listed_default",
    "get_pull_request_comment_found",
    "get_pull_request_comment_not_found",
    "get_pull_request_comment_provider_rejected",
    "get_pull_request_comment_invalid_response",
    "get_pull_request_comment_defect",
    "get_pull_request_comment_retry",
    "get_pull_request_comment_found_default",
    "create_pull_request_comment_created",
    "create_pull_request_comment_provider_rejected",
    "create_pull_request_comment_defect",
    "create_pull_request_comment_uncertain",
    "create_pull_request_comment_retry",
    "create_pull_request_comment_created_default",
    "update_pull_request_comment_updated",
    "update_pull_request_comment_not_found",
    "update_pull_request_comment_provider_rejected",
    "update_pull_request_comment_invalid_response",
    "update_pull_request_comment_defect",
    "update_pull_request_comment_retry",
    "update_pull_request_comment_updated_default",
    "delete_pull_request_comment_deleted",
    "delete_pull_request_comment_not_found",
    "delete_pull_request_comment_provider_rejected",
    "delete_pull_request_comment_defect",
    "delete_pull_request_comment_retry",
    "delete_pull_request_comment_deleted_default",
    "resolve_pull_request_comment_resolved",
    "resolve_pull_request_comment_not_found",
    "resolve_pull_request_comment_provider_rejected",
    "resolve_pull_request_comment_invalid_response",
    "resolve_pull_request_comment_defect",
    "resolve_pull_request_comment_retry",
    "resolve_pull_request_comment_resolved_default",
    "unresolve_pull_request_comment_unresolved",
    "unresolve_pull_request_comment_not_found",
    "unresolve_pull_request_comment_provider_rejected",
    "unresolve_pull_request_comment_invalid_response",
    "unresolve_pull_request_comment_defect",
    "unresolve_pull_request_comment_retry",
    "unresolve_pull_request_comment_unresolved_default",
    "create_pull_request_created",
    "create_pull_request_provider_rejected",
    "create_pull_request_defect",
    "create_pull_request_uncertain",
    "create_pull_request_retry",
    "create_pull_request_created_default",
    "merge_pull_request_merged",
    "merge_pull_request_not_found",
    "merge_pull_request_provider_rejected",
    "merge_pull_request_invalid_response",
    "merge_pull_request_defect",
    "merge_pull_request_retry",
    "merge_pull_request_merged_default",
    "decline_pull_request_declined",
    "decline_pull_request_not_found",
    "decline_pull_request_provider_rejected",
    "decline_pull_request_invalid_response",
    "decline_pull_request_defect",
    "decline_pull_request_retry",
    "decline_pull_request_declined_default",
    "create_repository_created",
    "create_repository_not_found",
    "create_repository_provider_rejected",
    "create_repository_invalid_response",
    "create_repository_defect",
    "create_repository_retry",
    "create_repository_created_default",
    "update_repository_updated",
    "update_repository_not_found",
    "update_repository_provider_rejected",
    "update_repository_invalid_response",
    "update_repository_defect",
    "update_repository_retry",
    "update_repository_updated_default",
    "delete_repository_deleted",
    "delete_repository_not_found",
    "delete_repository_provider_rejected",
    "delete_repository_invalid_response",
    "delete_repository_defect",
    "delete_repository_retry",
    "delete_repository_deleted_default",
    "get_repository_found",
    "get_repository_not_found",
    "get_repository_provider_rejected",
    "get_repository_invalid_response",
    "get_repository_defect",
    "get_repository_retry",
    "get_repository_found_default",
    "get_pull_request_found",
    "get_pull_request_not_found",
    "get_pull_request_provider_rejected",
    "get_pull_request_invalid_response",
    "get_pull_request_defect",
    "get_pull_request_retry",
    "get_pull_request_found_default",
    "update_pull_request_title_updated",
    "update_pull_request_title_not_found",
    "update_pull_request_title_provider_rejected",
    "update_pull_request_title_invalid_response",
    "update_pull_request_title_defect",
    "update_pull_request_title_retry",
    "update_pull_request_title_updated_default",
    "list_repositories_listed",
    "list_repositories_not_found",
    "list_repositories_provider_rejected",
    "list_repositories_invalid_response",
    "list_repositories_defect",
    "list_repositories_retry",
    "list_repositories_default_answer",
    "list_pull_requests_listed",
    "list_pull_requests_not_found",
    "list_pull_requests_provider_rejected",
    "list_pull_requests_invalid_response",
    "list_pull_requests_defect",
    "list_pull_requests_retry",
    "list_pull_requests_default_answer",
]
