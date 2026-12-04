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


# CreateIssueInput supplies the project, title, and optional description.
@dataclass(frozen=True, slots=True)
class CreateIssueInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Title is the nonblank issue title.
    title: str = ''
    # Description is optional Markdown content.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateIssueInput, '__module__', 'dex_connectors.gitlab.models')


# Issue is a GitLab issue summary.
@dataclass(frozen=True, slots=True)
class Issue:
    # ID is the global issue identifier.
    id: int = 0
    # IID is the issue number inside its project.
    iid: int = 0
    # Title is the issue title.
    title: str = ''
    # Labels is the issue's complete label set.
    labels: tuple[str, ...] = ()
    # WebURL links to the issue in GitLab.
    web_url: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


Issue.__annotations__['labels'] = tuple[str, ...] | None
Issue.__dataclass_fields__['labels'].type = tuple[str, ...] | None
setattr(Issue, '__module__', 'dex_connectors.gitlab.models')


# CreateIssueCommentInput supplies the issue and comment body.
@dataclass(frozen=True, slots=True)
class CreateIssueCommentInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # IssueIID is the project-local issue number.
    issue_iid: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueIid'})
    # Body is the nonblank comment content.
    body: str = ''


setattr(CreateIssueCommentInput, '__module__', 'dex_connectors.gitlab.models')


# IssueComment is the identity and content of a GitLab issue note.
@dataclass(frozen=True, slots=True)
class IssueComment:
    # ID is the global note ID.
    id: int = 0
    # Body is GitLab's stored comment content.
    body: str = ''


setattr(IssueComment, '__module__', 'dex_connectors.gitlab.models')


# GetIssueInput selects an issue by project and project-local IID.
@dataclass(frozen=True, slots=True)
class GetIssueInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # IssueIID is the positive project-local issue number.
    issue_iid: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueIid'})


setattr(GetIssueInput, '__module__', 'dex_connectors.gitlab.models')


# EditIssueInput supplies absolute issue fields to replace.
@dataclass(frozen=True, slots=True)
class EditIssueInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # IssueIID is the positive project-local issue number.
    issue_iid: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueIid'})
    # Title replaces the title when present.
    title: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Description replaces Markdown content when present, including empty to clear it.
    description: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # StateEvent is close or reopen; blank leaves state unchanged.
    state_event: str = _dataclass_field(default='', metadata={'dex_json_name': 'stateEvent', 'dex_json_omit_default': True})


setattr(EditIssueInput, '__module__', 'dex_connectors.gitlab.models')


# DeleteIssueOutput identifies the issue removed by the API.
@dataclass(frozen=True, slots=True)
class DeleteIssueOutput:
    # ProjectID is the original project identifier.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # IssueIID is the removed project-local issue number.
    issue_iid: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueIid'})


setattr(DeleteIssueOutput, '__module__', 'dex_connectors.gitlab.models')


# GetProjectInput identifies a project by numeric ID or namespace path.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # ProjectID is a numeric ID or namespace path, such as meridian/web.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(GetProjectInput, '__module__', 'dex_connectors.gitlab.models')


# Project is a GitLab project summary.
@dataclass(frozen=True, slots=True)
class Project:
    # ID is the project's numeric identifier.
    id: int = 0
    # Name is the project display name.
    name: str = ''
    # PathWithNamespace is the full group and project path.
    path_with_namespace: str = ''
    # WebURL links to the project's GitLab page.
    web_url: str = ''


setattr(Project, '__module__', 'dex_connectors.gitlab.models')


# ListIssuesInput identifies the project whose issues are listed.
@dataclass(frozen=True, slots=True)
class ListIssuesInput:
    # ProjectID is a numeric ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(ListIssuesInput, '__module__', 'dex_connectors.gitlab.models')


# IssuesPage contains GitLab's default issue page.
@dataclass(frozen=True, slots=True)
class IssuesPage:
    # Issues contains one provider page, possibly empty.
    issues: tuple[Issue, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'issues', _replace_nil_slices(self.issues, 1))


IssuesPage.__annotations__['issues'] = tuple[Issue, ...] | None
IssuesPage.__dataclass_fields__['issues'].type = tuple[Issue, ...] | None
setattr(IssuesPage, '__module__', 'dex_connectors.gitlab.models')


# UpdateIssueLabelsInput replaces every label on one issue; an empty list clears them.
@dataclass(frozen=True, slots=True)
class UpdateIssueLabelsInput:
    # ProjectID is a numeric ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # IssueIID is the positive project-local issue number.
    issue_iid: int = _dataclass_field(default=0, metadata={'dex_json_name': 'issueIid'})
    # Labels is the desired complete label set; empty clears all labels.
    labels: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


UpdateIssueLabelsInput.__annotations__['labels'] = tuple[str, ...] | None
UpdateIssueLabelsInput.__dataclass_fields__['labels'].type = tuple[str, ...] | None
setattr(UpdateIssueLabelsInput, '__module__', 'dex_connectors.gitlab.models')


# CreateReleaseInput names a tag and optional source ref for a new release.
@dataclass(frozen=True, slots=True)
class CreateReleaseInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TagName is the Git tag, such as v1.2.0.
    tag_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagName'})
    # Name is the optional displayed title.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Description is optional Markdown release notes.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Ref is a branch, tag, or commit SHA used when TagName does not exist.
    ref: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateReleaseInput, '__module__', 'dex_connectors.gitlab.models')


# Release is the public identity and content of a GitLab project release.
@dataclass(frozen=True, slots=True)
class Release:
    # TagName is the associated Git tag.
    tag_name: str = ''
    # Name is the displayed release title.
    name: str = ''
    # Description is the release notes in Markdown.
    description: str = ''


setattr(Release, '__module__', 'dex_connectors.gitlab.models')


# GetReleaseInput selects a project release by Git tag.
@dataclass(frozen=True, slots=True)
class GetReleaseInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TagName is the associated Git tag.
    tag_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagName'})


setattr(GetReleaseInput, '__module__', 'dex_connectors.gitlab.models')


# ListReleasesInput selects one page of project releases.
@dataclass(frozen=True, slots=True)
class ListReleasesInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Page is one-based; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses GitLab's default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListReleasesInput, '__module__', 'dex_connectors.gitlab.models')


# ReleasesPage contains one page of project releases.
@dataclass(frozen=True, slots=True)
class ReleasesPage:
    # Releases contains the returned releases, possibly empty.
    releases: tuple[Release, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'releases', _replace_nil_slices(self.releases, 1))


ReleasesPage.__annotations__['releases'] = tuple[Release, ...] | None
ReleasesPage.__dataclass_fields__['releases'].type = tuple[Release, ...] | None
setattr(ReleasesPage, '__module__', 'dex_connectors.gitlab.models')


# UpdateReleaseInput replaces selected release fields.
@dataclass(frozen=True, slots=True)
class UpdateReleaseInput:
    # ProjectID is a numeric project ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TagName is the associated Git tag.
    tag_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagName'})
    # Name replaces the title when present.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Description replaces Markdown notes when present, including empty to clear them.
    description: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateReleaseInput, '__module__', 'dex_connectors.gitlab.models')


# DeleteReleaseOutput identifies the deleted release without its former content.
@dataclass(frozen=True, slots=True)
class DeleteReleaseOutput:
    # ProjectID is the project used for the request.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # TagName is the associated Git tag, which remains after deletion.
    tag_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagName'})


setattr(DeleteReleaseOutput, '__module__', 'dex_connectors.gitlab.models')


# ListRepositoryTreeInput selects a project path and page.
@dataclass(frozen=True, slots=True)
class ListRepositoryTreeInput:
    # ProjectID is the numeric ID or namespace path.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Path is an optional repository-relative directory; blank lists the root.
    path: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Ref is an optional branch or tag; blank uses the default branch.
    ref: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Page is one-based; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses GitLab's default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListRepositoryTreeInput, '__module__', 'dex_connectors.gitlab.models')


# RepositoryTreeEntry is a GitLab file or directory reference.
@dataclass(frozen=True, slots=True)
class RepositoryTreeEntry:
    # ID is the Git object SHA.
    id: str = ''
    # Name is the entry's final path component.
    name: str = ''
    # Path is the repository-relative path.
    path: str = ''
    # Type is blob or tree.
    type: str = ''


setattr(RepositoryTreeEntry, '__module__', 'dex_connectors.gitlab.models')


# RepositoryTreePage contains one page of repository entries.
@dataclass(frozen=True, slots=True)
class RepositoryTreePage:
    # Entries contains the returned files and directories.
    entries: tuple[RepositoryTreeEntry, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'entries', _replace_nil_slices(self.entries, 1))


RepositoryTreePage.__annotations__['entries'] = tuple[RepositoryTreeEntry, ...] | None
RepositoryTreePage.__dataclass_fields__['entries'].type = tuple[RepositoryTreeEntry, ...] | None
setattr(RepositoryTreePage, '__module__', 'dex_connectors.gitlab.models')


# ListUserProjectsInput selects a GitLab user and page.
@dataclass(frozen=True, slots=True)
class ListUserProjectsInput:
    # UserID is the user's numeric ID or username.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId'})
    # Page is one-based; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses GitLab's default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListUserProjectsInput, '__module__', 'dex_connectors.gitlab.models')


# UserProjectsPage contains one page of a user's personal projects.
@dataclass(frozen=True, slots=True)
class UserProjectsPage:
    # Projects contains the returned projects.
    projects: tuple[Project, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


UserProjectsPage.__annotations__['projects'] = tuple[Project, ...] | None
UserProjectsPage.__dataclass_fields__['projects'].type = tuple[Project, ...] | None
setattr(UserProjectsPage, '__module__', 'dex_connectors.gitlab.models')
