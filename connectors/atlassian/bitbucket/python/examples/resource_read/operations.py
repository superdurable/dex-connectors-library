# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Bitbucket management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.atlassian_bitbucket import (
    Branch,
    BranchPage,
    BranchRefInput,
    Connection,
    CreateBranchInput,
    CreatePullRequestCommentInput,
    CreatePullRequestInput,
    CreateRepositoryInput,
    DeletedBranch,
    DeletedPullRequestComment,
    DeletedRepository,
    DeleteRepositoryInput,
    GetPullRequestInput,
    GetRepositoryInput,
    ListBranchesInput,
    PullRequest,
    PullRequestActionInput,
    PullRequestComment,
    PullRequestCommentIDInput,
    PullRequestCommentPage,
    Repository,
    UpdatePullRequestCommentInput,
    UpdatePullRequestTitleInput,
    UpdateRepositoryInput,
    new_create_branch_step,
    new_create_pull_request_comment_step,
    new_create_pull_request_step,
    new_create_repository_step,
    new_decline_pull_request_step,
    new_delete_branch_step,
    new_delete_pull_request_comment_step,
    new_delete_repository_step,
    new_get_branch_step,
    new_get_pull_request_comment_step,
    new_get_pull_request_step,
    new_get_repository_step,
    new_list_branches_step,
    new_list_pull_request_comments_step,
    new_merge_pull_request_step,
    new_resolve_pull_request_comment_step,
    new_unresolve_pull_request_comment_step,
    new_update_pull_request_comment_step,
    new_update_pull_request_title_step,
    new_update_repository_step,
)

CONNECTION_NAME = "bitbucket"


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the listed result."
class _ListBranchesCompleted(dex.Step[QueryResult[BranchPage]]):
    def get_step_type(self) -> str:
        return "BitbucketListBranchesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BranchPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBranchesFlow(dex.Flow[ListBranchesInput]):
    """List Branches in a Bitbucket repository."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListBranchesCompleted()
        self._operation = new_list_branches_step(
            step_type="BitbucketListBranches",
            step_input_type=ListBranchesInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "List Branches in a Bitbucket repository.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketListBranchesPython"

    def get_steps(self) -> dex.StepList[ListBranchesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the found result."
class _GetBranchCompleted(dex.Step[QueryResult[Branch]]):
    def get_step_type(self) -> str:
        return "BitbucketGetBranchCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Branch]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetBranchFlow(dex.Flow[BranchRefInput]):
    """Get Branch in a Bitbucket repository."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetBranchCompleted()
        self._operation = new_get_branch_step(
            step_type="BitbucketGetBranch",
            step_input_type=BranchRefInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Get Branch in a Bitbucket repository.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketGetBranchPython"

    def get_steps(self) -> dex.StepList[BranchRefInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the created result."
class _CreateBranchCompleted(dex.Step[MutationResult[Branch]]):
    def get_step_type(self) -> str:
        return "BitbucketCreateBranchCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Branch]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateBranchFlow(dex.Flow[CreateBranchInput]):
    """Create Branch in a Bitbucket repository."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateBranchCompleted()
        self._operation = new_create_branch_step(
            step_type="BitbucketCreateBranch",
            step_input_type=CreateBranchInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Create Branch in a Bitbucket repository.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketCreateBranchPython"

    def get_steps(self) -> dex.StepList[CreateBranchInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the deleted result."
class _DeleteBranchCompleted(dex.Step[MutationResult[DeletedBranch]]):
    def get_step_type(self) -> str:
        return "BitbucketDeleteBranchCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedBranch]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteBranchFlow(dex.Flow[BranchRefInput]):
    """Delete Branch in a Bitbucket repository."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteBranchCompleted()
        self._operation = new_delete_branch_step(
            step_type="BitbucketDeleteBranch",
            step_input_type=BranchRefInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Delete Branch in a Bitbucket repository.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketDeleteBranchPython"

    def get_steps(self) -> dex.StepList[BranchRefInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the listed result."
class _ListPullRequestCommentsCompleted(dex.Step[QueryResult[PullRequestCommentPage]]):
    def get_step_type(self) -> str:
        return "BitbucketListPullRequestCommentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PullRequestCommentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPullRequestCommentsFlow(dex.Flow[PullRequestActionInput]):
    """List comments on a pull request."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPullRequestCommentsCompleted()
        self._operation = new_list_pull_request_comments_step(
            step_type="BitbucketListPullRequestComments",
            step_input_type=PullRequestActionInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "List comments on a pull request.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketListPullRequestCommentsPython"

    def get_steps(self) -> dex.StepList[PullRequestActionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the found result."
class _GetPullRequestCommentCompleted(dex.Step[QueryResult[PullRequestComment]]):
    def get_step_type(self) -> str:
        return "BitbucketGetPullRequestCommentCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PullRequestComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPullRequestCommentFlow(dex.Flow[PullRequestCommentIDInput]):
    """Read one pull request comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPullRequestCommentCompleted()
        self._operation = new_get_pull_request_comment_step(
            step_type="BitbucketGetPullRequestComment",
            step_input_type=PullRequestCommentIDInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Read one pull request comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketGetPullRequestCommentPython"

    def get_steps(self) -> dex.StepList[PullRequestCommentIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the created result."
class _CreatePullRequestCommentCompleted(dex.Step[MutationResult[PullRequestComment]]):
    def get_step_type(self) -> str:
        return "BitbucketCreatePullRequestCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequestComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePullRequestCommentFlow(dex.Flow[CreatePullRequestCommentInput]):
    """Create a pull request comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePullRequestCommentCompleted()
        self._operation = new_create_pull_request_comment_step(
            step_type="BitbucketCreatePullRequestComment",
            step_input_type=CreatePullRequestCommentInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Create a pull request comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketCreatePullRequestCommentPython"

    def get_steps(self) -> dex.StepList[CreatePullRequestCommentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the updated result."
class _UpdatePullRequestCommentCompleted(dex.Step[MutationResult[PullRequestComment]]):
    def get_step_type(self) -> str:
        return "BitbucketUpdatePullRequestCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequestComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePullRequestCommentFlow(dex.Flow[UpdatePullRequestCommentInput]):
    """Replace pull request comment text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePullRequestCommentCompleted()
        self._operation = new_update_pull_request_comment_step(
            step_type="BitbucketUpdatePullRequestComment",
            step_input_type=UpdatePullRequestCommentInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Replace pull request comment text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketUpdatePullRequestCommentPython"

    def get_steps(self) -> dex.StepList[UpdatePullRequestCommentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the deleted result."
class _DeletePullRequestCommentCompleted(dex.Step[MutationResult[DeletedPullRequestComment]]):
    def get_step_type(self) -> str:
        return "BitbucketDeletePullRequestCommentCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DeletedPullRequestComment]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePullRequestCommentFlow(dex.Flow[PullRequestCommentIDInput]):
    """Delete a pull request comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePullRequestCommentCompleted()
        self._operation = new_delete_pull_request_comment_step(
            step_type="BitbucketDeletePullRequestComment",
            step_input_type=PullRequestCommentIDInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Delete a pull request comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketDeletePullRequestCommentPython"

    def get_steps(self) -> dex.StepList[PullRequestCommentIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the resolved result."
class _ResolvePullRequestCommentCompleted(dex.Step[MutationResult[PullRequestComment]]):
    def get_step_type(self) -> str:
        return "BitbucketResolvePullRequestCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequestComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ResolvePullRequestCommentFlow(dex.Flow[PullRequestCommentIDInput]):
    """Resolve a pull request comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ResolvePullRequestCommentCompleted()
        self._operation = new_resolve_pull_request_comment_step(
            step_type="BitbucketResolvePullRequestComment",
            step_input_type=PullRequestCommentIDInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Resolve a pull request comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            resolved=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketResolvePullRequestCommentPython"

    def get_steps(self) -> dex.StepList[PullRequestCommentIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the unresolved result."
class _UnresolvePullRequestCommentCompleted(dex.Step[MutationResult[PullRequestComment]]):
    def get_step_type(self) -> str:
        return "BitbucketUnresolvePullRequestCommentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequestComment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnresolvePullRequestCommentFlow(dex.Flow[PullRequestCommentIDInput]):
    """Reopen a resolved pull request comment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnresolvePullRequestCommentCompleted()
        self._operation = new_unresolve_pull_request_comment_step(
            step_type="BitbucketUnresolvePullRequestComment",
            step_input_type=PullRequestCommentIDInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Reopen a resolved pull request comment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unresolved=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketUnresolvePullRequestCommentPython"

    def get_steps(self) -> dex.StepList[PullRequestCommentIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the created result."
class _CreatePullRequestCompleted(dex.Step[MutationResult[PullRequest]]):
    def get_step_type(self) -> str:
        return "BitbucketCreatePullRequestCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequest]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePullRequestFlow(dex.Flow[CreatePullRequestInput]):
    """Create a pull request between two branches of one repository."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePullRequestCompleted()
        self._operation = new_create_pull_request_step(
            step_type="BitbucketCreatePullRequest",
            step_input_type=CreatePullRequestInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Create a pull request between two branches of one repository.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketCreatePullRequestPython"

    def get_steps(self) -> dex.StepList[CreatePullRequestInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the merged result."
class _MergePullRequestCompleted(dex.Step[MutationResult[PullRequest]]):
    def get_step_type(self) -> str:
        return "BitbucketMergePullRequestCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequest]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MergePullRequestFlow(dex.Flow[PullRequestActionInput]):
    """Merge an open pull request into its destination branch."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _MergePullRequestCompleted()
        self._operation = new_merge_pull_request_step(
            step_type="BitbucketMergePullRequest",
            step_input_type=PullRequestActionInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Merge an open pull request into its destination branch.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            merged=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketMergePullRequestPython"

    def get_steps(self) -> dex.StepList[PullRequestActionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the declined result."
class _DeclinePullRequestCompleted(dex.Step[MutationResult[PullRequest]]):
    def get_step_type(self) -> str:
        return "BitbucketDeclinePullRequestCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequest]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeclinePullRequestFlow(dex.Flow[PullRequestActionInput]):
    """Decline an open pull request."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeclinePullRequestCompleted()
        self._operation = new_decline_pull_request_step(
            step_type="BitbucketDeclinePullRequest",
            step_input_type=PullRequestActionInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Decline an open pull request.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            declined=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketDeclinePullRequestPython"

    def get_steps(self) -> dex.StepList[PullRequestActionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the created result."
class _CreateRepositoryCompleted(dex.Step[MutationResult[Repository]]):
    def get_step_type(self) -> str:
        return "BitbucketCreateRepositoryCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Repository]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateRepositoryFlow(dex.Flow[CreateRepositoryInput]):
    """Create a private Bitbucket repository under a workspace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateRepositoryCompleted()
        self._operation = new_create_repository_step(
            step_type="BitbucketCreateRepository",
            step_input_type=CreateRepositoryInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Create a private Bitbucket repository under a workspace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketCreateRepositoryPython"

    def get_steps(self) -> dex.StepList[CreateRepositoryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the updated result."
class _UpdateRepositoryCompleted(dex.Step[MutationResult[Repository]]):
    def get_step_type(self) -> str:
        return "BitbucketUpdateRepositoryCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Repository]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateRepositoryFlow(dex.Flow[UpdateRepositoryInput]):
    """Replace a repository's name and visibility."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateRepositoryCompleted()
        self._operation = new_update_repository_step(
            step_type="BitbucketUpdateRepository",
            step_input_type=UpdateRepositoryInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Replace a repository's name and visibility.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketUpdateRepositoryPython"

    def get_steps(self) -> dex.StepList[UpdateRepositoryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the deleted result."
class _DeleteRepositoryCompleted(dex.Step[MutationResult[DeletedRepository]]):
    def get_step_type(self) -> str:
        return "BitbucketDeleteRepositoryCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedRepository]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteRepositoryFlow(dex.Flow[DeleteRepositoryInput]):
    """Delete a repository by workspace and slug."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteRepositoryCompleted()
        self._operation = new_delete_repository_step(
            step_type="BitbucketDeleteRepository",
            step_input_type=DeleteRepositoryInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Delete a repository by workspace and slug.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketDeleteRepositoryPython"

    def get_steps(self) -> dex.StepList[DeleteRepositoryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the found result."
class _GetRepositoryCompleted(dex.Step[QueryResult[Repository]]):
    def get_step_type(self) -> str:
        return "BitbucketGetRepositoryCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Repository]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRepositoryFlow(dex.Flow[GetRepositoryInput]):
    """Read one repository by workspace and repository slug."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRepositoryCompleted()
        self._operation = new_get_repository_step(
            step_type="BitbucketGetRepository",
            step_input_type=GetRepositoryInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Read one repository by workspace and repository slug.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketGetRepositoryPython"

    def get_steps(self) -> dex.StepList[GetRepositoryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the found result."
class _GetPullRequestCompleted(dex.Step[QueryResult[PullRequest]]):
    def get_step_type(self) -> str:
        return "BitbucketGetPullRequestCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PullRequest]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPullRequestFlow(dex.Flow[GetPullRequestInput]):
    """Read one pull request by workspace, repository, and numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPullRequestCompleted()
        self._operation = new_get_pull_request_step(
            step_type="BitbucketGetPullRequest",
            step_input_type=GetPullRequestInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Read one pull request by workspace, repository, and numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketGetPullRequestPython"

    def get_steps(self) -> dex.StepList[GetPullRequestInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:bitbucket group-label:"Bitbucket"
# dex:explanation text:"Return the updated result."
class _UpdatePullRequestTitleCompleted(dex.Step[MutationResult[PullRequest]]):
    def get_step_type(self) -> str:
        return "BitbucketUpdatePullRequestTitleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PullRequest]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePullRequestTitleFlow(dex.Flow[UpdatePullRequestTitleInput]):
    """Replace one pull request title with an absolute value."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePullRequestTitleCompleted()
        self._operation = new_update_pull_request_title_step(
            step_type="BitbucketUpdatePullRequestTitle",
            step_input_type=UpdatePullRequestTitleInput,
            annotations={
                "groupId": "bitbucket",
                "groupLabel": "Bitbucket",
                "explanation": "Replace one pull request title with an absolute value.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BitbucketUpdatePullRequestTitlePython"

    def get_steps(self) -> dex.StepList[UpdatePullRequestTitleInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
