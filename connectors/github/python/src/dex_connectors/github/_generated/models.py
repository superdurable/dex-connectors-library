# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetAuthenticatedProfileInput contains the provider request fields for get authenticated profile.
@dataclass(frozen=True, slots=True)
class GetAuthenticatedProfileInput:
    pass


setattr(GetAuthenticatedProfileInput, '__module__', 'dex_connectors.github.models')


# AuthenticatedProfile represents the connector's authenticated profile data.
@dataclass(frozen=True, slots=True)
class AuthenticatedProfile:
    # Subject is the message subject.
    subject: str = ''
    # Login is the login for authenticated profile.
    login: str = ''
    # Name is the name for authenticated profile.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # VerifiedEmail is the verified email for authenticated profile.
    verified_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'verifiedEmail'})
    # AvatarURL is the avatar URL for authenticated profile.
    avatar_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'avatarUrl', 'dex_json_omit_default': True})
    # ProfileURL is the profile URL for authenticated profile.
    profile_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileUrl', 'dex_json_omit_default': True})
    # Company is the company for authenticated profile.
    company: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # BlogURL is the blog URL for authenticated profile.
    blog_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'blogUrl', 'dex_json_omit_default': True})
    # Location is the location for authenticated profile.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Bio is the bio for authenticated profile.
    bio: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # TwitterUsername is the twitter username for authenticated profile.
    twitter_username: str = _dataclass_field(default='', metadata={'dex_json_name': 'twitterUsername', 'dex_json_omit_default': True})
    # PublicRepos is the public repos for authenticated profile.
    public_repos: int = _dataclass_field(default=0, metadata={'dex_json_name': 'publicRepos'})
    # Followers is the followers for authenticated profile.
    followers: int = 0
    # Following is the following for authenticated profile.
    following: int = 0
    # CreatedAt is the created at for authenticated profile.
    created_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'createdAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # UpdatedAt is the updated at for authenticated profile.
    updated_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'updatedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')
        if isinstance(self.updated_at, str):
            object.__setattr__(self, 'updated_at', parse_go_datetime(self.updated_at, 'updated_at'))
        elif self.updated_at is not None:
            validate_go_datetime(self.updated_at, 'updated_at')


setattr(AuthenticatedProfile, '__module__', 'dex_connectors.github.models')


# ListPublicRepositoriesInput contains the provider request fields for list public repositories.
@dataclass(frozen=True, slots=True)
class ListPublicRepositoriesInput:
    # Login specifies login for list public repositories input.
    login: str = ''
    # Limit specifies limit for list public repositories input.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListPublicRepositoriesInput, '__module__', 'dex_connectors.github.models')


# Repository represents the connector's repository data.
@dataclass(frozen=True, slots=True)
class Repository:
    # ID is the stable provider identifier.
    id: int = 0
    # Name is the name for repository.
    name: str = ''
    # FullName is the full name for repository.
    full_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'fullName'})
    # Description is the description for repository.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ProfileURL is the profile URL for repository.
    profile_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileUrl', 'dex_json_omit_default': True})
    # HomepageURL is the homepage URL for repository.
    homepage_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'homepageUrl', 'dex_json_omit_default': True})
    # Language is the language for repository.
    language: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Topics is the topics for repository.
    topics: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Fork is the fork for repository.
    fork: bool = False
    # Archived is the archived for repository.
    archived: bool = False
    # Disabled is the disabled for repository.
    disabled: bool = False
    # StargazersCount is the stargazers count for repository.
    stargazers_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'stargazersCount'})
    # ForksCount is the forks count for repository.
    forks_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'forksCount'})
    # OpenIssuesCount is the open issues count for repository.
    open_issues_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'openIssuesCount'})
    # CreatedAt is the created at for repository.
    created_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'createdAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # UpdatedAt is the updated at for repository.
    updated_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'updatedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # PushedAt is the pushed at for repository.
    pushed_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'pushedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')
        if isinstance(self.updated_at, str):
            object.__setattr__(self, 'updated_at', parse_go_datetime(self.updated_at, 'updated_at'))
        elif self.updated_at is not None:
            validate_go_datetime(self.updated_at, 'updated_at')
        if isinstance(self.pushed_at, str):
            object.__setattr__(self, 'pushed_at', parse_go_datetime(self.pushed_at, 'pushed_at'))
        elif self.pushed_at is not None:
            validate_go_datetime(self.pushed_at, 'pushed_at')


setattr(Repository, '__module__', 'dex_connectors.github.models')


# PublicRepositories represents the connector's public repositories data.
@dataclass(frozen=True, slots=True)
class PublicRepositories:
    # Repositories is the repositories for public repositories.
    repositories: tuple[Repository, ...] = ()
    # Truncated is the truncated for public repositories.
    truncated: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'repositories', _replace_nil_slices(self.repositories, 1))


PublicRepositories.__annotations__['repositories'] = tuple[Repository, ...] | None
PublicRepositories.__dataclass_fields__['repositories'].type = tuple[Repository, ...] | None
setattr(PublicRepositories, '__module__', 'dex_connectors.github.models')


# ListMergedPullRequestsInput selects one page of pull requests merged within an inclusive time window.
@dataclass(frozen=True, slots=True)
class ListMergedPullRequestsInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # MergedAfter is the inclusive window start. GitHub search receives it in UTC with second precision.
    merged_after: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'mergedAfter', 'dex_json_format': 'rfc3339'})
    # MergedBefore is the inclusive window end and must be after MergedAfter. GitHub search receives it in
    # UTC with second precision.
    merged_before: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'mergedBefore', 'dex_json_format': 'rfc3339'})
    # PageSize is 1 through 100. Zero selects 30.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Page is one-based. Zero selects 1.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.merged_after, str):
            object.__setattr__(self, 'merged_after', parse_go_datetime(self.merged_after, 'merged_after'))
        elif self.merged_after is not None:
            validate_go_datetime(self.merged_after, 'merged_after')
        if isinstance(self.merged_before, str):
            object.__setattr__(self, 'merged_before', parse_go_datetime(self.merged_before, 'merged_before'))
        elif self.merged_before is not None:
            validate_go_datetime(self.merged_before, 'merged_before')


setattr(ListMergedPullRequestsInput, '__module__', 'dex_connectors.github.models')


# MergedPullRequest is one merged pull request with bounded text.
@dataclass(frozen=True, slots=True)
class MergedPullRequest:
    # Number is the pull request number within its repository.
    number: int = 0
    # Title is the trimmed pull request title, bounded to 1024 bytes.
    title: str = ''
    # Body is the beginning of the pull request body, bounded by the maxPullRequestBodyCharacters
    # configuration field.
    body: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # BodyTruncated reports that Body omits the end of the pull request body.
    body_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'bodyTruncated'})
    # URL is the pull request's GitHub web URL, or empty when GitHub returns an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # AuthorLogin is the author's GitHub login, or empty when GitHub omits the author.
    author_login: str = _dataclass_field(default='', metadata={'dex_json_name': 'authorLogin', 'dex_json_omit_default': True})
    # MergedAt is the merge time in UTC.
    merged_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'mergedAt', 'dex_json_format': 'rfc3339'})
    # Labels holds up to 100 non-empty label names, each bounded to 256 bytes.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.merged_at, str):
            object.__setattr__(self, 'merged_at', parse_go_datetime(self.merged_at, 'merged_at'))
        elif self.merged_at is not None:
            validate_go_datetime(self.merged_at, 'merged_at')


setattr(MergedPullRequest, '__module__', 'dex_connectors.github.models')


# MergedPullRequestPage is one bounded GitHub search page. NextPage is zero when no page follows.
@dataclass(frozen=True, slots=True)
class MergedPullRequestPage:
    # PullRequests holds this page's merged pull requests, newest created first.
    pull_requests: tuple[MergedPullRequest, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'pullRequests'})
    # TotalCount is GitHub's count of every matching pull request. It can exceed the 1000 results that
    # GitHub search serves; narrow the window to read them all.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})
    # IncompleteResults reports that GitHub search timed out before it found every match.
    incomplete_results: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'incompleteResults'})
    # NextPage is the one-based page that follows, or zero when this is the last page.
    next_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'pull_requests', _replace_nil_slices(self.pull_requests, 1))


MergedPullRequestPage.__annotations__['pull_requests'] = tuple[MergedPullRequest, ...] | None
MergedPullRequestPage.__dataclass_fields__['pull_requests'].type = tuple[MergedPullRequest, ...] | None
setattr(MergedPullRequestPage, '__module__', 'dex_connectors.github.models')


# ListPullRequestFilesInput selects one page of files changed by one pull request.
@dataclass(frozen=True, slots=True)
class ListPullRequestFilesInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # Number is the positive pull request number.
    number: int = 0
    # PageSize is 1 through 100. Zero selects 50.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Page is one-based. Zero selects 1.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListPullRequestFilesInput, '__module__', 'dex_connectors.github.models')


# PullRequestFile is one file changed by a pull request, with a bounded patch.
@dataclass(frozen=True, slots=True)
class PullRequestFile:
    # Filename is the file's repository path after the change.
    filename: str = ''
    # PreviousFilename is the file's path before a rename, or empty.
    previous_filename: str = _dataclass_field(default='', metadata={'dex_json_name': 'previousFilename', 'dex_json_omit_default': True})
    # Status is GitHub's change status, such as added, modified, removed, or renamed.
    status: str = ''
    # Additions is the number of added lines.
    additions: int = 0
    # Deletions is the number of removed lines.
    deletions: int = 0
    # Changes is the number of changed lines.
    changes: int = 0
    # Patch is the beginning of the file's unified diff, bounded by the maxPatchCharacters configuration
    # field. GitHub omits the patch for a binary or very large file, which leaves Patch empty.
    patch: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PatchTruncated reports that Patch omits the end of GitHub's patch.
    patch_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'patchTruncated'})


setattr(PullRequestFile, '__module__', 'dex_connectors.github.models')


# PullRequestFilePage is one bounded page of changed files. NextPage is zero when no page follows.
@dataclass(frozen=True, slots=True)
class PullRequestFilePage:
    # Files holds this page's changed files in GitHub's order.
    files: tuple[PullRequestFile, ...] = ()
    # NextPage is the one-based page that follows, or zero when this is the last page.
    next_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'files', _replace_nil_slices(self.files, 1))


PullRequestFilePage.__annotations__['files'] = tuple[PullRequestFile, ...] | None
PullRequestFilePage.__dataclass_fields__['files'].type = tuple[PullRequestFile, ...] | None
setattr(PullRequestFilePage, '__module__', 'dex_connectors.github.models')


# ListReleasesInput selects a single bounded page; date filtering is performed by the caller.
@dataclass(frozen=True, slots=True)
class ListReleasesInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner.
    repository: str = ''
    # PageSize is 1 through 100. Zero selects 30.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Page is one-based. Zero selects 1.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # MaxBodyCharacters bounds each release's notes to 1 through 16384 Unicode characters. Zero selects 4000.
    max_body_characters: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxBodyCharacters', 'dex_json_omit_default': True})


setattr(ListReleasesInput, '__module__', 'dex_connectors.github.models')


# Release contains provider identity and bounded release notes, never credentials or asset contents.
@dataclass(frozen=True, slots=True)
class Release:
    # ID is the stable GitHub release ID; a tag or title can be edited without changing it.
    id: int = 0
    # TagName is the release's tag, bounded to 255 bytes.
    tag_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagName'})
    # Name is the optional release title, bounded to 1024 bytes.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # URL is the safe public web URL, or empty if GitHub returned an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Body is the beginning of the release notes, limited by MaxBodyCharacters.
    body: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # BodyTruncated reports whether the notes were shortened.
    body_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'bodyTruncated'})
    # IsDraft reports an unpublished draft visible to this grant.
    is_draft: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isDraft'})
    # IsPrerelease reports GitHub's prerelease flag.
    is_prerelease: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isPrerelease'})
    # CreatedAt is GitHub's creation timestamp; it must not be used as publication time.
    created_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'createdAt', 'dex_json_format': 'rfc3339'})
    # PublishedAt is the publication time in UTC, absent for an unpublished draft.
    published_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'publishedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')
        if isinstance(self.published_at, str):
            object.__setattr__(self, 'published_at', parse_go_datetime(self.published_at, 'published_at'))
        elif self.published_at is not None:
            validate_go_datetime(self.published_at, 'published_at')


setattr(Release, '__module__', 'dex_connectors.github.models')


# ReleasePage contains one page in provider order, which is not necessarily publication-date order.
@dataclass(frozen=True, slots=True)
class ReleasePage:
    # Releases holds the page, including drafts visible to the grant and prereleases.
    releases: tuple[Release, ...] = ()
    # NextPage is the following page number, or zero when GitHub provides no next link.
    next_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'releases', _replace_nil_slices(self.releases, 1))


ReleasePage.__annotations__['releases'] = tuple[Release, ...] | None
ReleasePage.__dataclass_fields__['releases'].type = tuple[Release, ...] | None
setattr(ReleasePage, '__module__', 'dex_connectors.github.models')


# ListCommitsInput selects one page of commits within a time window, optionally from one ref and path.
@dataclass(frozen=True, slots=True)
class ListCommitsInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # Since is the window start. GitHub receives it as since, in UTC with second precision.
    since: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_format': 'rfc3339'})
    # Until is the window end and must be after Since. GitHub receives it as until, in UTC with second
    # precision.
    until: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_format': 'rfc3339'})
    # Path limits commits to those that changed one file or directory path.
    path: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Ref is a branch, tag, or commit SHA. Empty selects the repository default branch.
    ref: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is 1 through 100. Zero selects 30.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Page is one-based. Zero selects 1.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.since, str):
            object.__setattr__(self, 'since', parse_go_datetime(self.since, 'since'))
        elif self.since is not None:
            validate_go_datetime(self.since, 'since')
        if isinstance(self.until, str):
            object.__setattr__(self, 'until', parse_go_datetime(self.until, 'until'))
        elif self.until is not None:
            validate_go_datetime(self.until, 'until')


setattr(ListCommitsInput, '__module__', 'dex_connectors.github.models')


# CommitSummary is one commit with a bounded message. It never contains commit email addresses.
@dataclass(frozen=True, slots=True)
class CommitSummary:
    # SHA is the commit's lowercase hexadecimal SHA-1 or SHA-256 object name.
    sha: str = ''
    # Message is the beginning of the commit message, bounded by the maxCommitMessageCharacters
    # configuration field.
    message: str = ''
    # MessageTruncated reports that Message omits the end of the commit message.
    message_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'messageTruncated'})
    # AuthorLogin is the GitHub login linked to the commit author, or empty when GitHub links none.
    author_login: str = _dataclass_field(default='', metadata={'dex_json_name': 'authorLogin', 'dex_json_omit_default': True})
    # AuthorName is the trimmed Git author name, bounded to 256 bytes.
    author_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'authorName', 'dex_json_omit_default': True})
    # AuthoredAt is the Git author time in UTC.
    authored_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'authoredAt', 'dex_json_format': 'rfc3339'})
    # CommittedAt is the Git committer time in UTC.
    committed_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'committedAt', 'dex_json_format': 'rfc3339'})
    # URL is the commit's GitHub web URL, or empty when GitHub returns an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.authored_at, str):
            object.__setattr__(self, 'authored_at', parse_go_datetime(self.authored_at, 'authored_at'))
        elif self.authored_at is not None:
            validate_go_datetime(self.authored_at, 'authored_at')
        if isinstance(self.committed_at, str):
            object.__setattr__(self, 'committed_at', parse_go_datetime(self.committed_at, 'committed_at'))
        elif self.committed_at is not None:
            validate_go_datetime(self.committed_at, 'committed_at')


setattr(CommitSummary, '__module__', 'dex_connectors.github.models')


# CommitPage is one bounded page of commits. NextPage is zero when no page follows.
@dataclass(frozen=True, slots=True)
class CommitPage:
    # Commits holds this page's commits in GitHub's order, newest first.
    commits: tuple[CommitSummary, ...] = ()
    # NextPage is the one-based page that follows, or zero when this is the last page.
    next_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'commits', _replace_nil_slices(self.commits, 1))


CommitPage.__annotations__['commits'] = tuple[CommitSummary, ...] | None
CommitPage.__dataclass_fields__['commits'].type = tuple[CommitSummary, ...] | None
setattr(CommitPage, '__module__', 'dex_connectors.github.models')


# ListIssuesInput selects one page of a repository's issues, newest created first.
@dataclass(frozen=True, slots=True)
class ListIssuesInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # State is open, closed, or all. Empty selects open.
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Labels keeps only issues that carry every listed label name. A name cannot contain a comma, because
    # GitHub receives the list comma-separated.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Creator keeps only issues opened by this GitHub login.
    creator: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UpdatedSince keeps only issues updated at or after this time. GitHub receives it in UTC with second
    # precision.
    updated_since: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'updatedSince', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # PageSize is 1 through 100. Zero selects 30.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Page is one-based. Zero selects 1.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # MaxBodyCharacters bounds each issue body to 1 through 16384 Unicode characters. Zero selects 4000.
    max_body_characters: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxBodyCharacters', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.updated_since, str):
            object.__setattr__(self, 'updated_since', parse_go_datetime(self.updated_since, 'updated_since'))
        elif self.updated_since is not None:
            validate_go_datetime(self.updated_since, 'updated_since')


setattr(ListIssuesInput, '__module__', 'dex_connectors.github.models')


# Issue is one repository issue with a bounded body.
@dataclass(frozen=True, slots=True)
class Issue:
    # Number is the issue number within its repository.
    number: int = 0
    # NodeID is GitHub's global node ID for the issue, such as I_kwDOAbCdEs4AAAAM.
    node_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'nodeId'})
    # Title is the trimmed issue title, bounded to 1024 bytes.
    title: str = ''
    # Body is the beginning of the Markdown body, bounded by ListIssuesInput.MaxBodyCharacters. It keeps the
    # hidden marker comment of an issue that createIssue wrote.
    body: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # BodyTruncated reports that Body omits the end of the issue body.
    body_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'bodyTruncated'})
    # State is open or closed.
    state: str = ''
    # StateReason is GitHub's reason for the state, such as completed, not_planned, or reopened, when set.
    state_reason: str = _dataclass_field(default='', metadata={'dex_json_name': 'stateReason', 'dex_json_omit_default': True})
    # URL is the issue's GitHub web URL, or empty when GitHub returns an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # AuthorLogin is the login of the account that opened the issue, or empty when GitHub omits it.
    author_login: str = _dataclass_field(default='', metadata={'dex_json_name': 'authorLogin', 'dex_json_omit_default': True})
    # Labels holds up to 100 label names, each bounded to 256 bytes.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Assignees holds up to 100 assignee logins.
    assignees: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Comments is the number of comments on the issue.
    comments: int = 0
    # CreatedAt is the creation time in UTC.
    created_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'createdAt', 'dex_json_format': 'rfc3339'})
    # UpdatedAt is the last update time in UTC.
    updated_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'updatedAt', 'dex_json_format': 'rfc3339'})
    # ClosedAt is the close time in UTC, absent for an open issue.
    closed_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'closedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')
        if isinstance(self.updated_at, str):
            object.__setattr__(self, 'updated_at', parse_go_datetime(self.updated_at, 'updated_at'))
        elif self.updated_at is not None:
            validate_go_datetime(self.updated_at, 'updated_at')
        if isinstance(self.closed_at, str):
            object.__setattr__(self, 'closed_at', parse_go_datetime(self.closed_at, 'closed_at'))
        elif self.closed_at is not None:
            validate_go_datetime(self.closed_at, 'closed_at')


setattr(Issue, '__module__', 'dex_connectors.github.models')


# IssuePage is one bounded page of issues. NextPage is zero when no page follows.
@dataclass(frozen=True, slots=True)
class IssuePage:
    # Issues holds this page's issues, newest created first. GitHub lists pull requests with issues; they are
    # left out, so a page can hold fewer than PageSize issues while NextPage is nonzero.
    issues: tuple[Issue, ...] = ()
    # NextPage is the one-based page that follows, or zero when this is the last page.
    next_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'issues', _replace_nil_slices(self.issues, 1))


IssuePage.__annotations__['issues'] = tuple[Issue, ...] | None
IssuePage.__dataclass_fields__['issues'].type = tuple[Issue, ...] | None
setattr(IssuePage, '__module__', 'dex_connectors.github.models')


# CreateIssueInput describes one issue to create.
@dataclass(frozen=True, slots=True)
class CreateIssueInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # Title is the issue title, 1 through 256 Unicode characters after surrounding whitespace is trimmed,
    # without line breaks or other control characters.
    title: str = ''
    # Body is the Markdown issue body. The connector appends a hidden HTML comment that marks the issue for
    # read-back, so Body holds at most 65536 characters less that marker; empty sends only the marker.
    body: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Labels names up to 100 labels of 1 through 50 characters. GitHub applies labels only for an account
    # with push access and drops them silently otherwise; CreatedIssue.Labels lists the labels applied.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Assignees lists up to 10 GitHub logins. GitHub applies assignees only for an account with push access
    # and drops them silently otherwise; CreatedIssue.Assignees lists the assignees applied.
    assignees: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(CreateIssueInput, '__module__', 'dex_connectors.github.models')


# CreatedIssue identifies the created issue. On every other branch only Owner, Repository, and Title are
# set, echoing the request so the application can reconcile.
@dataclass(frozen=True, slots=True)
class CreatedIssue:
    # Owner echoes the requested repository owner.
    owner: str = ''
    # Repository echoes the requested repository name.
    repository: str = ''
    # Title is GitHub's title of the created issue, or the requested title on other branches.
    title: str = ''
    # Number is the issue number within its repository.
    number: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # ID is GitHub's numeric REST ID for the issue.
    id: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # NodeID is GitHub's global node ID for the issue.
    node_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'nodeId', 'dex_json_omit_default': True})
    # URL is the issue's GitHub web URL, or empty when GitHub returns an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # State is the issue state GitHub returned, normally open.
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CreatedAt is the creation time in UTC.
    created_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'createdAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # Labels lists the label names GitHub applied.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Assignees lists the logins GitHub assigned.
    assignees: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')


setattr(CreatedIssue, '__module__', 'dex_connectors.github.models')


# SetIssueStateInput names one existing issue and the state to set.
@dataclass(frozen=True, slots=True)
class SetIssueStateInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # IssueNumber is the positive issue number within the repository.
    issue_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueNumber'})
    # State is open or closed.
    state: str = ''
    # StateReason is completed or not_planned with State closed, or reopened with State open. Empty lets
    # GitHub choose: completed for a close and reopened for a reopen. Setting the same state with another
    # reason changes only the reason.
    state_reason: str = _dataclass_field(default='', metadata={'dex_json_name': 'stateReason', 'dex_json_omit_default': True})


setattr(SetIssueStateInput, '__module__', 'dex_connectors.github.models')


# UpdatedIssueState is the issue's state after the update. On every other branch only Number is set,
# echoing the requested issue number.
@dataclass(frozen=True, slots=True)
class UpdatedIssueState:
    # Number is the issue number within its repository.
    number: int = 0
    # URL is the issue's GitHub web URL, or empty when GitHub returns an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # State is open or closed as GitHub returned it.
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # StateReason is GitHub's reason for the state, such as completed, not_planned, or reopened, when set.
    state_reason: str = _dataclass_field(default='', metadata={'dex_json_name': 'stateReason', 'dex_json_omit_default': True})
    # UpdatedAt is the issue's last update time in UTC.
    updated_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'updatedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.updated_at, str):
            object.__setattr__(self, 'updated_at', parse_go_datetime(self.updated_at, 'updated_at'))
        elif self.updated_at is not None:
            validate_go_datetime(self.updated_at, 'updated_at')


setattr(UpdatedIssueState, '__module__', 'dex_connectors.github.models')


# ReplaceIssueLabelsInput names one existing issue and the complete label set it should carry.
@dataclass(frozen=True, slots=True)
class ReplaceIssueLabelsInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # IssueNumber is the positive issue number within the repository.
    issue_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueNumber'})
    # Labels names up to 100 labels of 1 through 50 characters that replace every current label; surrounding
    # whitespace is trimmed and an empty list removes all labels. GitHub creates a named label the repository
    # lacks.
    labels: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


ReplaceIssueLabelsInput.__annotations__['labels'] = tuple[str, ...] | None
ReplaceIssueLabelsInput.__dataclass_fields__['labels'].type = tuple[str, ...] | None
setattr(ReplaceIssueLabelsInput, '__module__', 'dex_connectors.github.models')


# ReplacedIssueLabels is the issue's label set after the replacement. On every other branch only Number is
# set, echoing the requested issue number.
@dataclass(frozen=True, slots=True)
class ReplacedIssueLabels:
    # Number is the issue number within its repository.
    number: int = 0
    # Labels lists the label names GitHub reports on the issue, each bounded to 256 bytes.
    labels: tuple[str, ...] = ()
    # URL is the issue's GitHub web URL, derived from the configured base URL for GitHub.com or a GitHub
    # Enterprise Server /api/v3 URL, and empty otherwise.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


ReplacedIssueLabels.__annotations__['labels'] = tuple[str, ...] | None
ReplacedIssueLabels.__dataclass_fields__['labels'].type = tuple[str, ...] | None
setattr(ReplacedIssueLabels, '__module__', 'dex_connectors.github.models')


# CreateIssueCommentInput describes one comment to add to an existing issue.
@dataclass(frozen=True, slots=True)
class CreateIssueCommentInput:
    # Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    owner: str = ''
    # Repository is the repository name without its owner, such as hello-world.
    repository: str = ''
    # IssueNumber is the positive issue number within the repository.
    issue_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueNumber'})
    # Body is the nonblank Markdown comment. The connector appends a hidden HTML comment that marks the
    # comment for read-back, so Body holds at most 65536 characters less that marker.
    body: str = ''


setattr(CreateIssueCommentInput, '__module__', 'dex_connectors.github.models')


# CreatedIssueComment identifies the created comment. On every other branch only IssueNumber is set,
# echoing the request so the application can reconcile.
@dataclass(frozen=True, slots=True)
class CreatedIssueComment:
    # IssueNumber echoes the requested issue number.
    issue_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueNumber'})
    # CommentID is GitHub's numeric REST ID for the comment.
    comment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentId', 'dex_json_omit_default': True})
    # URL is the comment's GitHub web URL, or empty when GitHub returns an unsafe URL.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CreatedAt is the creation time in UTC.
    created_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'createdAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')


setattr(CreatedIssueComment, '__module__', 'dex_connectors.github.models')
