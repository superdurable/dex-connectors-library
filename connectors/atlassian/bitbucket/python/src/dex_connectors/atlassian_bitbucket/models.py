# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import Branch as Branch
from ._generated.models import BranchPage as BranchPage
from ._generated.models import BranchRefInput as BranchRefInput
from ._generated.models import BranchTarget as BranchTarget
from ._generated.models import CreateBranchInput as CreateBranchInput
from ._generated.models import CreatePullRequestCommentInput as CreatePullRequestCommentInput
from ._generated.models import CreatePullRequestInput as CreatePullRequestInput
from ._generated.models import CreateRepositoryInput as CreateRepositoryInput
from ._generated.models import DeletedBranch as DeletedBranch
from ._generated.models import DeletedPullRequestComment as DeletedPullRequestComment
from ._generated.models import DeletedRepository as DeletedRepository
from ._generated.models import DeleteRepositoryInput as DeleteRepositoryInput
from ._generated.models import GetPullRequestInput as GetPullRequestInput
from ._generated.models import GetRepositoryInput as GetRepositoryInput
from ._generated.models import ListBranchesInput as ListBranchesInput
from ._generated.models import (
    ListPullRequestsInput as ListPullRequestsInput,
)
from ._generated.models import (
    ListRepositoriesInput as ListRepositoriesInput,
)
from ._generated.models import (
    PullRequest as PullRequest,
)
from ._generated.models import PullRequestActionInput as PullRequestActionInput
from ._generated.models import PullRequestComment as PullRequestComment
from ._generated.models import PullRequestCommentContent as PullRequestCommentContent
from ._generated.models import PullRequestCommentIDInput as PullRequestCommentIDInput
from ._generated.models import PullRequestCommentPage as PullRequestCommentPage
from ._generated.models import PullRequestCommentResolution as PullRequestCommentResolution
from ._generated.models import PullRequestPage as PullRequestPage
from ._generated.models import (
    Repository as Repository,
)
from ._generated.models import RepositoryEvent as RepositoryEvent
from ._generated.models import (
    RepositoryEventReceivedTriggerConfiguration as RepositoryEventReceivedTriggerConfiguration,
)
from ._generated.models import RepositoryPage as RepositoryPage
from ._generated.models import RepositoryPushChange as RepositoryPushChange
from ._generated.models import UpdatePullRequestCommentInput as UpdatePullRequestCommentInput
from ._generated.models import UpdatePullRequestTitleInput as UpdatePullRequestTitleInput
from ._generated.models import UpdateRepositoryInput as UpdateRepositoryInput

RepositoryPage.__doc__ = "First page of repositories; next is Bitbucket's next-page URL or blank."
PullRequestPage.__doc__ = "First page of pull requests; next is Bitbucket's next-page URL or blank."

ListRepositoriesInput.__doc__ = "Bitbucket workspace slug or UUID."
Repository.__doc__ = "Repository UUID, name, workspace-qualified full name, and privacy flag."
ListPullRequestsInput.__doc__ = "Bitbucket workspace and repository slug."
PullRequest.__doc__ = "Pull request number, title, and state such as OPEN."
