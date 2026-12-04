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
from ._generated.steps import (
    new_create_contact_step,
    new_create_email_step,
    new_create_lead_step,
    new_create_note_step,
    new_create_opportunity_step,
    new_create_sms_step,
    new_create_task_step,
    new_delete_call_step,
    new_delete_contact_step,
    new_delete_email_step,
    new_delete_lead_step,
    new_delete_meeting_step,
    new_delete_note_step,
    new_delete_opportunity_step,
    new_delete_sms_step,
    new_delete_task_step,
    new_get_call_step,
    new_get_contact_step,
    new_get_email_step,
    new_get_meeting_step,
    new_get_note_step,
    new_get_opportunity_step,
    new_get_sms_step,
    new_get_task_step,
    new_list_calls_step,
    new_list_contacts_step,
    new_list_emails_step,
    new_list_meetings_step,
    new_list_notes_step,
    new_list_opportunities_step,
    new_list_sms_step,
    new_list_tasks_step,
    new_log_call_step,
    new_send_email_draft_step,
    new_send_sms_draft_step,
    new_update_call_step,
    new_update_contact_step,
    new_update_email_draft_step,
    new_update_lead_step,
    new_update_meeting_step,
    new_update_note_step,
    new_update_opportunity_step,
    new_update_sms_draft_step,
    new_update_task_step,
)
from ._generated.steps import (
    new_get_lead_step as new_get_lead_step,
)
from ._generated.steps import (
    new_list_leads_step as new_list_leads_step,
)
from .connection import Connection as Connection
from .models import GetLeadInput as GetLeadInput
from .models import Lead as Lead
from .models import LeadPage as LeadPage
from .models import ListLeadsInput as ListLeadsInput

BranchTarget = TypeVar("BranchTarget")

new_list_leads_step.__doc__ = "Create the typed lead page Step; unwired optional outcomes fail the Flow."
new_get_lead_step.__doc__ = "Create the typed lead lookup Step; unwired optional outcomes fail the Flow."

__all__ = [
    "new_create_contact_step",
    "new_create_email_step",
    "new_create_lead_step",
    "new_create_note_step",
    "new_create_opportunity_step",
    "new_create_sms_step",
    "new_create_task_step",
    "new_log_call_step",
    "new_send_email_draft_step",
    "new_send_sms_draft_step",
    "new_delete_call_step",
    "new_delete_contact_step",
    "new_delete_email_step",
    "new_delete_lead_step",
    "new_delete_meeting_step",
    "new_delete_note_step",
    "new_delete_opportunity_step",
    "new_delete_sms_step",
    "new_delete_task_step",
    "new_update_call_step",
    "new_update_contact_step",
    "new_update_email_draft_step",
    "new_update_lead_step",
    "new_update_meeting_step",
    "new_update_note_step",
    "new_update_opportunity_step",
    "new_update_sms_draft_step",
    "new_update_task_step",
    "BranchTarget",
    "Callable",
    "Connection",
    "GetLeadInput",
    "Lead",
    "LeadPage",
    "ListLeadsInput",
    "Mapping",
    "QueryResult",
    "QueryStep",
    "QueryStepConfig",
    "StepAnnotations",
    "StepInput",
    "TypeVar",
    "dex",
    "new_get_call_step",
    "new_get_contact_step",
    "new_get_email_step",
    "new_get_lead_step",
    "new_get_meeting_step",
    "new_get_note_step",
    "new_get_opportunity_step",
    "new_get_sms_step",
    "new_get_task_step",
    "new_list_calls_step",
    "new_list_contacts_step",
    "new_list_emails_step",
    "new_list_leads_step",
    "new_list_meetings_step",
    "new_list_notes_step",
    "new_list_opportunities_step",
    "new_list_sms_step",
    "new_list_tasks_step",
]
