# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListRepositoriesInput identifies the workspace whose repositories are read.
@dataclass(frozen=True, slots=True)
class ListRepositoriesInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''


setattr(ListRepositoriesInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# Repository is a minimal Bitbucket repository summary.
@dataclass(frozen=True, slots=True)
class Repository:
    # UUID is the provider repository ID.
    uuid: str = ''
    # Name is its display name.
    name: str = ''
    # FullName combines workspace and repository slug.
    full_name: str = ''
    # IsPrivate reports repository visibility.
    is_private: bool = False


setattr(Repository, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# RepositoryPage is one Bitbucket repository page.
@dataclass(frozen=True, slots=True)
class RepositoryPage:
    # Values contains repositories, possibly none.
    values: tuple[Repository, ...] = ()
    # Next is the provider's next page URL, if any; applications must treat it as untrusted.
    next: str = ''
    # Page is the one-based page number.
    page: int = 0
    # PageLength is the provider page length.
    pagelen: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


RepositoryPage.__annotations__['values'] = tuple[Repository, ...] | None
RepositoryPage.__dataclass_fields__['values'].type = tuple[Repository, ...] | None
setattr(RepositoryPage, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# ListPullRequestsInput identifies a repository within a workspace.
@dataclass(frozen=True, slots=True)
class ListPullRequestsInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug within the workspace.
    repository: str = ''


setattr(ListPullRequestsInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequest is a minimal Bitbucket pull request summary.
@dataclass(frozen=True, slots=True)
class PullRequest:
    # ID is the repository-local numeric pull request ID.
    id: int = 0
    # Title is the pull request title.
    title: str = ''
    # State is the provider state such as OPEN.
    state: str = ''


setattr(PullRequest, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestPage is one Bitbucket pull request page.
@dataclass(frozen=True, slots=True)
class PullRequestPage:
    # Values contains pull requests, possibly none.
    values: tuple[PullRequest, ...] = ()
    # Next is the provider's next page URL, if any; applications must treat it as untrusted.
    next: str = ''
    # Page is the one-based page number.
    page: int = 0
    # PageLength is the provider page length.
    pagelen: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


PullRequestPage.__annotations__['values'] = tuple[PullRequest, ...] | None
PullRequestPage.__dataclass_fields__['values'].type = tuple[PullRequest, ...] | None
setattr(PullRequestPage, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# RepositoryPushChange reports one old and new Git ref target in a push.
@dataclass(frozen=True, slots=True)
class RepositoryPushChange:
    # OldRefType identifies a branch or tag before the push.
    old_ref_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'oldRefType', 'dex_json_omit_default': True})
    # OldBranch is the branch before the push, if any.
    old_branch: str = _dataclass_field(default='', metadata={'dex_json_name': 'oldBranch', 'dex_json_omit_default': True})
    # OldTag is the tag before the push, if any.
    old_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'oldTag', 'dex_json_omit_default': True})
    # OldTargetHash is the old commit hash, if any.
    old_target_hash: str = _dataclass_field(default='', metadata={'dex_json_name': 'oldTargetHash', 'dex_json_omit_default': True})
    # NewRefType identifies a branch or tag after the push.
    new_ref_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'newRefType', 'dex_json_omit_default': True})
    # NewBranch is the branch after the push, if any.
    new_branch: str = _dataclass_field(default='', metadata={'dex_json_name': 'newBranch', 'dex_json_omit_default': True})
    # NewTag is the tag after the push, if any.
    new_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'newTag', 'dex_json_omit_default': True})
    # NewTargetHash is the new commit hash, if any.
    new_target_hash: str = _dataclass_field(default='', metadata={'dex_json_name': 'newTargetHash', 'dex_json_omit_default': True})


setattr(RepositoryPushChange, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# RepositoryEvent is one HMAC-verified Bitbucket repository or workspace webhook event.
@dataclass(frozen=True, slots=True)
class RepositoryEvent:
    # EventKey is one of the supported Bitbucket event keys.
    event_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventKey'})
    # RepositoryUUID is the provider repository UUID.
    repository_uuid: str = _dataclass_field(default='', metadata={'dex_json_name': 'repositoryUuid'})
    # RepositoryFullName is the workspace and repository slug.
    repository_full_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'repositoryFullName'})
    # WorkspaceSlug identifies the workspace, when supplied by Bitbucket.
    workspace_slug: str = _dataclass_field(default='', metadata={'dex_json_name': 'workspaceSlug', 'dex_json_omit_default': True})
    # ProjectKey identifies a project event, when supplied by Bitbucket.
    project_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectKey', 'dex_json_omit_default': True})
    # IssueID identifies an issue event, when supplied by Bitbucket.
    issue_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueId', 'dex_json_omit_default': True})
    # PullRequestID is the repository-local ID for pull request events.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId', 'dex_json_omit_default': True})
    # CommentID identifies a pull request comment for comment events.
    comment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentId', 'dex_json_omit_default': True})
    # PushChanges contains branch changes for repo:push events.
    push_changes: tuple[RepositoryPushChange, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'pushChanges', 'dex_json_omit_default': True})


setattr(RepositoryEvent, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# RepositoryEventReceivedTriggerConfiguration limits accepted Bitbucket event keys.
# An empty list accepts every supported event key.
@dataclass(frozen=True, slots=True)
class RepositoryEventReceivedTriggerConfiguration:
    # EventKeys contains distinct supported event keys; empty accepts all.
    event_keys: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'eventKeys', 'dex_json_omit_default': True})


setattr(RepositoryEventReceivedTriggerConfiguration, '__module__', 'dex_connectors.atlassian_bitbucket.models')
