# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Step factories from connector.yaml."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import (
    StepInput as StepInput,
)
from ._generated.steps import new_create_branch_step as new_create_branch_step
from ._generated.steps import new_create_pull_request_comment_step as new_create_pull_request_comment_step
from ._generated.steps import new_create_pull_request_step as new_create_pull_request_step
from ._generated.steps import new_create_repository_step as new_create_repository_step
from ._generated.steps import new_decline_pull_request_step as new_decline_pull_request_step
from ._generated.steps import new_delete_branch_step as new_delete_branch_step
from ._generated.steps import new_delete_pull_request_comment_step as new_delete_pull_request_comment_step
from ._generated.steps import new_delete_repository_step as new_delete_repository_step
from ._generated.steps import new_get_branch_step as new_get_branch_step
from ._generated.steps import new_get_pull_request_comment_step as new_get_pull_request_comment_step
from ._generated.steps import new_get_pull_request_step as new_get_pull_request_step
from ._generated.steps import new_get_repository_step as new_get_repository_step
from ._generated.steps import new_list_branches_step as new_list_branches_step
from ._generated.steps import new_list_pull_request_comments_step as new_list_pull_request_comments_step
from ._generated.steps import (
    new_list_pull_requests_step as new_list_pull_requests_step,
)
from ._generated.steps import (
    new_list_repositories_step as new_list_repositories_step,
)
from ._generated.steps import new_merge_pull_request_step as new_merge_pull_request_step
from ._generated.steps import new_resolve_pull_request_comment_step as new_resolve_pull_request_comment_step
from ._generated.steps import (
    new_unresolve_pull_request_comment_step as new_unresolve_pull_request_comment_step,
)
from ._generated.steps import new_update_pull_request_comment_step as new_update_pull_request_comment_step
from ._generated.steps import new_update_pull_request_title_step as new_update_pull_request_title_step
from ._generated.steps import new_update_repository_step as new_update_repository_step
from .connection import Connection as Connection
from .models import ListPullRequestsInput as ListPullRequestsInput
from .models import ListRepositoriesInput as ListRepositoriesInput
from .models import PullRequestPage as PullRequestPage
from .models import RepositoryPage as RepositoryPage

BranchTarget = TypeVar("BranchTarget")

new_list_repositories_step.__doc__ = (
    "Create the typed repository page Step; unwired optional outcomes fail the Flow."
)
new_list_pull_requests_step.__doc__ = (
    "Create the typed pull request page Step; unwired optional outcomes fail the Flow."
)
