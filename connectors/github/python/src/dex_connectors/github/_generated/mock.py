# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AuthenticatedProfile, CommitPage, CommitSummary, CreateIssueCommentInput, CreateIssueInput, CreatedIssue, CreatedIssueComment, GetAuthenticatedProfileInput, Issue, IssuePage, ListCommitsInput, ListIssuesInput, ListMergedPullRequestsInput, ListPublicRepositoriesInput, ListPullRequestFilesInput, ListReleasesInput, MergedPullRequest, MergedPullRequestPage, PublicRepositories, PullRequestFile, PullRequestFilePage, Release, ReleasePage, ReplaceIssueLabelsInput, ReplacedIssueLabels, Repository, SetIssueStateInput, UpdatedIssueState
from .definitions import CONNECTOR_ID, AUTHORIZATION_REVOKED, CREATED, CREATE_ISSUE_COMMENT_DEFINITION, CREATE_ISSUE_DEFINITION, DEFECT, GET_AUTHENTICATED_PROFILE_DEFINITION, INSUFFICIENT_SCOPE, INVALID_RESPONSE, LISTED, LIST_COMMITS_DEFINITION, LIST_ISSUES_DEFINITION, LIST_MERGED_PULL_REQUESTS_DEFINITION, LIST_PUBLIC_REPOSITORIES_DEFINITION, LIST_PULL_REQUEST_FILES_DEFINITION, LIST_RELEASES_DEFINITION, NOT_FOUND, PROFILE_LOADED, PROVIDER_REJECTED, REPLACED, REPLACE_ISSUE_LABELS_DEFINITION, REPOSITORIES_LOADED, SET_ISSUE_STATE_DEFINITION, UNCERTAIN, UPDATED, VERIFIED_EMAIL_REQUIRED

def get_authenticated_profile_profile_loaded(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(PROFILE_LOADED, value, failure)

setattr(get_authenticated_profile_profile_loaded, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_verified_email_required(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(VERIFIED_EMAIL_REQUIRED, value, failure)

setattr(get_authenticated_profile_verified_email_required, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_insufficient_scope(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(get_authenticated_profile_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_authorization_revoked(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(get_authenticated_profile_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_not_found(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_authenticated_profile_not_found, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_provider_rejected(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_authenticated_profile_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_invalid_response(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_authenticated_profile_invalid_response, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_defect(value: AuthenticatedProfile, failure: Failure | None = None) -> Case[AuthenticatedProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_authenticated_profile_defect, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_retry(failure: Failure, after_seconds: float = 0) -> Case[AuthenticatedProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_authenticated_profile_retry, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_octocat_profile() -> Case[AuthenticatedProfile]:
    return Case.branch_result(PROFILE_LOADED, AuthenticatedProfile(subject='583231', login='octocat', name='The Octocat', verified_email='octocat@example.com', avatar_url='https://avatars.example.com/u/583231', profile_url='https://github.com/octocat', company='@github', blog_url='https://github.blog', location='San Francisco', bio='Mascot', twitter_username='github', public_repos=8, followers=9000, following=9, created_at=datetime.fromisoformat("2011-01-25T18:44:36Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-02-01T10:00:00Z".replace('Z', '+00:00'))))

setattr(get_authenticated_profile_octocat_profile, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_rate_limited() -> Case[AuthenticatedProfile]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "getAuthenticatedProfile", "GitHub rate limit was reached."), 1)

setattr(get_authenticated_profile_rate_limited, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_verified_email_required_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(VERIFIED_EMAIL_REQUIRED, AuthenticatedProfile(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "getAuthenticatedProfile", "A primary verified email was not available."))

setattr(get_authenticated_profile_verified_email_required_failure, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_insufficient_scope_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(INSUFFICIENT_SCOPE, AuthenticatedProfile(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getAuthenticatedProfile", "The OAuth grant does not match the required scopes."))

setattr(get_authenticated_profile_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_authorization_revoked_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(AUTHORIZATION_REVOKED, AuthenticatedProfile(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "getAuthenticatedProfile", "The OAuth grant is invalid or revoked."))

setattr(get_authenticated_profile_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_not_found_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(NOT_FOUND, AuthenticatedProfile(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getAuthenticatedProfile", "The authenticated account was not found."))

setattr(get_authenticated_profile_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_provider_rejected_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(PROVIDER_REJECTED, AuthenticatedProfile(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "getAuthenticatedProfile", "GitHub conclusively rejected the profile query."))

setattr(get_authenticated_profile_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_invalid_response_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(INVALID_RESPONSE, AuthenticatedProfile(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "getAuthenticatedProfile", "GitHub returned an invalid or oversized profile response."))

setattr(get_authenticated_profile_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def get_authenticated_profile_defect_failure() -> Case[AuthenticatedProfile]:
    return Case.branch_result(DEFECT, AuthenticatedProfile(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "getAuthenticatedProfile", "Local input, connection configuration, or connector definition is invalid."))

setattr(get_authenticated_profile_defect_failure, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_repositories_loaded(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(REPOSITORIES_LOADED, value, failure)

setattr(list_public_repositories_repositories_loaded, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_insufficient_scope(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(list_public_repositories_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_authorization_revoked(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_public_repositories_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_not_found(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_public_repositories_not_found, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_provider_rejected(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_public_repositories_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_invalid_response(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_public_repositories_invalid_response, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_defect(value: PublicRepositories, failure: Failure | None = None) -> Case[PublicRepositories]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_public_repositories_defect, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_retry(failure: Failure, after_seconds: float = 0) -> Case[PublicRepositories]:
    return Case.retry(failure, after_seconds)

setattr(list_public_repositories_retry, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_mixed_repositories() -> Case[PublicRepositories]:
    return Case.branch_result(REPOSITORIES_LOADED, PublicRepositories(repositories=(Repository(id=1296269, name='hello-world', full_name='octocat/hello-world', description='My first repository.', profile_url='https://github.com/octocat/hello-world', language='Go', topics=('example', 'dex'), fork=False, archived=False, disabled=False, stargazers_count=80, forks_count=9, open_issues_count=2, pushed_at=datetime.fromisoformat("2026-03-01T12:00:00Z".replace('Z', '+00:00'))), Repository(id=1300192, name='spoon-knife', full_name='octocat/spoon-knife', fork=True, archived=False, disabled=False, stargazers_count=12, forks_count=0, open_issues_count=0, pushed_at=datetime.fromisoformat("2026-02-20T08:30:00Z".replace('Z', '+00:00'))), Repository(id=1400300, name='old-site', full_name='octocat/old-site', fork=False, archived=True, disabled=False, stargazers_count=3, forks_count=1, open_issues_count=0, pushed_at=datetime.fromisoformat("2019-05-04T00:00:00Z".replace('Z', '+00:00'))), Repository(id=1500400, name='suspended', full_name='octocat/suspended', fork=False, archived=False, disabled=True, stargazers_count=0, forks_count=0, open_issues_count=0)), truncated=True))

setattr(list_public_repositories_mixed_repositories, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_no_repositories() -> Case[PublicRepositories]:
    return Case.branch_result(REPOSITORIES_LOADED, PublicRepositories(repositories=(), truncated=False))

setattr(list_public_repositories_no_repositories, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_rate_limited() -> Case[PublicRepositories]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "listPublicRepositories", "GitHub rate limit was reached."), 1)

setattr(list_public_repositories_rate_limited, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_insufficient_scope_failure() -> Case[PublicRepositories]:
    return Case.branch_result(INSUFFICIENT_SCOPE, PublicRepositories(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listPublicRepositories", "The OAuth grant does not match the required scopes."))

setattr(list_public_repositories_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_authorization_revoked_failure() -> Case[PublicRepositories]:
    return Case.branch_result(AUTHORIZATION_REVOKED, PublicRepositories(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listPublicRepositories", "The OAuth grant is invalid or revoked."))

setattr(list_public_repositories_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_not_found_failure() -> Case[PublicRepositories]:
    return Case.branch_result(NOT_FOUND, PublicRepositories(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listPublicRepositories", "The requested GitHub account was not found."))

setattr(list_public_repositories_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_provider_rejected_failure() -> Case[PublicRepositories]:
    return Case.branch_result(PROVIDER_REJECTED, PublicRepositories(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listPublicRepositories", "GitHub conclusively rejected the repository query."))

setattr(list_public_repositories_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_invalid_response_failure() -> Case[PublicRepositories]:
    return Case.branch_result(INVALID_RESPONSE, PublicRepositories(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "listPublicRepositories", "GitHub returned an invalid or oversized repository response."))

setattr(list_public_repositories_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def list_public_repositories_defect_failure() -> Case[PublicRepositories]:
    return Case.branch_result(DEFECT, PublicRepositories(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "listPublicRepositories", "Local input, connection configuration, or connector definition is invalid."))

setattr(list_public_repositories_defect_failure, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_listed(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_merged_pull_requests_listed, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_insufficient_scope(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(list_merged_pull_requests_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_authorization_revoked(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_merged_pull_requests_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_not_found(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_merged_pull_requests_not_found, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_provider_rejected(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_merged_pull_requests_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_invalid_response(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_merged_pull_requests_invalid_response, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_defect(value: MergedPullRequestPage, failure: Failure | None = None) -> Case[MergedPullRequestPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_merged_pull_requests_defect, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_retry(failure: Failure, after_seconds: float = 0) -> Case[MergedPullRequestPage]:
    return Case.retry(failure, after_seconds)

setattr(list_merged_pull_requests_retry, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_three_unordered_pages() -> Case[MergedPullRequestPage]:
    return Case.paged(LISTED, (MergedPullRequestPage(pull_requests=(MergedPullRequest(number=42, title='Add release notes', body_truncated=False, url='https://github.com/octocat/hello-world/pull/42', author_login='octocat', merged_at=datetime.fromisoformat("2026-03-03T10:00:00Z".replace('Z', '+00:00')), labels=('docs',)), MergedPullRequest(number=40, title='Fix flaky test', body='The retry waited too long.', body_truncated=False, author_login='hubot', merged_at=datetime.fromisoformat("2026-03-01T00:00:00Z".replace('Z', '+00:00')))), total_count=5, incomplete_results=False, next_page=2), MergedPullRequestPage(pull_requests=(MergedPullRequest(number=40, title='Fix flaky test', body='The retry waited too long.', body_truncated=False, author_login='hubot', merged_at=datetime.fromisoformat("2026-03-01T00:00:00Z".replace('Z', '+00:00'))), MergedPullRequest(number=45, title='Bump dependencies', body_truncated=False, author_login='dependabot', merged_at=datetime.fromisoformat("2026-03-07T23:59:59Z".replace('Z', '+00:00')), labels=('dependencies',))), total_count=5, incomplete_results=False, next_page=3), MergedPullRequestPage(pull_requests=(MergedPullRequest(number=38, title='Rewrite the README', body='A long body', body_truncated=True, author_login='octocat', merged_at=datetime.fromisoformat("2026-03-05T16:20:00Z".replace('Z', '+00:00'))),), total_count=5, incomplete_results=False, next_page=0)))

setattr(list_merged_pull_requests_three_unordered_pages, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_no_merges() -> Case[MergedPullRequestPage]:
    return Case.branch_result(LISTED, MergedPullRequestPage(pull_requests=(), total_count=0, incomplete_results=False, next_page=0))

setattr(list_merged_pull_requests_no_merges, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_incomplete_search() -> Case[MergedPullRequestPage]:
    return Case.branch_result(LISTED, MergedPullRequestPage(pull_requests=(MergedPullRequest(number=42, title='Add release notes', body_truncated=False, merged_at=datetime.fromisoformat("2026-03-03T10:00:00Z".replace('Z', '+00:00'))),), total_count=7, incomplete_results=True, next_page=0))

setattr(list_merged_pull_requests_incomplete_search, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_rate_limited() -> Case[MergedPullRequestPage]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "listMergedPullRequests", "GitHub search rate limit was reached."), 30)

setattr(list_merged_pull_requests_rate_limited, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_insufficient_scope_failure() -> Case[MergedPullRequestPage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, MergedPullRequestPage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listMergedPullRequests", "The OAuth grant does not match the required scopes."))

setattr(list_merged_pull_requests_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_authorization_revoked_failure() -> Case[MergedPullRequestPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, MergedPullRequestPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listMergedPullRequests", "The OAuth grant is invalid or revoked."))

setattr(list_merged_pull_requests_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_not_found_failure() -> Case[MergedPullRequestPage]:
    return Case.branch_result(NOT_FOUND, MergedPullRequestPage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listMergedPullRequests", "The requested GitHub resource was not found."))

setattr(list_merged_pull_requests_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_provider_rejected_failure() -> Case[MergedPullRequestPage]:
    return Case.branch_result(PROVIDER_REJECTED, MergedPullRequestPage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listMergedPullRequests", "GitHub conclusively rejected the search, including a repository it cannot search."))

setattr(list_merged_pull_requests_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_invalid_response_failure() -> Case[MergedPullRequestPage]:
    return Case.branch_result(INVALID_RESPONSE, MergedPullRequestPage(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "listMergedPullRequests", "GitHub returned an invalid or oversized search response."))

setattr(list_merged_pull_requests_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def list_merged_pull_requests_defect_failure() -> Case[MergedPullRequestPage]:
    return Case.branch_result(DEFECT, MergedPullRequestPage(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "listMergedPullRequests", "Local input, connection configuration, or connector definition is invalid."))

setattr(list_merged_pull_requests_defect_failure, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_listed(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_pull_request_files_listed, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_insufficient_scope(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(list_pull_request_files_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_authorization_revoked(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_pull_request_files_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_not_found(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_pull_request_files_not_found, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_provider_rejected(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_pull_request_files_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_invalid_response(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_pull_request_files_invalid_response, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_defect(value: PullRequestFilePage, failure: Failure | None = None) -> Case[PullRequestFilePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_pull_request_files_defect, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_retry(failure: Failure, after_seconds: float = 0) -> Case[PullRequestFilePage]:
    return Case.retry(failure, after_seconds)

setattr(list_pull_request_files_retry, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_three_pages_of_changes() -> Case[PullRequestFilePage]:
    return Case.paged(LISTED, (PullRequestFilePage(files=(PullRequestFile(filename='README.md', status='modified', additions=3, deletions=1, changes=4, patch='@@ -1 +1,3 @@', patch_truncated=False), PullRequestFile(filename='docs/guide.md', previous_filename='docs/old-guide.md', status='renamed', additions=0, deletions=0, changes=0, patch_truncated=False)), next_page=2), PullRequestFilePage(files=(PullRequestFile(filename='logo.png', status='added', additions=0, deletions=0, changes=0, patch_truncated=False), PullRequestFile(filename='main.go', status='modified', additions=400, deletions=120, changes=520, patch='@@ -1,120 +1,400 @@', patch_truncated=True)), next_page=3), PullRequestFilePage(files=(PullRequestFile(filename='legacy.go', status='removed', additions=0, deletions=80, changes=80, patch_truncated=False),), next_page=0)))

setattr(list_pull_request_files_three_pages_of_changes, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_rate_limited() -> Case[PullRequestFilePage]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "listPullRequestFiles", "GitHub rate limit was reached."), 1)

setattr(list_pull_request_files_rate_limited, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_insufficient_scope_failure() -> Case[PullRequestFilePage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, PullRequestFilePage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listPullRequestFiles", "The OAuth grant does not match the required scopes."))

setattr(list_pull_request_files_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_authorization_revoked_failure() -> Case[PullRequestFilePage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, PullRequestFilePage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listPullRequestFiles", "The OAuth grant is invalid or revoked."))

setattr(list_pull_request_files_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_not_found_failure() -> Case[PullRequestFilePage]:
    return Case.branch_result(NOT_FOUND, PullRequestFilePage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listPullRequestFiles", "The repository or pull request was not found."))

setattr(list_pull_request_files_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_provider_rejected_failure() -> Case[PullRequestFilePage]:
    return Case.branch_result(PROVIDER_REJECTED, PullRequestFilePage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listPullRequestFiles", "GitHub conclusively rejected the changed-file query."))

setattr(list_pull_request_files_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_invalid_response_failure() -> Case[PullRequestFilePage]:
    return Case.branch_result(INVALID_RESPONSE, PullRequestFilePage(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "listPullRequestFiles", "GitHub returned an invalid or oversized changed-file response."))

setattr(list_pull_request_files_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def list_pull_request_files_defect_failure() -> Case[PullRequestFilePage]:
    return Case.branch_result(DEFECT, PullRequestFilePage(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "listPullRequestFiles", "Local input, connection configuration, or connector definition is invalid."))

setattr(list_pull_request_files_defect_failure, '__module__', "dex_connectors.github.githubmock")

def list_releases_listed(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_releases_listed, '__module__', "dex_connectors.github.githubmock")

def list_releases_insufficient_scope(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(list_releases_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def list_releases_authorization_revoked(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_releases_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def list_releases_not_found(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_releases_not_found, '__module__', "dex_connectors.github.githubmock")

def list_releases_provider_rejected(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_releases_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def list_releases_invalid_response(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_releases_invalid_response, '__module__', "dex_connectors.github.githubmock")

def list_releases_defect(value: ReleasePage, failure: Failure | None = None) -> Case[ReleasePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_releases_defect, '__module__', "dex_connectors.github.githubmock")

def list_releases_retry(failure: Failure, after_seconds: float = 0) -> Case[ReleasePage]:
    return Case.retry(failure, after_seconds)

setattr(list_releases_retry, '__module__', "dex_connectors.github.githubmock")

def list_releases_three_unordered_pages() -> Case[ReleasePage]:
    return Case.paged(LISTED, (ReleasePage(releases=(Release(id=300, tag_name='v1.3.0', name='v1.3.0', url='https://github.com/octocat/hello-world/releases/tag/v1.3.0', body='Faster startup.', body_truncated=False, is_draft=False, is_prerelease=False, created_at=datetime.fromisoformat("2026-03-05T09:00:00Z".replace('Z', '+00:00')), published_at=datetime.fromisoformat("2026-03-05T09:30:00Z".replace('Z', '+00:00'))), Release(id=310, tag_name='v1.4.0-rc.1', body_truncated=False, is_draft=False, is_prerelease=True, created_at=datetime.fromisoformat("2026-03-06T09:00:00Z".replace('Z', '+00:00')), published_at=datetime.fromisoformat("2026-03-06T09:05:00Z".replace('Z', '+00:00')))), next_page=2), ReleasePage(releases=(Release(id=310, tag_name='v1.4.0-rc.1', body_truncated=False, is_draft=False, is_prerelease=True, created_at=datetime.fromisoformat("2026-03-06T09:00:00Z".replace('Z', '+00:00')), published_at=datetime.fromisoformat("2026-03-06T09:05:00Z".replace('Z', '+00:00'))), Release(id=320, tag_name='v1.4.0', body_truncated=False, is_draft=True, is_prerelease=False, created_at=datetime.fromisoformat("2026-03-07T09:00:00Z".replace('Z', '+00:00')))), next_page=3), ReleasePage(releases=(Release(id=200, tag_name='v1.2.0', name='v1.2.0', body='A long list of changes', body_truncated=True, is_draft=False, is_prerelease=False, created_at=datetime.fromisoformat("2025-11-01T09:00:00Z".replace('Z', '+00:00')), published_at=datetime.fromisoformat("2025-11-02T09:00:00Z".replace('Z', '+00:00'))), Release(id=290, tag_name='v1.2.9', body_truncated=False, is_draft=False, is_prerelease=False, created_at=datetime.fromisoformat("2026-03-01T00:00:00Z".replace('Z', '+00:00')), published_at=datetime.fromisoformat("2026-03-01T00:00:00Z".replace('Z', '+00:00')))), next_page=0)))

setattr(list_releases_three_unordered_pages, '__module__', "dex_connectors.github.githubmock")

def list_releases_no_releases() -> Case[ReleasePage]:
    return Case.branch_result(LISTED, ReleasePage(releases=(), next_page=0))

setattr(list_releases_no_releases, '__module__', "dex_connectors.github.githubmock")

def list_releases_rate_limited() -> Case[ReleasePage]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "listReleases", "GitHub rate limit was reached."), 1)

setattr(list_releases_rate_limited, '__module__', "dex_connectors.github.githubmock")

def list_releases_insufficient_scope_failure() -> Case[ReleasePage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, ReleasePage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listReleases", "The OAuth grant does not match the required scopes."))

setattr(list_releases_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def list_releases_authorization_revoked_failure() -> Case[ReleasePage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, ReleasePage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listReleases", "The OAuth grant is invalid or revoked."))

setattr(list_releases_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def list_releases_not_found_failure() -> Case[ReleasePage]:
    return Case.branch_result(NOT_FOUND, ReleasePage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listReleases", "The repository was not found or is inaccessible."))

setattr(list_releases_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def list_releases_provider_rejected_failure() -> Case[ReleasePage]:
    return Case.branch_result(PROVIDER_REJECTED, ReleasePage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listReleases", "GitHub conclusively rejected the releases query."))

setattr(list_releases_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def list_releases_invalid_response_failure() -> Case[ReleasePage]:
    return Case.branch_result(INVALID_RESPONSE, ReleasePage(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "listReleases", "GitHub returned an invalid or oversized releases response."))

setattr(list_releases_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def list_releases_defect_failure() -> Case[ReleasePage]:
    return Case.branch_result(DEFECT, ReleasePage(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "listReleases", "Local input, connection configuration, or connector definition is invalid."))

setattr(list_releases_defect_failure, '__module__', "dex_connectors.github.githubmock")

def list_commits_listed(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_commits_listed, '__module__', "dex_connectors.github.githubmock")

def list_commits_insufficient_scope(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(list_commits_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def list_commits_authorization_revoked(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_commits_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def list_commits_not_found(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_commits_not_found, '__module__', "dex_connectors.github.githubmock")

def list_commits_provider_rejected(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_commits_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def list_commits_invalid_response(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_commits_invalid_response, '__module__', "dex_connectors.github.githubmock")

def list_commits_defect(value: CommitPage, failure: Failure | None = None) -> Case[CommitPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_commits_defect, '__module__', "dex_connectors.github.githubmock")

def list_commits_retry(failure: Failure, after_seconds: float = 0) -> Case[CommitPage]:
    return Case.retry(failure, after_seconds)

setattr(list_commits_retry, '__module__', "dex_connectors.github.githubmock")

def list_commits_three_pages_newest_first() -> Case[CommitPage]:
    return Case.paged(LISTED, (CommitPage(commits=(CommitSummary(sha='6dcb09b5b57875f334f61aebed695e2e4193db5e', message='Add release notes', message_truncated=False, author_login='octocat', author_name='The Octocat', authored_at=datetime.fromisoformat("2026-03-06T10:00:00Z".replace('Z', '+00:00')), committed_at=datetime.fromisoformat("2026-03-06T10:01:00Z".replace('Z', '+00:00')), url='https://github.com/octocat/hello-world/commit/6dcb09b5b57875f334f61aebed695e2e4193db5e'), CommitSummary(sha='7638417db6d59f3c431d3e1f261cc637155684cd', message='Fix flaky test', message_truncated=False, author_login='hubot', author_name='Hubot', authored_at=datetime.fromisoformat("2026-03-05T08:00:00Z".replace('Z', '+00:00')), committed_at=datetime.fromisoformat("2026-03-05T08:00:00Z".replace('Z', '+00:00')))), next_page=2), CommitPage(commits=(CommitSummary(sha='7638417db6d59f3c431d3e1f261cc637155684cd', message='Fix flaky test', message_truncated=False, author_login='hubot', author_name='Hubot', authored_at=datetime.fromisoformat("2026-03-05T08:00:00Z".replace('Z', '+00:00')), committed_at=datetime.fromisoformat("2026-03-05T08:00:00Z".replace('Z', '+00:00'))), CommitSummary(sha='3a0f86fb8db8eea7ccbb9a95f325ddbedfb25e15', message='A very long commit message', message_truncated=True, author_name='Build Bot', authored_at=datetime.fromisoformat("2026-03-04T23:59:59Z".replace('Z', '+00:00')), committed_at=datetime.fromisoformat("2026-03-04T23:59:59Z".replace('Z', '+00:00')))), next_page=3), CommitPage(commits=(CommitSummary(sha='762941318ee16e59dabbacb1b4049eec22f0d303', message='Initial commit', message_truncated=False, author_login='octocat', author_name='The Octocat', authored_at=datetime.fromisoformat("2026-03-01T00:00:00Z".replace('Z', '+00:00')), committed_at=datetime.fromisoformat("2026-03-01T00:00:00Z".replace('Z', '+00:00'))),), next_page=0)))

setattr(list_commits_three_pages_newest_first, '__module__', "dex_connectors.github.githubmock")

def list_commits_empty_repository() -> Case[CommitPage]:
    return Case.branch_result(LISTED, CommitPage(commits=(), next_page=0))

setattr(list_commits_empty_repository, '__module__', "dex_connectors.github.githubmock")

def list_commits_rate_limited() -> Case[CommitPage]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "listCommits", "GitHub rate limit was reached."), 1)

setattr(list_commits_rate_limited, '__module__', "dex_connectors.github.githubmock")

def list_commits_insufficient_scope_failure() -> Case[CommitPage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, CommitPage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listCommits", "The OAuth grant does not match the required scopes."))

setattr(list_commits_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def list_commits_authorization_revoked_failure() -> Case[CommitPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, CommitPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listCommits", "The OAuth grant is invalid or revoked."))

setattr(list_commits_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def list_commits_not_found_failure() -> Case[CommitPage]:
    return Case.branch_result(NOT_FOUND, CommitPage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listCommits", "The repository or starting ref was not found."))

setattr(list_commits_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def list_commits_provider_rejected_failure() -> Case[CommitPage]:
    return Case.branch_result(PROVIDER_REJECTED, CommitPage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listCommits", "GitHub conclusively rejected the commit query."))

setattr(list_commits_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def list_commits_invalid_response_failure() -> Case[CommitPage]:
    return Case.branch_result(INVALID_RESPONSE, CommitPage(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "listCommits", "GitHub returned an invalid or oversized commit response."))

setattr(list_commits_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def list_commits_defect_failure() -> Case[CommitPage]:
    return Case.branch_result(DEFECT, CommitPage(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "listCommits", "Local input, connection configuration, or connector definition is invalid."))

setattr(list_commits_defect_failure, '__module__', "dex_connectors.github.githubmock")

def list_issues_listed(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_issues_listed, '__module__', "dex_connectors.github.githubmock")

def list_issues_insufficient_scope(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(list_issues_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def list_issues_authorization_revoked(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_issues_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def list_issues_not_found(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_issues_not_found, '__module__', "dex_connectors.github.githubmock")

def list_issues_provider_rejected(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_issues_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def list_issues_invalid_response(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_issues_invalid_response, '__module__', "dex_connectors.github.githubmock")

def list_issues_defect(value: IssuePage, failure: Failure | None = None) -> Case[IssuePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_issues_defect, '__module__', "dex_connectors.github.githubmock")

def list_issues_retry(failure: Failure, after_seconds: float = 0) -> Case[IssuePage]:
    return Case.retry(failure, after_seconds)

setattr(list_issues_retry, '__module__', "dex_connectors.github.githubmock")

def list_issues_three_pages_newest_first() -> Case[IssuePage]:
    return Case.paged(LISTED, (IssuePage(issues=(Issue(number=12, node_id='I_kwDOAbCdEs4AAAAM', title='Crash when saving an empty draft', body='Steps to reproduce: open a new draft and save it.', body_truncated=False, state='open', url='https://github.com/octocat/hello-world/issues/12', author_login='octocat', labels=('bug', 'needs-triage'), assignees=('hubot',), comments=2, created_at=datetime.fromisoformat("2026-03-06T10:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-03-06T11:30:00Z".replace('Z', '+00:00'))), Issue(number=11, node_id='I_kwDOAbCdEs4AAAAL', title='Document the export format', body_truncated=False, state='open', url='https://github.com/octocat/hello-world/issues/11', author_login='hubot', labels=('docs',), comments=0, created_at=datetime.fromisoformat("2026-03-05T09:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-03-05T09:00:00Z".replace('Z', '+00:00')))), next_page=2), IssuePage(issues=(Issue(number=11, node_id='I_kwDOAbCdEs4AAAAL', title='Document the export format', body_truncated=False, state='open', url='https://github.com/octocat/hello-world/issues/11', author_login='hubot', labels=('docs',), comments=0, created_at=datetime.fromisoformat("2026-03-05T09:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-03-05T09:00:00Z".replace('Z', '+00:00'))), Issue(number=9, node_id='I_kwDOAbCdEs4AAAAJ', title='Slow startup on large projects', body='A long profile of the startup path', body_truncated=True, state='closed', state_reason='completed', url='https://github.com/octocat/hello-world/issues/9', author_login='octocat', labels=('bug', 'performance'), comments=7, created_at=datetime.fromisoformat("2026-03-01T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-03-04T16:00:00Z".replace('Z', '+00:00')), closed_at=datetime.fromisoformat("2026-03-04T16:00:00Z".replace('Z', '+00:00')))), next_page=3), IssuePage(issues=(Issue(number=3, node_id='I_kwDOAbCdEs4AAAAD', title='Add a dark theme', body_truncated=False, state='closed', state_reason='not_planned', url='https://github.com/octocat/hello-world/issues/3', author_login='octocat', comments=1, created_at=datetime.fromisoformat("2026-02-10T12:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-02-12T12:00:00Z".replace('Z', '+00:00')), closed_at=datetime.fromisoformat("2026-02-12T12:00:00Z".replace('Z', '+00:00'))),), next_page=0)))

setattr(list_issues_three_pages_newest_first, '__module__', "dex_connectors.github.githubmock")

def list_issues_no_issues() -> Case[IssuePage]:
    return Case.branch_result(LISTED, IssuePage(issues=(), next_page=0))

setattr(list_issues_no_issues, '__module__', "dex_connectors.github.githubmock")

def list_issues_rate_limited() -> Case[IssuePage]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "listIssues", "GitHub rate limit was reached."), 1)

setattr(list_issues_rate_limited, '__module__', "dex_connectors.github.githubmock")

def list_issues_insufficient_scope_failure() -> Case[IssuePage]:
    return Case.branch_result(INSUFFICIENT_SCOPE, IssuePage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listIssues", "The OAuth grant does not match the scopes of the connection's authorization method."))

setattr(list_issues_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def list_issues_authorization_revoked_failure() -> Case[IssuePage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, IssuePage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listIssues", "The OAuth grant is invalid or revoked."))

setattr(list_issues_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def list_issues_not_found_failure() -> Case[IssuePage]:
    return Case.branch_result(NOT_FOUND, IssuePage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listIssues", "The repository was not found or the connection cannot read it."))

setattr(list_issues_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def list_issues_provider_rejected_failure() -> Case[IssuePage]:
    return Case.branch_result(PROVIDER_REJECTED, IssuePage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listIssues", "GitHub conclusively rejected the issue query."))

setattr(list_issues_provider_rejected_failure, '__module__', "dex_connectors.github.githubmock")

def list_issues_invalid_response_failure() -> Case[IssuePage]:
    return Case.branch_result(INVALID_RESPONSE, IssuePage(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "listIssues", "GitHub returned an invalid or oversized issue response."))

setattr(list_issues_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def list_issues_defect_failure() -> Case[IssuePage]:
    return Case.branch_result(DEFECT, IssuePage(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "listIssues", "Local input, connection configuration, or connector definition is invalid."))

setattr(list_issues_defect_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_created(value: CreatedIssue, failure: Failure | None = None) -> Case[CreatedIssue]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_issue_created, '__module__', "dex_connectors.github.githubmock")

def create_issue_insufficient_scope(value: CreatedIssue, failure: Failure | None = None) -> Case[CreatedIssue]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(create_issue_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def create_issue_authorization_revoked(value: CreatedIssue, failure: Failure | None = None) -> Case[CreatedIssue]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(create_issue_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def create_issue_not_found(value: CreatedIssue, failure: Failure | None = None) -> Case[CreatedIssue]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_issue_not_found, '__module__', "dex_connectors.github.githubmock")

def create_issue_provider_rejected(value: CreatedIssue, failure: Failure | None = None) -> Case[CreatedIssue]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_issue_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def create_issue_uncertain(value: CreatedIssue, failure: Failure) -> Case[CreatedIssue]:
    return Case.uncertain(value, failure)

setattr(create_issue_uncertain, '__module__', "dex_connectors.github.githubmock")

def create_issue_defect(value: CreatedIssue, failure: Failure | None = None) -> Case[CreatedIssue]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_issue_defect, '__module__', "dex_connectors.github.githubmock")

def create_issue_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedIssue]:
    return Case.retry(failure, after_seconds)

setattr(create_issue_retry, '__module__', "dex_connectors.github.githubmock")

def create_issue_bug_report_created() -> Case[CreatedIssue]:
    return Case.branch_result(CREATED, CreatedIssue(owner='octocat', repository='hello-world', title='Crash when saving an empty draft', number=42, id=2876543210, node_id='I_kwDOAbCdEs6rdmCq', url='https://github.com/octocat/hello-world/issues/42', state='open', created_at=datetime.fromisoformat("2026-03-07T10:15:00Z".replace('Z', '+00:00')), labels=('bug',), assignees=('octocat',)))

setattr(create_issue_bug_report_created, '__module__', "dex_connectors.github.githubmock")

def create_issue_rate_limited() -> Case[CreatedIssue]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "createIssue", "GitHub rate limit was reached."), 1)

setattr(create_issue_rate_limited, '__module__', "dex_connectors.github.githubmock")

def create_issue_insufficient_scope_failure() -> Case[CreatedIssue]:
    return Case.branch_result(INSUFFICIENT_SCOPE, CreatedIssue(owner='octocat', repository='hello-world', title='Crash when saving an empty draft'), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "createIssue", "The connection does not use the github-oauth-repository method."))

setattr(create_issue_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_authorization_revoked_failure() -> Case[CreatedIssue]:
    return Case.branch_result(AUTHORIZATION_REVOKED, CreatedIssue(owner='octocat', repository='hello-world', title='Crash when saving an empty draft'), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "createIssue", "The OAuth grant is invalid or revoked."))

setattr(create_issue_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_not_found_failure() -> Case[CreatedIssue]:
    return Case.branch_result(NOT_FOUND, CreatedIssue(owner='octocat', repository='missing-repository', title='Crash when saving an empty draft'), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "createIssue", "The repository was not found or the connection cannot reach it."))

setattr(create_issue_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_issues_disabled_rejection() -> Case[CreatedIssue]:
    return Case.branch_result(PROVIDER_REJECTED, CreatedIssue(owner='octocat', repository='hello-world', title='Crash when saving an empty draft'), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "createIssue", "GitHub rejected the issue with HTTP 410."))

setattr(create_issue_issues_disabled_rejection, '__module__', "dex_connectors.github.githubmock")

def create_issue_create_outcome_unknown() -> Case[CreatedIssue]:
    return Case.uncertain(CreatedIssue(owner='octocat', repository='hello-world', title='Crash when saving an empty draft'), Failure(FailureKind.AVAILABILITY, CONNECTOR_ID, "createIssue", "GitHub issue creation outcome is unknown."))

setattr(create_issue_create_outcome_unknown, '__module__', "dex_connectors.github.githubmock")

def create_issue_defect_failure() -> Case[CreatedIssue]:
    return Case.branch_result(DEFECT, CreatedIssue(owner='octocat', repository='hello-world'), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "createIssue", "GitHub issue title is required."))

setattr(create_issue_defect_failure, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_updated(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_issue_state_updated, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_insufficient_scope(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(set_issue_state_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_authorization_revoked(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(set_issue_state_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_not_found(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(set_issue_state_not_found, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_provider_rejected(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_issue_state_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_invalid_response(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_issue_state_invalid_response, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_defect(value: UpdatedIssueState, failure: Failure | None = None) -> Case[UpdatedIssueState]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_issue_state_defect, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedIssueState]:
    return Case.retry(failure, after_seconds)

setattr(set_issue_state_retry, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_closed_completed() -> Case[UpdatedIssueState]:
    return Case.branch_result(UPDATED, UpdatedIssueState(number=42, url='https://github.com/octocat/hello-world/issues/42', state='closed', state_reason='completed', updated_at=datetime.fromisoformat("2026-03-08T09:30:00Z".replace('Z', '+00:00'))))

setattr(set_issue_state_closed_completed, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_reopened() -> Case[UpdatedIssueState]:
    return Case.branch_result(UPDATED, UpdatedIssueState(number=42, url='https://github.com/octocat/hello-world/issues/42', state='open', state_reason='reopened', updated_at=datetime.fromisoformat("2026-03-09T14:00:00Z".replace('Z', '+00:00'))))

setattr(set_issue_state_reopened, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_rate_limited() -> Case[UpdatedIssueState]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "setIssueState", "GitHub rate limit was reached."), 1)

setattr(set_issue_state_rate_limited, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_insufficient_scope_failure() -> Case[UpdatedIssueState]:
    return Case.branch_result(INSUFFICIENT_SCOPE, UpdatedIssueState(number=42), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "setIssueState", "The connection does not use the github-oauth-repository method."))

setattr(set_issue_state_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_authorization_revoked_failure() -> Case[UpdatedIssueState]:
    return Case.branch_result(AUTHORIZATION_REVOKED, UpdatedIssueState(number=42), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "setIssueState", "The OAuth grant is invalid or revoked."))

setattr(set_issue_state_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_not_found_failure() -> Case[UpdatedIssueState]:
    return Case.branch_result(NOT_FOUND, UpdatedIssueState(number=4242), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "setIssueState", "The repository or issue was not found or the connection cannot reach it."))

setattr(set_issue_state_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_issue_deleted_rejection() -> Case[UpdatedIssueState]:
    return Case.branch_result(PROVIDER_REJECTED, UpdatedIssueState(number=42), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "setIssueState", "GitHub rejected the issue state update with HTTP 410."))

setattr(set_issue_state_issue_deleted_rejection, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_invalid_response_failure() -> Case[UpdatedIssueState]:
    return Case.branch_result(INVALID_RESPONSE, UpdatedIssueState(number=42), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "setIssueState", "GitHub returned an invalid issue."))

setattr(set_issue_state_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def set_issue_state_defect_failure() -> Case[UpdatedIssueState]:
    return Case.branch_result(DEFECT, UpdatedIssueState(number=42), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "setIssueState", "GitHub issue state reason reopened requires state open."))

setattr(set_issue_state_defect_failure, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_replaced(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(REPLACED, value, failure)

setattr(replace_issue_labels_replaced, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_insufficient_scope(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(replace_issue_labels_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_authorization_revoked(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(replace_issue_labels_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_not_found(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(replace_issue_labels_not_found, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_provider_rejected(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(replace_issue_labels_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_invalid_response(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(replace_issue_labels_invalid_response, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_defect(value: ReplacedIssueLabels, failure: Failure | None = None) -> Case[ReplacedIssueLabels]:
    return Case.branch_result(DEFECT, value, failure)

setattr(replace_issue_labels_defect, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[ReplacedIssueLabels]:
    return Case.retry(failure, after_seconds)

setattr(replace_issue_labels_retry, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_triaged_labels() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(REPLACED, ReplacedIssueLabels(number=42, labels=('bug', 'triaged'), url='https://github.com/octocat/hello-world/issues/42'))

setattr(replace_issue_labels_triaged_labels, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_labels_cleared() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(REPLACED, ReplacedIssueLabels(number=42, labels=(), url='https://github.com/octocat/hello-world/issues/42'))

setattr(replace_issue_labels_labels_cleared, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_rate_limited() -> Case[ReplacedIssueLabels]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "replaceIssueLabels", "GitHub rate limit was reached."), 1)

setattr(replace_issue_labels_rate_limited, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_insufficient_scope_failure() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(INSUFFICIENT_SCOPE, ReplacedIssueLabels(number=42), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "replaceIssueLabels", "The connection does not use the github-oauth-repository method."))

setattr(replace_issue_labels_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_authorization_revoked_failure() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(AUTHORIZATION_REVOKED, ReplacedIssueLabels(number=42), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "replaceIssueLabels", "The OAuth grant is invalid or revoked."))

setattr(replace_issue_labels_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_not_found_failure() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(NOT_FOUND, ReplacedIssueLabels(number=4242), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "replaceIssueLabels", "The repository or issue was not found or the connection cannot reach it."))

setattr(replace_issue_labels_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_invalid_label_rejection() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(PROVIDER_REJECTED, ReplacedIssueLabels(number=42), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "replaceIssueLabels", "GitHub rejected the issue labels with HTTP 422."))

setattr(replace_issue_labels_invalid_label_rejection, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_invalid_response_failure() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(INVALID_RESPONSE, ReplacedIssueLabels(number=42), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "replaceIssueLabels", "GitHub returned an invalid label list."))

setattr(replace_issue_labels_invalid_response_failure, '__module__', "dex_connectors.github.githubmock")

def replace_issue_labels_defect_failure() -> Case[ReplacedIssueLabels]:
    return Case.branch_result(DEFECT, ReplacedIssueLabels(number=42), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "replaceIssueLabels", "GitHub issue labels must be one line of 1 through 50 characters."))

setattr(replace_issue_labels_defect_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_created(value: CreatedIssueComment, failure: Failure | None = None) -> Case[CreatedIssueComment]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_issue_comment_created, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_insufficient_scope(value: CreatedIssueComment, failure: Failure | None = None) -> Case[CreatedIssueComment]:
    return Case.branch_result(INSUFFICIENT_SCOPE, value, failure)

setattr(create_issue_comment_insufficient_scope, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_authorization_revoked(value: CreatedIssueComment, failure: Failure | None = None) -> Case[CreatedIssueComment]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(create_issue_comment_authorization_revoked, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_not_found(value: CreatedIssueComment, failure: Failure | None = None) -> Case[CreatedIssueComment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_issue_comment_not_found, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_provider_rejected(value: CreatedIssueComment, failure: Failure | None = None) -> Case[CreatedIssueComment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_issue_comment_provider_rejected, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_uncertain(value: CreatedIssueComment, failure: Failure) -> Case[CreatedIssueComment]:
    return Case.uncertain(value, failure)

setattr(create_issue_comment_uncertain, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_defect(value: CreatedIssueComment, failure: Failure | None = None) -> Case[CreatedIssueComment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_issue_comment_defect, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedIssueComment]:
    return Case.retry(failure, after_seconds)

setattr(create_issue_comment_retry, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_triage_note_created() -> Case[CreatedIssueComment]:
    return Case.branch_result(CREATED, CreatedIssueComment(issue_number=42, comment_id=1987654321, url='https://github.com/octocat/hello-world/issues/42#issuecomment-1987654321', created_at=datetime.fromisoformat("2026-03-07T10:20:00Z".replace('Z', '+00:00'))))

setattr(create_issue_comment_triage_note_created, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_rate_limited() -> Case[CreatedIssueComment]:
    return Case.retry(Failure(FailureKind.RATE_LIMIT, CONNECTOR_ID, "createIssueComment", "GitHub rate limit was reached."), 1)

setattr(create_issue_comment_rate_limited, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_insufficient_scope_failure() -> Case[CreatedIssueComment]:
    return Case.branch_result(INSUFFICIENT_SCOPE, CreatedIssueComment(issue_number=42), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "createIssueComment", "The connection does not use the github-oauth-repository method."))

setattr(create_issue_comment_insufficient_scope_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_authorization_revoked_failure() -> Case[CreatedIssueComment]:
    return Case.branch_result(AUTHORIZATION_REVOKED, CreatedIssueComment(issue_number=42), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "createIssueComment", "The OAuth grant is invalid or revoked."))

setattr(create_issue_comment_authorization_revoked_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_not_found_failure() -> Case[CreatedIssueComment]:
    return Case.branch_result(NOT_FOUND, CreatedIssueComment(issue_number=4242), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "createIssueComment", "The repository or issue was not found or the connection cannot reach it."))

setattr(create_issue_comment_not_found_failure, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_issue_deleted_rejection() -> Case[CreatedIssueComment]:
    return Case.branch_result(PROVIDER_REJECTED, CreatedIssueComment(issue_number=42), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "createIssueComment", "GitHub rejected the comment with HTTP 410."))

setattr(create_issue_comment_issue_deleted_rejection, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_comment_outcome_unknown() -> Case[CreatedIssueComment]:
    return Case.uncertain(CreatedIssueComment(issue_number=42), Failure(FailureKind.AVAILABILITY, CONNECTOR_ID, "createIssueComment", "GitHub comment creation outcome is unknown."))

setattr(create_issue_comment_comment_outcome_unknown, '__module__', "dex_connectors.github.githubmock")

def create_issue_comment_defect_failure() -> Case[CreatedIssueComment]:
    return Case.branch_result(DEFECT, CreatedIssueComment(issue_number=42), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "createIssueComment", "GitHub comment body is required."))

setattr(create_issue_comment_defect_failure, '__module__', "dex_connectors.github.githubmock")


class Mock:

    def __init__(self, connection_name: str = "github") -> None:
        self.get_authenticated_profile_script: Query[GetAuthenticatedProfileInput, AuthenticatedProfile] = Query(GET_AUTHENTICATED_PROFILE_DEFINITION)
        self.get_authenticated_profile_script.default(get_authenticated_profile_octocat_profile())
        self.list_public_repositories_script: Query[ListPublicRepositoriesInput, PublicRepositories] = Query(LIST_PUBLIC_REPOSITORIES_DEFINITION)
        self.list_public_repositories_script.default(list_public_repositories_mixed_repositories())
        self.list_merged_pull_requests_script: Query[ListMergedPullRequestsInput, MergedPullRequestPage] = Query(LIST_MERGED_PULL_REQUESTS_DEFINITION)
        self.list_merged_pull_requests_script.default(list_merged_pull_requests_three_unordered_pages())
        self.list_pull_request_files_script: Query[ListPullRequestFilesInput, PullRequestFilePage] = Query(LIST_PULL_REQUEST_FILES_DEFINITION)
        self.list_pull_request_files_script.default(list_pull_request_files_three_pages_of_changes())
        self.list_releases_script: Query[ListReleasesInput, ReleasePage] = Query(LIST_RELEASES_DEFINITION)
        self.list_releases_script.default(list_releases_three_unordered_pages())
        self.list_commits_script: Query[ListCommitsInput, CommitPage] = Query(LIST_COMMITS_DEFINITION)
        self.list_commits_script.default(list_commits_three_pages_newest_first())
        self.list_issues_script: Query[ListIssuesInput, IssuePage] = Query(LIST_ISSUES_DEFINITION)
        self.list_issues_script.default(list_issues_three_pages_newest_first())
        self.create_issue_script: Mutation[CreateIssueInput, CreatedIssue] = Mutation(CREATE_ISSUE_DEFINITION)
        self.create_issue_script.default(create_issue_bug_report_created())
        self.set_issue_state_script: Mutation[SetIssueStateInput, UpdatedIssueState] = Mutation(SET_ISSUE_STATE_DEFINITION)
        self.set_issue_state_script.default(set_issue_state_closed_completed())
        self.replace_issue_labels_script: Mutation[ReplaceIssueLabelsInput, ReplacedIssueLabels] = Mutation(REPLACE_ISSUE_LABELS_DEFINITION)
        self.replace_issue_labels_script.default(replace_issue_labels_triaged_labels())
        self.create_issue_comment_script: Mutation[CreateIssueCommentInput, CreatedIssueComment] = Mutation(CREATE_ISSUE_COMMENT_DEFINITION)
        self.create_issue_comment_script.default(create_issue_comment_triage_note_created())
        self._connection = new_connection_with_operations(
            get_authenticated_profile=self.get_authenticated_profile_script,
            list_public_repositories=self.list_public_repositories_script,
            list_merged_pull_requests=self.list_merged_pull_requests_script,
            list_pull_request_files=self.list_pull_request_files_script,
            list_releases=self.list_releases_script,
            list_commits=self.list_commits_script,
            list_issues=self.list_issues_script,
            create_issue=self.create_issue_script,
            set_issue_state=self.set_issue_state_script,
            replace_issue_labels=self.replace_issue_labels_script,
            create_issue_comment=self.create_issue_comment_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.github.githubmock")

__all__ = [
    "Mock",
    "get_authenticated_profile_profile_loaded",
    "get_authenticated_profile_verified_email_required",
    "get_authenticated_profile_insufficient_scope",
    "get_authenticated_profile_authorization_revoked",
    "get_authenticated_profile_not_found",
    "get_authenticated_profile_provider_rejected",
    "get_authenticated_profile_invalid_response",
    "get_authenticated_profile_defect",
    "get_authenticated_profile_retry",
    "get_authenticated_profile_octocat_profile",
    "get_authenticated_profile_rate_limited",
    "get_authenticated_profile_verified_email_required_failure",
    "get_authenticated_profile_insufficient_scope_failure",
    "get_authenticated_profile_authorization_revoked_failure",
    "get_authenticated_profile_not_found_failure",
    "get_authenticated_profile_provider_rejected_failure",
    "get_authenticated_profile_invalid_response_failure",
    "get_authenticated_profile_defect_failure",
    "list_public_repositories_repositories_loaded",
    "list_public_repositories_insufficient_scope",
    "list_public_repositories_authorization_revoked",
    "list_public_repositories_not_found",
    "list_public_repositories_provider_rejected",
    "list_public_repositories_invalid_response",
    "list_public_repositories_defect",
    "list_public_repositories_retry",
    "list_public_repositories_mixed_repositories",
    "list_public_repositories_no_repositories",
    "list_public_repositories_rate_limited",
    "list_public_repositories_insufficient_scope_failure",
    "list_public_repositories_authorization_revoked_failure",
    "list_public_repositories_not_found_failure",
    "list_public_repositories_provider_rejected_failure",
    "list_public_repositories_invalid_response_failure",
    "list_public_repositories_defect_failure",
    "list_merged_pull_requests_listed",
    "list_merged_pull_requests_insufficient_scope",
    "list_merged_pull_requests_authorization_revoked",
    "list_merged_pull_requests_not_found",
    "list_merged_pull_requests_provider_rejected",
    "list_merged_pull_requests_invalid_response",
    "list_merged_pull_requests_defect",
    "list_merged_pull_requests_retry",
    "list_merged_pull_requests_three_unordered_pages",
    "list_merged_pull_requests_no_merges",
    "list_merged_pull_requests_incomplete_search",
    "list_merged_pull_requests_rate_limited",
    "list_merged_pull_requests_insufficient_scope_failure",
    "list_merged_pull_requests_authorization_revoked_failure",
    "list_merged_pull_requests_not_found_failure",
    "list_merged_pull_requests_provider_rejected_failure",
    "list_merged_pull_requests_invalid_response_failure",
    "list_merged_pull_requests_defect_failure",
    "list_pull_request_files_listed",
    "list_pull_request_files_insufficient_scope",
    "list_pull_request_files_authorization_revoked",
    "list_pull_request_files_not_found",
    "list_pull_request_files_provider_rejected",
    "list_pull_request_files_invalid_response",
    "list_pull_request_files_defect",
    "list_pull_request_files_retry",
    "list_pull_request_files_three_pages_of_changes",
    "list_pull_request_files_rate_limited",
    "list_pull_request_files_insufficient_scope_failure",
    "list_pull_request_files_authorization_revoked_failure",
    "list_pull_request_files_not_found_failure",
    "list_pull_request_files_provider_rejected_failure",
    "list_pull_request_files_invalid_response_failure",
    "list_pull_request_files_defect_failure",
    "list_releases_listed",
    "list_releases_insufficient_scope",
    "list_releases_authorization_revoked",
    "list_releases_not_found",
    "list_releases_provider_rejected",
    "list_releases_invalid_response",
    "list_releases_defect",
    "list_releases_retry",
    "list_releases_three_unordered_pages",
    "list_releases_no_releases",
    "list_releases_rate_limited",
    "list_releases_insufficient_scope_failure",
    "list_releases_authorization_revoked_failure",
    "list_releases_not_found_failure",
    "list_releases_provider_rejected_failure",
    "list_releases_invalid_response_failure",
    "list_releases_defect_failure",
    "list_commits_listed",
    "list_commits_insufficient_scope",
    "list_commits_authorization_revoked",
    "list_commits_not_found",
    "list_commits_provider_rejected",
    "list_commits_invalid_response",
    "list_commits_defect",
    "list_commits_retry",
    "list_commits_three_pages_newest_first",
    "list_commits_empty_repository",
    "list_commits_rate_limited",
    "list_commits_insufficient_scope_failure",
    "list_commits_authorization_revoked_failure",
    "list_commits_not_found_failure",
    "list_commits_provider_rejected_failure",
    "list_commits_invalid_response_failure",
    "list_commits_defect_failure",
    "list_issues_listed",
    "list_issues_insufficient_scope",
    "list_issues_authorization_revoked",
    "list_issues_not_found",
    "list_issues_provider_rejected",
    "list_issues_invalid_response",
    "list_issues_defect",
    "list_issues_retry",
    "list_issues_three_pages_newest_first",
    "list_issues_no_issues",
    "list_issues_rate_limited",
    "list_issues_insufficient_scope_failure",
    "list_issues_authorization_revoked_failure",
    "list_issues_not_found_failure",
    "list_issues_provider_rejected_failure",
    "list_issues_invalid_response_failure",
    "list_issues_defect_failure",
    "create_issue_created",
    "create_issue_insufficient_scope",
    "create_issue_authorization_revoked",
    "create_issue_not_found",
    "create_issue_provider_rejected",
    "create_issue_uncertain",
    "create_issue_defect",
    "create_issue_retry",
    "create_issue_bug_report_created",
    "create_issue_rate_limited",
    "create_issue_insufficient_scope_failure",
    "create_issue_authorization_revoked_failure",
    "create_issue_not_found_failure",
    "create_issue_issues_disabled_rejection",
    "create_issue_create_outcome_unknown",
    "create_issue_defect_failure",
    "set_issue_state_updated",
    "set_issue_state_insufficient_scope",
    "set_issue_state_authorization_revoked",
    "set_issue_state_not_found",
    "set_issue_state_provider_rejected",
    "set_issue_state_invalid_response",
    "set_issue_state_defect",
    "set_issue_state_retry",
    "set_issue_state_closed_completed",
    "set_issue_state_reopened",
    "set_issue_state_rate_limited",
    "set_issue_state_insufficient_scope_failure",
    "set_issue_state_authorization_revoked_failure",
    "set_issue_state_not_found_failure",
    "set_issue_state_issue_deleted_rejection",
    "set_issue_state_invalid_response_failure",
    "set_issue_state_defect_failure",
    "replace_issue_labels_replaced",
    "replace_issue_labels_insufficient_scope",
    "replace_issue_labels_authorization_revoked",
    "replace_issue_labels_not_found",
    "replace_issue_labels_provider_rejected",
    "replace_issue_labels_invalid_response",
    "replace_issue_labels_defect",
    "replace_issue_labels_retry",
    "replace_issue_labels_triaged_labels",
    "replace_issue_labels_labels_cleared",
    "replace_issue_labels_rate_limited",
    "replace_issue_labels_insufficient_scope_failure",
    "replace_issue_labels_authorization_revoked_failure",
    "replace_issue_labels_not_found_failure",
    "replace_issue_labels_invalid_label_rejection",
    "replace_issue_labels_invalid_response_failure",
    "replace_issue_labels_defect_failure",
    "create_issue_comment_created",
    "create_issue_comment_insufficient_scope",
    "create_issue_comment_authorization_revoked",
    "create_issue_comment_not_found",
    "create_issue_comment_provider_rejected",
    "create_issue_comment_uncertain",
    "create_issue_comment_defect",
    "create_issue_comment_retry",
    "create_issue_comment_triage_note_created",
    "create_issue_comment_rate_limited",
    "create_issue_comment_insufficient_scope_failure",
    "create_issue_comment_authorization_revoked_failure",
    "create_issue_comment_not_found_failure",
    "create_issue_comment_issue_deleted_rejection",
    "create_issue_comment_comment_outcome_unknown",
    "create_issue_comment_defect_failure",
]
