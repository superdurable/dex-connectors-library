# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Failure as Failure
from dex_connectors.sdk import FailureKind as FailureKind
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import create_client_created as create_client_created
from .._generated.mock import create_client_default_answer as create_client_default_answer
from .._generated.mock import create_client_defect as create_client_defect
from .._generated.mock import create_client_provider_rejected as create_client_provider_rejected
from .._generated.mock import create_client_retry as create_client_retry
from .._generated.mock import create_client_uncertain as create_client_uncertain
from .._generated.mock import create_contact_created as create_contact_created
from .._generated.mock import create_contact_default_answer as create_contact_default_answer
from .._generated.mock import create_contact_defect as create_contact_defect
from .._generated.mock import create_contact_provider_rejected as create_contact_provider_rejected
from .._generated.mock import create_contact_retry as create_contact_retry
from .._generated.mock import create_contact_uncertain as create_contact_uncertain
from .._generated.mock import create_estimate_created as create_estimate_created
from .._generated.mock import create_estimate_default_answer as create_estimate_default_answer
from .._generated.mock import create_estimate_defect as create_estimate_defect
from .._generated.mock import create_estimate_provider_rejected as create_estimate_provider_rejected
from .._generated.mock import create_estimate_retry as create_estimate_retry
from .._generated.mock import create_estimate_uncertain as create_estimate_uncertain
from .._generated.mock import create_expense_created as create_expense_created
from .._generated.mock import create_expense_default_answer as create_expense_default_answer
from .._generated.mock import create_expense_defect as create_expense_defect
from .._generated.mock import create_expense_provider_rejected as create_expense_provider_rejected
from .._generated.mock import create_expense_retry as create_expense_retry
from .._generated.mock import create_expense_uncertain as create_expense_uncertain
from .._generated.mock import create_invoice_created as create_invoice_created
from .._generated.mock import create_invoice_default_answer as create_invoice_default_answer
from .._generated.mock import create_invoice_defect as create_invoice_defect
from .._generated.mock import create_invoice_provider_rejected as create_invoice_provider_rejected
from .._generated.mock import create_invoice_retry as create_invoice_retry
from .._generated.mock import create_invoice_uncertain as create_invoice_uncertain
from .._generated.mock import create_project_created as create_project_created
from .._generated.mock import create_project_default_answer as create_project_default_answer
from .._generated.mock import create_project_defect as create_project_defect
from .._generated.mock import create_project_provider_rejected as create_project_provider_rejected
from .._generated.mock import create_project_retry as create_project_retry
from .._generated.mock import create_project_uncertain as create_project_uncertain
from .._generated.mock import create_task_created as create_task_created
from .._generated.mock import create_task_default_answer as create_task_default_answer
from .._generated.mock import create_task_defect as create_task_defect
from .._generated.mock import create_task_provider_rejected as create_task_provider_rejected
from .._generated.mock import create_task_retry as create_task_retry
from .._generated.mock import create_task_uncertain as create_task_uncertain
from .._generated.mock import create_time_entry_by_duration_created as create_time_entry_by_duration_created
from .._generated.mock import (
    create_time_entry_by_duration_default_answer as create_time_entry_by_duration_default_answer,
)
from .._generated.mock import create_time_entry_by_duration_defect as create_time_entry_by_duration_defect
from .._generated.mock import (
    create_time_entry_by_duration_provider_rejected as create_time_entry_by_duration_provider_rejected,
)
from .._generated.mock import create_time_entry_by_duration_retry as create_time_entry_by_duration_retry
from .._generated.mock import (
    create_time_entry_by_duration_uncertain as create_time_entry_by_duration_uncertain,
)
from .._generated.mock import create_time_entry_by_start_end_created as create_time_entry_by_start_end_created
from .._generated.mock import (
    create_time_entry_by_start_end_default_answer as create_time_entry_by_start_end_default_answer,
)
from .._generated.mock import create_time_entry_by_start_end_defect as create_time_entry_by_start_end_defect
from .._generated.mock import (
    create_time_entry_by_start_end_provider_rejected as create_time_entry_by_start_end_provider_rejected,
)
from .._generated.mock import create_time_entry_by_start_end_retry as create_time_entry_by_start_end_retry
from .._generated.mock import (
    create_time_entry_by_start_end_uncertain as create_time_entry_by_start_end_uncertain,
)
from .._generated.mock import create_user_created as create_user_created
from .._generated.mock import create_user_default_answer as create_user_default_answer
from .._generated.mock import create_user_defect as create_user_defect
from .._generated.mock import create_user_provider_rejected as create_user_provider_rejected
from .._generated.mock import create_user_retry as create_user_retry
from .._generated.mock import create_user_uncertain as create_user_uncertain
from .._generated.mock import delete_client_default_answer as delete_client_default_answer
from .._generated.mock import delete_client_defect as delete_client_defect
from .._generated.mock import delete_client_deleted as delete_client_deleted
from .._generated.mock import delete_client_not_found as delete_client_not_found
from .._generated.mock import delete_client_provider_rejected as delete_client_provider_rejected
from .._generated.mock import delete_client_retry as delete_client_retry
from .._generated.mock import delete_contact_default_answer as delete_contact_default_answer
from .._generated.mock import delete_contact_defect as delete_contact_defect
from .._generated.mock import delete_contact_deleted as delete_contact_deleted
from .._generated.mock import delete_contact_not_found as delete_contact_not_found
from .._generated.mock import delete_contact_provider_rejected as delete_contact_provider_rejected
from .._generated.mock import delete_contact_retry as delete_contact_retry
from .._generated.mock import delete_estimate_default_answer as delete_estimate_default_answer
from .._generated.mock import delete_estimate_defect as delete_estimate_defect
from .._generated.mock import delete_estimate_deleted as delete_estimate_deleted
from .._generated.mock import delete_estimate_not_found as delete_estimate_not_found
from .._generated.mock import delete_estimate_provider_rejected as delete_estimate_provider_rejected
from .._generated.mock import delete_estimate_retry as delete_estimate_retry
from .._generated.mock import delete_expense_default_answer as delete_expense_default_answer
from .._generated.mock import delete_expense_defect as delete_expense_defect
from .._generated.mock import delete_expense_deleted as delete_expense_deleted
from .._generated.mock import delete_expense_not_found as delete_expense_not_found
from .._generated.mock import delete_expense_provider_rejected as delete_expense_provider_rejected
from .._generated.mock import delete_expense_retry as delete_expense_retry
from .._generated.mock import delete_invoice_default_answer as delete_invoice_default_answer
from .._generated.mock import delete_invoice_defect as delete_invoice_defect
from .._generated.mock import delete_invoice_deleted as delete_invoice_deleted
from .._generated.mock import delete_invoice_not_found as delete_invoice_not_found
from .._generated.mock import delete_invoice_provider_rejected as delete_invoice_provider_rejected
from .._generated.mock import delete_invoice_retry as delete_invoice_retry
from .._generated.mock import delete_project_default_answer as delete_project_default_answer
from .._generated.mock import delete_project_defect as delete_project_defect
from .._generated.mock import delete_project_deleted as delete_project_deleted
from .._generated.mock import delete_project_not_found as delete_project_not_found
from .._generated.mock import delete_project_provider_rejected as delete_project_provider_rejected
from .._generated.mock import delete_project_retry as delete_project_retry
from .._generated.mock import delete_task_default_answer as delete_task_default_answer
from .._generated.mock import delete_task_defect as delete_task_defect
from .._generated.mock import delete_task_deleted as delete_task_deleted
from .._generated.mock import delete_task_not_found as delete_task_not_found
from .._generated.mock import delete_task_provider_rejected as delete_task_provider_rejected
from .._generated.mock import delete_task_retry as delete_task_retry
from .._generated.mock import delete_time_entry_default_answer as delete_time_entry_default_answer
from .._generated.mock import delete_time_entry_defect as delete_time_entry_defect
from .._generated.mock import delete_time_entry_deleted as delete_time_entry_deleted
from .._generated.mock import (
    delete_time_entry_external_reference_default_answer,
    delete_time_entry_external_reference_provider_rejected,
)
from .._generated.mock import (
    delete_time_entry_external_reference_defect as delete_time_entry_external_reference_defect,
)
from .._generated.mock import (
    delete_time_entry_external_reference_deleted as delete_time_entry_external_reference_deleted,
)
from .._generated.mock import (
    delete_time_entry_external_reference_not_found as delete_time_entry_external_reference_not_found,
)
from .._generated.mock import (
    delete_time_entry_external_reference_retry as delete_time_entry_external_reference_retry,
)
from .._generated.mock import delete_time_entry_not_found as delete_time_entry_not_found
from .._generated.mock import delete_time_entry_provider_rejected as delete_time_entry_provider_rejected
from .._generated.mock import delete_time_entry_retry as delete_time_entry_retry
from .._generated.mock import delete_user_default_answer as delete_user_default_answer
from .._generated.mock import delete_user_defect as delete_user_defect
from .._generated.mock import delete_user_deleted as delete_user_deleted
from .._generated.mock import delete_user_not_found as delete_user_not_found
from .._generated.mock import delete_user_provider_rejected as delete_user_provider_rejected
from .._generated.mock import delete_user_retry as delete_user_retry
from .._generated.mock import get_client_default_answer as get_client_default_answer
from .._generated.mock import get_client_defect as get_client_defect
from .._generated.mock import get_client_found as get_client_found
from .._generated.mock import get_client_invalid_response as get_client_invalid_response
from .._generated.mock import get_client_not_found as get_client_not_found
from .._generated.mock import get_client_provider_rejected as get_client_provider_rejected
from .._generated.mock import get_client_retry as get_client_retry
from .._generated.mock import get_company_default_answer as get_company_default_answer
from .._generated.mock import get_company_defect as get_company_defect
from .._generated.mock import get_company_found as get_company_found
from .._generated.mock import get_company_invalid_response as get_company_invalid_response
from .._generated.mock import get_company_provider_rejected as get_company_provider_rejected
from .._generated.mock import get_company_retry as get_company_retry
from .._generated.mock import get_contact_default_answer as get_contact_default_answer
from .._generated.mock import get_contact_defect as get_contact_defect
from .._generated.mock import get_contact_found as get_contact_found
from .._generated.mock import get_contact_invalid_response as get_contact_invalid_response
from .._generated.mock import get_contact_not_found as get_contact_not_found
from .._generated.mock import get_contact_provider_rejected as get_contact_provider_rejected
from .._generated.mock import get_contact_retry as get_contact_retry
from .._generated.mock import get_current_user_default_answer as get_current_user_default_answer
from .._generated.mock import get_current_user_defect as get_current_user_defect
from .._generated.mock import get_current_user_found as get_current_user_found
from .._generated.mock import get_current_user_invalid_response as get_current_user_invalid_response
from .._generated.mock import get_current_user_provider_rejected as get_current_user_provider_rejected
from .._generated.mock import get_current_user_retry as get_current_user_retry
from .._generated.mock import get_estimate_default_answer as get_estimate_default_answer
from .._generated.mock import get_estimate_defect as get_estimate_defect
from .._generated.mock import get_estimate_found as get_estimate_found
from .._generated.mock import get_estimate_invalid_response as get_estimate_invalid_response
from .._generated.mock import get_estimate_not_found as get_estimate_not_found
from .._generated.mock import get_estimate_provider_rejected as get_estimate_provider_rejected
from .._generated.mock import get_estimate_retry as get_estimate_retry
from .._generated.mock import get_expense_default_answer as get_expense_default_answer
from .._generated.mock import get_expense_defect as get_expense_defect
from .._generated.mock import get_expense_found as get_expense_found
from .._generated.mock import get_expense_invalid_response as get_expense_invalid_response
from .._generated.mock import get_expense_not_found as get_expense_not_found
from .._generated.mock import get_expense_provider_rejected as get_expense_provider_rejected
from .._generated.mock import get_expense_retry as get_expense_retry
from .._generated.mock import get_invoice_default_answer as get_invoice_default_answer
from .._generated.mock import get_invoice_defect as get_invoice_defect
from .._generated.mock import get_invoice_found as get_invoice_found
from .._generated.mock import get_invoice_invalid_response as get_invoice_invalid_response
from .._generated.mock import get_invoice_not_found as get_invoice_not_found
from .._generated.mock import get_invoice_provider_rejected as get_invoice_provider_rejected
from .._generated.mock import get_invoice_retry as get_invoice_retry
from .._generated.mock import get_project_default_answer as get_project_default_answer
from .._generated.mock import get_project_defect as get_project_defect
from .._generated.mock import get_project_found as get_project_found
from .._generated.mock import get_project_invalid_response as get_project_invalid_response
from .._generated.mock import get_project_not_found as get_project_not_found
from .._generated.mock import get_project_provider_rejected as get_project_provider_rejected
from .._generated.mock import get_project_retry as get_project_retry
from .._generated.mock import get_task_default_answer as get_task_default_answer
from .._generated.mock import get_task_defect as get_task_defect
from .._generated.mock import get_task_found as get_task_found
from .._generated.mock import get_task_invalid_response as get_task_invalid_response
from .._generated.mock import get_task_not_found as get_task_not_found
from .._generated.mock import get_task_provider_rejected as get_task_provider_rejected
from .._generated.mock import get_task_retry as get_task_retry
from .._generated.mock import get_time_entry_default_answer as get_time_entry_default_answer
from .._generated.mock import get_time_entry_defect as get_time_entry_defect
from .._generated.mock import get_time_entry_found as get_time_entry_found
from .._generated.mock import get_time_entry_invalid_response as get_time_entry_invalid_response
from .._generated.mock import get_time_entry_not_found as get_time_entry_not_found
from .._generated.mock import get_time_entry_provider_rejected as get_time_entry_provider_rejected
from .._generated.mock import get_time_entry_retry as get_time_entry_retry
from .._generated.mock import get_user_default_answer as get_user_default_answer
from .._generated.mock import get_user_defect as get_user_defect
from .._generated.mock import get_user_found as get_user_found
from .._generated.mock import get_user_invalid_response as get_user_invalid_response
from .._generated.mock import get_user_not_found as get_user_not_found
from .._generated.mock import get_user_provider_rejected as get_user_provider_rejected
from .._generated.mock import get_user_retry as get_user_retry
from .._generated.mock import list_clients_default_answer as list_clients_default_answer
from .._generated.mock import list_clients_defect as list_clients_defect
from .._generated.mock import list_clients_invalid_response as list_clients_invalid_response
from .._generated.mock import list_clients_listed as list_clients_listed
from .._generated.mock import list_clients_provider_rejected as list_clients_provider_rejected
from .._generated.mock import list_clients_retry as list_clients_retry
from .._generated.mock import list_contacts_default_answer as list_contacts_default_answer
from .._generated.mock import list_contacts_defect as list_contacts_defect
from .._generated.mock import list_contacts_invalid_response as list_contacts_invalid_response
from .._generated.mock import list_contacts_listed as list_contacts_listed
from .._generated.mock import list_contacts_provider_rejected as list_contacts_provider_rejected
from .._generated.mock import list_contacts_retry as list_contacts_retry
from .._generated.mock import list_estimates_default_answer as list_estimates_default_answer
from .._generated.mock import list_estimates_defect as list_estimates_defect
from .._generated.mock import list_estimates_invalid_response as list_estimates_invalid_response
from .._generated.mock import list_estimates_listed as list_estimates_listed
from .._generated.mock import list_estimates_provider_rejected as list_estimates_provider_rejected
from .._generated.mock import list_estimates_retry as list_estimates_retry
from .._generated.mock import list_expenses_default_answer as list_expenses_default_answer
from .._generated.mock import list_expenses_defect as list_expenses_defect
from .._generated.mock import list_expenses_invalid_response as list_expenses_invalid_response
from .._generated.mock import list_expenses_listed as list_expenses_listed
from .._generated.mock import list_expenses_provider_rejected as list_expenses_provider_rejected
from .._generated.mock import list_expenses_retry as list_expenses_retry
from .._generated.mock import list_invoices_default_answer as list_invoices_default_answer
from .._generated.mock import list_invoices_defect as list_invoices_defect
from .._generated.mock import list_invoices_invalid_response as list_invoices_invalid_response
from .._generated.mock import list_invoices_listed as list_invoices_listed
from .._generated.mock import list_invoices_provider_rejected as list_invoices_provider_rejected
from .._generated.mock import list_invoices_retry as list_invoices_retry
from .._generated.mock import list_projects_default_answer as list_projects_default_answer
from .._generated.mock import list_projects_defect as list_projects_defect
from .._generated.mock import list_projects_invalid_key as list_projects_invalid_key
from .._generated.mock import list_projects_invalid_response as list_projects_invalid_response
from .._generated.mock import list_projects_listed as list_projects_listed
from .._generated.mock import list_projects_provider_rejected as list_projects_provider_rejected
from .._generated.mock import list_projects_retry as list_projects_retry
from .._generated.mock import list_tasks_default_answer as list_tasks_default_answer
from .._generated.mock import list_tasks_defect as list_tasks_defect
from .._generated.mock import list_tasks_invalid_response as list_tasks_invalid_response
from .._generated.mock import list_tasks_listed as list_tasks_listed
from .._generated.mock import list_tasks_provider_rejected as list_tasks_provider_rejected
from .._generated.mock import list_tasks_retry as list_tasks_retry
from .._generated.mock import list_time_entries_default_answer as list_time_entries_default_answer
from .._generated.mock import list_time_entries_defect as list_time_entries_defect
from .._generated.mock import list_time_entries_invalid_key as list_time_entries_invalid_key
from .._generated.mock import list_time_entries_invalid_response as list_time_entries_invalid_response
from .._generated.mock import list_time_entries_listed as list_time_entries_listed
from .._generated.mock import list_time_entries_provider_rejected as list_time_entries_provider_rejected
from .._generated.mock import list_time_entries_retry as list_time_entries_retry
from .._generated.mock import list_users_default_answer as list_users_default_answer
from .._generated.mock import list_users_defect as list_users_defect
from .._generated.mock import list_users_invalid_response as list_users_invalid_response
from .._generated.mock import list_users_listed as list_users_listed
from .._generated.mock import list_users_provider_rejected as list_users_provider_rejected
from .._generated.mock import list_users_retry as list_users_retry
from .._generated.mock import stop_time_entry_default_answer as stop_time_entry_default_answer
from .._generated.mock import stop_time_entry_defect as stop_time_entry_defect
from .._generated.mock import stop_time_entry_not_found as stop_time_entry_not_found
from .._generated.mock import stop_time_entry_provider_rejected as stop_time_entry_provider_rejected
from .._generated.mock import stop_time_entry_retry as stop_time_entry_retry
from .._generated.mock import stop_time_entry_stopped as stop_time_entry_stopped
from .._generated.mock import update_client_default_answer as update_client_default_answer
from .._generated.mock import update_client_defect as update_client_defect
from .._generated.mock import update_client_not_found as update_client_not_found
from .._generated.mock import update_client_provider_rejected as update_client_provider_rejected
from .._generated.mock import update_client_retry as update_client_retry
from .._generated.mock import update_client_updated as update_client_updated
from .._generated.mock import update_company_default_answer as update_company_default_answer
from .._generated.mock import update_company_defect as update_company_defect
from .._generated.mock import update_company_provider_rejected as update_company_provider_rejected
from .._generated.mock import update_company_retry as update_company_retry
from .._generated.mock import update_company_updated as update_company_updated
from .._generated.mock import update_contact_default_answer as update_contact_default_answer
from .._generated.mock import update_contact_defect as update_contact_defect
from .._generated.mock import update_contact_not_found as update_contact_not_found
from .._generated.mock import update_contact_provider_rejected as update_contact_provider_rejected
from .._generated.mock import update_contact_retry as update_contact_retry
from .._generated.mock import update_contact_updated as update_contact_updated
from .._generated.mock import update_estimate_default_answer as update_estimate_default_answer
from .._generated.mock import update_estimate_defect as update_estimate_defect
from .._generated.mock import update_estimate_not_found as update_estimate_not_found
from .._generated.mock import update_estimate_provider_rejected as update_estimate_provider_rejected
from .._generated.mock import update_estimate_retry as update_estimate_retry
from .._generated.mock import update_estimate_updated as update_estimate_updated
from .._generated.mock import update_expense_default_answer as update_expense_default_answer
from .._generated.mock import update_expense_defect as update_expense_defect
from .._generated.mock import update_expense_not_found as update_expense_not_found
from .._generated.mock import update_expense_provider_rejected as update_expense_provider_rejected
from .._generated.mock import update_expense_retry as update_expense_retry
from .._generated.mock import update_expense_updated as update_expense_updated
from .._generated.mock import update_invoice_default_answer as update_invoice_default_answer
from .._generated.mock import update_invoice_defect as update_invoice_defect
from .._generated.mock import update_invoice_not_found as update_invoice_not_found
from .._generated.mock import update_invoice_provider_rejected as update_invoice_provider_rejected
from .._generated.mock import update_invoice_retry as update_invoice_retry
from .._generated.mock import update_invoice_updated as update_invoice_updated
from .._generated.mock import update_project_default_answer as update_project_default_answer
from .._generated.mock import update_project_defect as update_project_defect
from .._generated.mock import update_project_not_found as update_project_not_found
from .._generated.mock import update_project_provider_rejected as update_project_provider_rejected
from .._generated.mock import update_project_retry as update_project_retry
from .._generated.mock import update_project_updated as update_project_updated
from .._generated.mock import update_task_default_answer as update_task_default_answer
from .._generated.mock import update_task_defect as update_task_defect
from .._generated.mock import update_task_not_found as update_task_not_found
from .._generated.mock import update_task_provider_rejected as update_task_provider_rejected
from .._generated.mock import update_task_retry as update_task_retry
from .._generated.mock import update_task_updated as update_task_updated
from .._generated.mock import update_time_entry_default_answer as update_time_entry_default_answer
from .._generated.mock import update_time_entry_defect as update_time_entry_defect
from .._generated.mock import update_time_entry_not_found as update_time_entry_not_found
from .._generated.mock import update_time_entry_provider_rejected as update_time_entry_provider_rejected
from .._generated.mock import update_time_entry_retry as update_time_entry_retry
from .._generated.mock import update_time_entry_updated as update_time_entry_updated
from .._generated.mock import update_user_default_answer as update_user_default_answer
from .._generated.mock import update_user_defect as update_user_defect
from .._generated.mock import update_user_not_found as update_user_not_found
from .._generated.mock import update_user_provider_rejected as update_user_provider_rejected
from .._generated.mock import update_user_retry as update_user_retry
from .._generated.mock import update_user_updated as update_user_updated
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import LIST_PROJECTS_DEFINITION as LIST_PROJECTS_DEFINITION
from ..client import LIST_TIME_ENTRIES_DEFINITION as LIST_TIME_ENTRIES_DEFINITION
from ..client import LISTED as LISTED
from ..client import PROVIDER_REJECTED as PROVIDER_REJECTED
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import ListProjectsInput as ListProjectsInput
from ..models import ListTimeEntriesInput as ListTimeEntriesInput
from ..models import Project as Project
from ..models import ProjectPage as ProjectPage
from ..models import TimeEntry as TimeEntry
from ..models import TimeEntryPage as TimeEntryPage
from ..models import TimeEntryProject as TimeEntryProject

__all__ = [
    "create_client_created",
    "create_client_provider_rejected",
    "create_client_uncertain",
    "create_client_defect",
    "create_client_retry",
    "create_client_default_answer",
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_uncertain",
    "create_contact_defect",
    "create_contact_retry",
    "create_contact_default_answer",
    "create_estimate_created",
    "create_estimate_provider_rejected",
    "create_estimate_uncertain",
    "create_estimate_defect",
    "create_estimate_retry",
    "create_estimate_default_answer",
    "create_expense_created",
    "create_expense_provider_rejected",
    "create_expense_uncertain",
    "create_expense_defect",
    "create_expense_retry",
    "create_expense_default_answer",
    "create_invoice_created",
    "create_invoice_provider_rejected",
    "create_invoice_uncertain",
    "create_invoice_defect",
    "create_invoice_retry",
    "create_invoice_default_answer",
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_uncertain",
    "create_project_defect",
    "create_project_retry",
    "create_project_default_answer",
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_uncertain",
    "create_task_defect",
    "create_task_retry",
    "create_task_default_answer",
    "create_time_entry_by_duration_created",
    "create_time_entry_by_duration_provider_rejected",
    "create_time_entry_by_duration_uncertain",
    "create_time_entry_by_duration_defect",
    "create_time_entry_by_duration_retry",
    "create_time_entry_by_duration_default_answer",
    "create_time_entry_by_start_end_created",
    "create_time_entry_by_start_end_provider_rejected",
    "create_time_entry_by_start_end_uncertain",
    "create_time_entry_by_start_end_defect",
    "create_time_entry_by_start_end_retry",
    "create_time_entry_by_start_end_default_answer",
    "create_user_created",
    "create_user_provider_rejected",
    "create_user_uncertain",
    "create_user_defect",
    "create_user_retry",
    "create_user_default_answer",
    "stop_time_entry_stopped",
    "stop_time_entry_not_found",
    "stop_time_entry_provider_rejected",
    "stop_time_entry_defect",
    "stop_time_entry_retry",
    "stop_time_entry_default_answer",
    "update_client_updated",
    "update_client_not_found",
    "update_client_provider_rejected",
    "update_client_defect",
    "update_client_retry",
    "update_client_default_answer",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_defect",
    "update_project_retry",
    "update_project_default_answer",
    "update_time_entry_updated",
    "update_time_entry_not_found",
    "update_time_entry_provider_rejected",
    "update_time_entry_defect",
    "update_time_entry_retry",
    "update_time_entry_default_answer",
    "update_user_updated",
    "update_user_not_found",
    "update_user_provider_rejected",
    "update_user_defect",
    "update_user_retry",
    "update_user_default_answer",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_default_answer",
    "update_company_updated",
    "update_company_provider_rejected",
    "update_company_defect",
    "update_company_retry",
    "update_company_default_answer",
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_defect",
    "update_task_retry",
    "update_task_default_answer",
    "update_invoice_updated",
    "update_invoice_not_found",
    "update_invoice_provider_rejected",
    "update_invoice_defect",
    "update_invoice_retry",
    "update_invoice_default_answer",
    "update_expense_updated",
    "update_expense_not_found",
    "update_expense_provider_rejected",
    "update_expense_defect",
    "update_expense_retry",
    "update_expense_default_answer",
    "update_estimate_updated",
    "update_estimate_not_found",
    "update_estimate_provider_rejected",
    "update_estimate_defect",
    "update_estimate_retry",
    "update_estimate_default_answer",
    "delete_client_deleted",
    "delete_client_not_found",
    "delete_client_provider_rejected",
    "delete_client_defect",
    "delete_client_retry",
    "delete_client_default_answer",
    "delete_project_deleted",
    "delete_project_not_found",
    "delete_project_provider_rejected",
    "delete_project_defect",
    "delete_project_retry",
    "delete_project_default_answer",
    "delete_time_entry_deleted",
    "delete_time_entry_not_found",
    "delete_time_entry_provider_rejected",
    "delete_time_entry_defect",
    "delete_time_entry_retry",
    "delete_time_entry_default_answer",
    "delete_time_entry_external_reference_deleted",
    "delete_time_entry_external_reference_not_found",
    "delete_time_entry_external_reference_provider_rejected",
    "delete_time_entry_external_reference_defect",
    "delete_time_entry_external_reference_retry",
    "delete_time_entry_external_reference_default_answer",
    "delete_user_deleted",
    "delete_user_not_found",
    "delete_user_provider_rejected",
    "delete_user_defect",
    "delete_user_retry",
    "delete_user_default_answer",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_default_answer",
    "delete_task_deleted",
    "delete_task_not_found",
    "delete_task_provider_rejected",
    "delete_task_defect",
    "delete_task_retry",
    "delete_task_default_answer",
    "delete_invoice_deleted",
    "delete_invoice_not_found",
    "delete_invoice_provider_rejected",
    "delete_invoice_defect",
    "delete_invoice_retry",
    "delete_invoice_default_answer",
    "delete_expense_deleted",
    "delete_expense_not_found",
    "delete_expense_provider_rejected",
    "delete_expense_defect",
    "delete_expense_retry",
    "delete_expense_default_answer",
    "delete_estimate_deleted",
    "delete_estimate_not_found",
    "delete_estimate_provider_rejected",
    "delete_estimate_defect",
    "delete_estimate_retry",
    "delete_estimate_default_answer",
    "Mock",
    "get_company_found",
    "get_company_provider_rejected",
    "get_company_invalid_response",
    "get_company_defect",
    "get_company_retry",
    "get_company_default_answer",
    "list_clients_listed",
    "list_clients_provider_rejected",
    "list_clients_invalid_response",
    "list_clients_defect",
    "list_clients_retry",
    "list_clients_default_answer",
    "get_client_found",
    "get_client_not_found",
    "get_client_provider_rejected",
    "get_client_invalid_response",
    "get_client_defect",
    "get_client_retry",
    "get_client_default_answer",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_default_answer",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_default_answer",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_default_answer",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_default_answer",
    "list_invoices_listed",
    "list_invoices_provider_rejected",
    "list_invoices_invalid_response",
    "list_invoices_defect",
    "list_invoices_retry",
    "list_invoices_default_answer",
    "get_invoice_found",
    "get_invoice_not_found",
    "get_invoice_provider_rejected",
    "get_invoice_invalid_response",
    "get_invoice_defect",
    "get_invoice_retry",
    "get_invoice_default_answer",
    "list_expenses_listed",
    "list_expenses_provider_rejected",
    "list_expenses_invalid_response",
    "list_expenses_defect",
    "list_expenses_retry",
    "list_expenses_default_answer",
    "get_expense_found",
    "get_expense_not_found",
    "get_expense_provider_rejected",
    "get_expense_invalid_response",
    "get_expense_defect",
    "get_expense_retry",
    "get_expense_default_answer",
    "list_estimates_listed",
    "list_estimates_provider_rejected",
    "list_estimates_invalid_response",
    "list_estimates_defect",
    "list_estimates_retry",
    "list_estimates_default_answer",
    "get_estimate_found",
    "get_estimate_not_found",
    "get_estimate_provider_rejected",
    "get_estimate_invalid_response",
    "get_estimate_defect",
    "get_estimate_retry",
    "get_estimate_default_answer",
    "list_users_listed",
    "list_users_provider_rejected",
    "list_users_invalid_response",
    "list_users_defect",
    "list_users_retry",
    "list_users_default_answer",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_default_answer",
    "get_current_user_found",
    "get_current_user_provider_rejected",
    "get_current_user_invalid_response",
    "get_current_user_defect",
    "get_current_user_retry",
    "get_current_user_default_answer",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "get_time_entry_found",
    "get_time_entry_not_found",
    "get_time_entry_provider_rejected",
    "get_time_entry_invalid_response",
    "get_time_entry_defect",
    "get_time_entry_retry",
    "get_time_entry_default_answer",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_default_answer",
    "list_time_entries_provider_rejected",
    "list_time_entries_invalid_response",
    "list_time_entries_defect",
    "list_time_entries_retry",
    "list_projects_listed",
    "list_projects_default_answer",
    "list_projects_invalid_key",
    "list_time_entries_listed",
    "list_time_entries_default_answer",
    "list_time_entries_invalid_key",
]

Mock.__doc__ = "Script Harvest operations, defaulting to their manifest answers."

list_projects_listed.__doc__ = "Script the successful listed route."
list_projects_default_answer.__doc__ = "Return the manifest's listProjects defaultAnswer."
list_projects_invalid_key.__doc__ = "Return the manifest's listProjects invalidKey answer."
list_time_entries_listed.__doc__ = "Script the successful listed route."
list_time_entries_default_answer.__doc__ = "Return the manifest's listTimeEntries defaultAnswer."
list_time_entries_invalid_key.__doc__ = "Return the manifest's listTimeEntries invalidKey answer."
