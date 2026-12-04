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


# ListBranchesInput identifies a Bitbucket repository.
@dataclass(frozen=True, slots=True)
class ListBranchesInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''


setattr(ListBranchesInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# BranchTarget identifies the commit at a Bitbucket branch tip.
@dataclass(frozen=True, slots=True)
class BranchTarget:
    # Hash is the full target commit hash.
    hash: str = ''


setattr(BranchTarget, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# Branch is a Bitbucket repository branch.
@dataclass(frozen=True, slots=True)
class Branch:
    # Name is the branch name without refs/heads/.
    name: str = ''
    # Target identifies the branch tip.
    target: BranchTarget = _dataclass_field(default_factory=BranchTarget)


setattr(Branch, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# BranchPage is one provider page of branches.
@dataclass(frozen=True, slots=True)
class BranchPage:
    # Values contains the returned branches.
    values: tuple[Branch, ...] = ()
    # Next is an untrusted provider pagination URL.
    next: str = ''
    # Page is the one-based page number.
    page: int = 0
    # PageLength is the provider page length.
    pagelen: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


BranchPage.__annotations__['values'] = tuple[Branch, ...] | None
BranchPage.__dataclass_fields__['values'].type = tuple[Branch, ...] | None
setattr(BranchPage, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# BranchRefInput identifies one branch in a repository.
@dataclass(frozen=True, slots=True)
class BranchRefInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # Name is the branch name without refs/heads/.
    name: str = ''


setattr(BranchRefInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# CreateBranchInput selects a name and exact target commit.
@dataclass(frozen=True, slots=True)
class CreateBranchInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # Name is the new branch name without refs/heads/.
    name: str = ''
    # TargetHash is the full 40-character target commit hash.
    target_hash: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetHash'})


setattr(CreateBranchInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# DeletedBranch identifies a deleted branch.
@dataclass(frozen=True, slots=True)
class DeletedBranch:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # Name is the deleted branch name.
    name: str = ''


setattr(DeletedBranch, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestActionInput identifies an existing pull request.
@dataclass(frozen=True, slots=True)
class PullRequestActionInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # PullRequestID is the positive repository-local ID.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})


setattr(PullRequestActionInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestCommentContent is the Markdown source of a Bitbucket comment.
@dataclass(frozen=True, slots=True)
class PullRequestCommentContent:
    # Raw is the Markdown text.
    raw: str = ''


setattr(PullRequestCommentContent, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestCommentResolution identifies a resolved comment state.
@dataclass(frozen=True, slots=True)
class PullRequestCommentResolution:
    # CreatedOn is the provider timestamp when the resolution was created.
    created_on: str = ''


setattr(PullRequestCommentResolution, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestComment is one repository-local pull request comment.
@dataclass(frozen=True, slots=True)
class PullRequestComment:
    # ID is the positive comment ID.
    id: int = 0
    # Content contains the provider's Markdown source.
    content: PullRequestCommentContent = _dataclass_field(default_factory=PullRequestCommentContent)
    # Deleted reports whether Bitbucket has deleted the comment.
    deleted: bool = False
    # Resolution is present when the comment thread is resolved.
    resolution: PullRequestCommentResolution | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(PullRequestComment, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestCommentPage is one provider page of comments.
@dataclass(frozen=True, slots=True)
class PullRequestCommentPage:
    # Values contains the returned comments.
    values: tuple[PullRequestComment, ...] = ()
    # Next is an untrusted provider pagination URL.
    next: str = ''
    # Page is the one-based page number.
    page: int = 0
    # PageLength is the provider page length.
    pagelen: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


PullRequestCommentPage.__annotations__['values'] = tuple[PullRequestComment, ...] | None
PullRequestCommentPage.__dataclass_fields__['values'].type = tuple[PullRequestComment, ...] | None
setattr(PullRequestCommentPage, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# PullRequestCommentIDInput identifies a comment in one pull request.
@dataclass(frozen=True, slots=True)
class PullRequestCommentIDInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # PullRequestID is the repository-local pull request ID.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})
    # CommentID is the positive comment ID.
    comment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentId'})


setattr(PullRequestCommentIDInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# CreatePullRequestCommentInput supplies Markdown text for a new PR comment.
@dataclass(frozen=True, slots=True)
class CreatePullRequestCommentInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # PullRequestID is the repository-local pull request ID.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})
    # Raw is the new comment's Markdown text.
    raw: str = ''


setattr(CreatePullRequestCommentInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# UpdatePullRequestCommentInput replaces the Markdown text of one comment.
@dataclass(frozen=True, slots=True)
class UpdatePullRequestCommentInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # PullRequestID is the repository-local pull request ID.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})
    # CommentID is the positive comment ID.
    comment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentId'})
    # Raw is the complete replacement Markdown text.
    raw: str = ''


setattr(UpdatePullRequestCommentInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# DeletedPullRequestComment identifies a successfully deleted comment.
@dataclass(frozen=True, slots=True)
class DeletedPullRequestComment:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # PullRequestID is the repository-local pull request ID.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})
    # CommentID is the deleted comment ID.
    comment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentId'})


setattr(DeletedPullRequestComment, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# CreatePullRequestInput selects two branches of one repository.
@dataclass(frozen=True, slots=True)
class CreatePullRequestInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # Title is the new pull request title.
    title: str = ''
    # SourceBranch is the source branch name.
    source_branch: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceBranch'})
    # DestinationBranch is the destination branch name.
    destination_branch: str = _dataclass_field(default='', metadata={'dex_json_name': 'destinationBranch'})


setattr(CreatePullRequestInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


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


# CreateRepositoryInput selects a stable slug, name, and visibility.
@dataclass(frozen=True, slots=True)
class CreateRepositoryInput:
    # Workspace is the owning Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the new repository slug.
    repository: str = ''
    # Name is the display name, up to 255 bytes.
    name: str = ''
    # IsPrivate selects private or public visibility; it must be supplied.
    is_private: bool | None = None


setattr(CreateRepositoryInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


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


# UpdateRepositoryInput replaces a repository name and visibility.
@dataclass(frozen=True, slots=True)
class UpdateRepositoryInput:
    # Workspace is the owning Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''
    # Name is the complete replacement display name, up to 255 bytes.
    name: str = ''
    # IsPrivate selects private or public visibility; it must be supplied.
    is_private: bool | None = None


setattr(UpdateRepositoryInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# DeleteRepositoryInput identifies a repository to delete.
@dataclass(frozen=True, slots=True)
class DeleteRepositoryInput:
    # Workspace is the owning Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug.
    repository: str = ''


setattr(DeleteRepositoryInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# DeletedRepository records the workspace and slug whose deletion succeeded.
@dataclass(frozen=True, slots=True)
class DeletedRepository:
    # Workspace is the owning Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the deleted repository slug.
    repository: str = ''


setattr(DeletedRepository, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# GetRepositoryInput identifies one repository within a workspace.
@dataclass(frozen=True, slots=True)
class GetRepositoryInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug in that workspace.
    repository: str = ''


setattr(GetRepositoryInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# GetPullRequestInput identifies one repository-local pull request.
@dataclass(frozen=True, slots=True)
class GetPullRequestInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug in that workspace.
    repository: str = ''
    # PullRequestID is the positive numeric ID in that repository.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})


setattr(GetPullRequestInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# UpdatePullRequestTitleInput selects a pull request and supplies its complete new title.
@dataclass(frozen=True, slots=True)
class UpdatePullRequestTitleInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''
    # Repository is the repository slug in that workspace.
    repository: str = ''
    # PullRequestID is the positive numeric ID in that repository.
    pull_request_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pullRequestId'})
    # Title is the full replacement title; blank is invalid.
    title: str = ''


setattr(UpdatePullRequestTitleInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


# ListRepositoriesInput identifies the workspace whose repositories are read.
@dataclass(frozen=True, slots=True)
class ListRepositoriesInput:
    # Workspace is the Bitbucket workspace slug.
    workspace: str = ''


setattr(ListRepositoriesInput, '__module__', 'dex_connectors.atlassian_bitbucket.models')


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
