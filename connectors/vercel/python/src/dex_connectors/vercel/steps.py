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
from ._generated.steps import new_add_project_domain_step as new_add_project_domain_step
from ._generated.steps import new_cancel_deployment_step as new_cancel_deployment_step
from ._generated.steps import new_create_project_step as new_create_project_step
from ._generated.steps import new_delete_deployment_step as new_delete_deployment_step
from ._generated.steps import new_delete_project_step as new_delete_project_step
from ._generated.steps import (
    new_get_deployment_step as new_get_deployment_step,
)
from ._generated.steps import new_get_project_domain_step as new_get_project_domain_step
from ._generated.steps import new_get_project_step as new_get_project_step
from ._generated.steps import (
    new_list_deployments_step as new_list_deployments_step,
)
from ._generated.steps import new_list_project_domains_step as new_list_project_domains_step
from ._generated.steps import new_list_projects_step as new_list_projects_step
from ._generated.steps import new_remove_project_domain_step as new_remove_project_domain_step
from ._generated.steps import new_update_project_domain_step as new_update_project_domain_step
from ._generated.steps import new_update_project_step as new_update_project_step
from ._generated.steps import new_verify_project_domain_step as new_verify_project_domain_step
from .connection import Connection as Connection
from .models import Deployment as Deployment
from .models import DeploymentsPage as DeploymentsPage
from .models import GetDeploymentInput as GetDeploymentInput
from .models import ListDeploymentsInput as ListDeploymentsInput

BranchTarget = TypeVar("BranchTarget")

new_list_deployments_step.__doc__ = (
    "Create the typed deployment page Step; unwired optional outcomes fail the Flow."
)
new_get_deployment_step.__doc__ = (
    "Create the typed deployment lookup Step; unwired optional outcomes fail the Flow."
)
