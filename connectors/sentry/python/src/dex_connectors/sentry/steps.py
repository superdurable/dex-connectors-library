# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Step factories from connector.yaml."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import MutationResult as MutationResult
from dex_connectors.sdk import MutationStep as MutationStep
from dex_connectors.sdk import MutationStepConfig as MutationStepConfig
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import (
    StepInput as StepInput,
)
from ._generated.steps import new_assign_issue_step as new_assign_issue_step
from ._generated.steps import new_create_organization_step as new_create_organization_step
from ._generated.steps import new_create_project_step as new_create_project_step
from ._generated.steps import new_create_release_step as new_create_release_step
from ._generated.steps import new_create_team_step as new_create_team_step
from ._generated.steps import new_delete_issue_step as new_delete_issue_step
from ._generated.steps import new_delete_project_step as new_delete_project_step
from ._generated.steps import new_delete_release_step as new_delete_release_step
from ._generated.steps import new_delete_team_step as new_delete_team_step
from ._generated.steps import new_get_issue_event_step as new_get_issue_event_step
from ._generated.steps import (
    new_get_issue_step as new_get_issue_step,
)
from ._generated.steps import new_get_organization_step as new_get_organization_step
from ._generated.steps import new_get_project_event_step as new_get_project_event_step
from ._generated.steps import new_get_project_step as new_get_project_step
from ._generated.steps import new_get_release_step as new_get_release_step
from ._generated.steps import new_get_team_step as new_get_team_step
from ._generated.steps import new_list_issue_events_step as new_list_issue_events_step
from ._generated.steps import (
    new_list_issues_step as new_list_issues_step,
)
from ._generated.steps import new_list_organizations_step as new_list_organizations_step
from ._generated.steps import new_list_project_events_step as new_list_project_events_step
from ._generated.steps import new_list_projects_step as new_list_projects_step
from ._generated.steps import new_list_releases_step as new_list_releases_step
from ._generated.steps import new_list_teams_step as new_list_teams_step
from ._generated.steps import new_rename_project_step as new_rename_project_step
from ._generated.steps import (
    new_update_issue_status_step as new_update_issue_status_step,
)
from ._generated.steps import new_update_issue_step as new_update_issue_step
from ._generated.steps import new_update_organization_step as new_update_organization_step
from ._generated.steps import new_update_project_step as new_update_project_step
from ._generated.steps import new_update_release_step as new_update_release_step
from ._generated.steps import new_update_team_step as new_update_team_step
from .connection import Connection as Connection
from .models import GetIssueInput as GetIssueInput
from .models import Issue as Issue
from .models import IssuePage as IssuePage
from .models import ListIssuesInput as ListIssuesInput
from .models import UpdateIssueStatusInput as UpdateIssueStatusInput

BranchTarget = TypeVar("BranchTarget")

new_list_issues_step.__doc__ = "Create the typed issue search Step; unwired optional outcomes fail the Flow."
new_get_issue_step.__doc__ = "Create the typed issue lookup Step; unwired optional outcomes fail the Flow."
new_update_issue_status_step.__doc__ = (
    "Create the typed issue status update Step; unwired optional outcomes fail the Flow."
)
