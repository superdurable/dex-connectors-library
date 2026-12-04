# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable GitLab issue, release, repository, and project Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.gitlab import (
    Connection,
    CreateIssueCommentInput,
    CreateIssueInput,
    CreateReleaseInput,
    DeleteIssueOutput,
    DeleteReleaseOutput,
    EditIssueInput,
    GetIssueInput,
    GetReleaseInput,
    Issue,
    IssueComment,
    ListReleasesInput,
    ListRepositoryTreeInput,
    ListUserProjectsInput,
    Release,
    ReleasesPage,
    RepositoryTreePage,
    UpdateReleaseInput,
    UserProjectsPage,
    new_create_issue_comment_step,
    new_create_issue_step,
    new_create_release_step,
    new_delete_issue_step,
    new_delete_release_step,
    new_edit_issue_step,
    new_get_issue_step,
    new_get_release_step,
    new_list_releases_step,
    new_list_repository_tree_step,
    new_list_user_projects_step,
    new_lock_issue_step,
    new_update_release_step,
)

CONNECTION_NAME = "gitlab"


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the created result."
class _CreateIssueCompleted(dex.Step[MutationResult[Issue]]):
    def get_step_type(self) -> str:
        return "GitLabCreateIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Issue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateIssueFlow(dex.Flow[CreateIssueInput]):
    """Create a project issue with a title and optional description."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateIssueCompleted()
        self._operation = new_create_issue_step(
            step_type="GitLabCreateIssue",
            step_input_type=CreateIssueInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Create a project issue with a title and optional description.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabCreateIssuePython"

    def get_steps(self) -> dex.StepList[CreateIssueInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the created result."
class _CreateIssueCommentCompleted(dex.Step[MutationResult[IssueComment]]):
    def get_step_type(self) -> str:
        return "GitLabCreateIssueCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[IssueComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateIssueCommentFlow(dex.Flow[CreateIssueCommentInput]):
    """Add a comment to a project issue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateIssueCommentCompleted()
        self._operation = new_create_issue_comment_step(
            step_type="GitLabCreateIssueComment",
            step_input_type=CreateIssueCommentInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Add a comment to a project issue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabCreateIssueCommentPython"

    def get_steps(self) -> dex.StepList[CreateIssueCommentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the found result."
class _GetIssueCompleted(dex.Step[QueryResult[Issue]]):
    def get_step_type(self) -> str:
        return "GitLabGetIssueCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Issue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetIssueFlow(dex.Flow[GetIssueInput]):
    """Read one project issue by IID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetIssueCompleted()
        self._operation = new_get_issue_step(
            step_type="GitLabGetIssue",
            step_input_type=GetIssueInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Read one project issue by IID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabGetIssuePython"

    def get_steps(self) -> dex.StepList[GetIssueInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the provider result."
class _EditIssueCompleted(dex.Step[MutationResult[Issue]]):
    def get_step_type(self) -> str:
        return "GitLabEditIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Issue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EditIssueFlow(dex.Flow[EditIssueInput]):
    """Set an issue's title, description, or state to supplied absolute values."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _EditIssueCompleted()
        self._operation = new_edit_issue_step(
            step_type="GitLabEditIssue",
            step_input_type=EditIssueInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Set an issue's title, description, or state to supplied absolute values.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabEditIssuePython"

    def get_steps(self) -> dex.StepList[EditIssueInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the locked result."
class _LockIssueCompleted(dex.Step[MutationResult[Issue]]):
    def get_step_type(self) -> str:
        return "GitLabLockIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Issue]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class LockIssueFlow(dex.Flow[GetIssueInput]):
    """Lock discussion on a project issue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _LockIssueCompleted()
        self._operation = new_lock_issue_step(
            step_type="GitLabLockIssue",
            step_input_type=GetIssueInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Lock discussion on a project issue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            locked=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabLockIssuePython"

    def get_steps(self) -> dex.StepList[GetIssueInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the deleted result."
class _DeleteIssueCompleted(dex.Step[MutationResult[DeleteIssueOutput]]):
    def get_step_type(self) -> str:
        return "GitLabDeleteIssueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteIssueOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteIssueFlow(dex.Flow[GetIssueInput]):
    """Permanently delete a project issue by IID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteIssueCompleted()
        self._operation = new_delete_issue_step(
            step_type="GitLabDeleteIssue",
            step_input_type=GetIssueInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Permanently delete a project issue by IID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabDeleteIssuePython"

    def get_steps(self) -> dex.StepList[GetIssueInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the created result."
class _CreateReleaseCompleted(dex.Step[MutationResult[Release]]):
    def get_step_type(self) -> str:
        return "GitLabCreateReleaseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Release]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateReleaseFlow(dex.Flow[CreateReleaseInput]):
    """Create a release for a Git tag, optionally creating the tag from a ref."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateReleaseCompleted()
        self._operation = new_create_release_step(
            step_type="GitLabCreateRelease",
            step_input_type=CreateReleaseInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Create a release for a Git tag, optionally creating the tag from a ref.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabCreateReleasePython"

    def get_steps(self) -> dex.StepList[CreateReleaseInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the found result."
class _GetReleaseCompleted(dex.Step[QueryResult[Release]]):
    def get_step_type(self) -> str:
        return "GitLabGetReleaseCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Release]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetReleaseFlow(dex.Flow[GetReleaseInput]):
    """Read one project release by tag."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetReleaseCompleted()
        self._operation = new_get_release_step(
            step_type="GitLabGetRelease",
            step_input_type=GetReleaseInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Read one project release by tag.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabGetReleasePython"

    def get_steps(self) -> dex.StepList[GetReleaseInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the listed result."
class _ListReleasesCompleted(dex.Step[QueryResult[ReleasesPage]]):
    def get_step_type(self) -> str:
        return "GitLabListReleasesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ReleasesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListReleasesFlow(dex.Flow[ListReleasesInput]):
    """List one page of project releases."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListReleasesCompleted()
        self._operation = new_list_releases_step(
            step_type="GitLabListReleases",
            step_input_type=ListReleasesInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "List one page of project releases.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabListReleasesPython"

    def get_steps(self) -> dex.StepList[ListReleasesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the provider result."
class _UpdateReleaseCompleted(dex.Step[MutationResult[Release]]):
    def get_step_type(self) -> str:
        return "GitLabUpdateReleaseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Release]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateReleaseFlow(dex.Flow[UpdateReleaseInput]):
    """Replace selected release fields with absolute values."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateReleaseCompleted()
        self._operation = new_update_release_step(
            step_type="GitLabUpdateRelease",
            step_input_type=UpdateReleaseInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Replace selected release fields with absolute values.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabUpdateReleasePython"

    def get_steps(self) -> dex.StepList[UpdateReleaseInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the deleted result."
class _DeleteReleaseCompleted(dex.Step[MutationResult[DeleteReleaseOutput]]):
    def get_step_type(self) -> str:
        return "GitLabDeleteReleaseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteReleaseOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteReleaseFlow(dex.Flow[GetReleaseInput]):
    """Delete a release while keeping its Git tag."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteReleaseCompleted()
        self._operation = new_delete_release_step(
            step_type="GitLabDeleteRelease",
            step_input_type=GetReleaseInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "Delete a release while keeping its Git tag.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabDeleteReleasePython"

    def get_steps(self) -> dex.StepList[GetReleaseInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the listed result."
class _ListRepositoryTreeCompleted(dex.Step[QueryResult[RepositoryTreePage]]):
    def get_step_type(self) -> str:
        return "GitLabListRepositoryTreeCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RepositoryTreePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRepositoryTreeFlow(dex.Flow[ListRepositoryTreeInput]):
    """List files and directories in one project repository path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRepositoryTreeCompleted()
        self._operation = new_list_repository_tree_step(
            step_type="GitLabListRepositoryTree",
            step_input_type=ListRepositoryTreeInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "List files and directories in one project repository path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabListRepositoryTreePython"

    def get_steps(self) -> dex.StepList[ListRepositoryTreeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:gitlab group-label:"GitLab"
# dex:explanation text:"Return the listed result."
class _ListUserProjectsCompleted(dex.Step[QueryResult[UserProjectsPage]]):
    def get_step_type(self) -> str:
        return "GitLabListUserProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserProjectsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUserProjectsFlow(dex.Flow[ListUserProjectsInput]):
    """List one page of a user's personal projects."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUserProjectsCompleted()
        self._operation = new_list_user_projects_step(
            step_type="GitLabListUserProjects",
            step_input_type=ListUserProjectsInput,
            annotations={
                "groupId": "gitlab",
                "groupLabel": "GitLab",
                "explanation": "List one page of a user's personal projects.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GitLabListUserProjectsPython"

    def get_steps(self) -> dex.StepList[ListUserProjectsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
