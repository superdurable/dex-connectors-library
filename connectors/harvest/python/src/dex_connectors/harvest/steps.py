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
from ._generated.steps import new_create_client_step as new_create_client_step
from ._generated.steps import new_create_contact_step as new_create_contact_step
from ._generated.steps import new_create_estimate_step as new_create_estimate_step
from ._generated.steps import new_create_expense_step as new_create_expense_step
from ._generated.steps import new_create_invoice_step as new_create_invoice_step
from ._generated.steps import new_create_project_step as new_create_project_step
from ._generated.steps import new_create_task_step as new_create_task_step
from ._generated.steps import new_create_time_entry_by_duration_step as new_create_time_entry_by_duration_step
from ._generated.steps import (
    new_create_time_entry_by_start_end_step as new_create_time_entry_by_start_end_step,
)
from ._generated.steps import new_create_user_step as new_create_user_step
from ._generated.steps import new_delete_client_step as new_delete_client_step
from ._generated.steps import new_delete_contact_step as new_delete_contact_step
from ._generated.steps import new_delete_estimate_step as new_delete_estimate_step
from ._generated.steps import new_delete_expense_step as new_delete_expense_step
from ._generated.steps import new_delete_invoice_step as new_delete_invoice_step
from ._generated.steps import new_delete_project_step as new_delete_project_step
from ._generated.steps import new_delete_task_step as new_delete_task_step
from ._generated.steps import (
    new_delete_time_entry_external_reference_step as new_delete_time_entry_external_reference_step,
)
from ._generated.steps import new_delete_time_entry_step as new_delete_time_entry_step
from ._generated.steps import new_delete_user_step as new_delete_user_step
from ._generated.steps import new_get_client_step as new_get_client_step
from ._generated.steps import new_get_company_step as new_get_company_step
from ._generated.steps import new_get_contact_step as new_get_contact_step
from ._generated.steps import new_get_current_user_step as new_get_current_user_step
from ._generated.steps import new_get_estimate_step as new_get_estimate_step
from ._generated.steps import new_get_expense_step as new_get_expense_step
from ._generated.steps import new_get_invoice_step as new_get_invoice_step
from ._generated.steps import new_get_project_step as new_get_project_step
from ._generated.steps import new_get_task_step as new_get_task_step
from ._generated.steps import new_get_time_entry_step as new_get_time_entry_step
from ._generated.steps import new_get_user_step as new_get_user_step
from ._generated.steps import new_list_clients_step as new_list_clients_step
from ._generated.steps import new_list_contacts_step as new_list_contacts_step
from ._generated.steps import new_list_estimates_step as new_list_estimates_step
from ._generated.steps import new_list_expenses_step as new_list_expenses_step
from ._generated.steps import new_list_invoices_step as new_list_invoices_step
from ._generated.steps import (
    new_list_projects_step as new_list_projects_step,
)
from ._generated.steps import new_list_tasks_step as new_list_tasks_step
from ._generated.steps import (
    new_list_time_entries_step as new_list_time_entries_step,
)
from ._generated.steps import new_list_users_step as new_list_users_step
from ._generated.steps import new_stop_time_entry_step as new_stop_time_entry_step
from ._generated.steps import new_update_client_step as new_update_client_step
from ._generated.steps import new_update_company_step as new_update_company_step
from ._generated.steps import new_update_contact_step as new_update_contact_step
from ._generated.steps import new_update_estimate_step as new_update_estimate_step
from ._generated.steps import new_update_expense_step as new_update_expense_step
from ._generated.steps import new_update_invoice_step as new_update_invoice_step
from ._generated.steps import new_update_project_step as new_update_project_step
from ._generated.steps import new_update_task_step as new_update_task_step
from ._generated.steps import new_update_time_entry_step as new_update_time_entry_step
from ._generated.steps import new_update_user_step as new_update_user_step
from .connection import Connection as Connection
from .models import ListProjectsInput as ListProjectsInput
from .models import ListTimeEntriesInput as ListTimeEntriesInput
from .models import ProjectPage as ProjectPage
from .models import TimeEntryPage as TimeEntryPage

BranchTarget = TypeVar("BranchTarget")

new_list_projects_step.__doc__ = (
    "Create the typed project page Step; unwired optional outcomes fail the Flow."
)
new_list_time_entries_step.__doc__ = (
    "Create the typed time entry page Step; unwired optional outcomes fail the Flow."
)
