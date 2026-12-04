# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Operation-specific Marketo Step factory."""

from ._generated.steps import new_create_company_step as new_create_company_step
from ._generated.steps import new_create_lead_step as new_create_lead_step
from ._generated.steps import new_create_opportunity_step as new_create_opportunity_step
from ._generated.steps import new_delete_company_step as new_delete_company_step
from ._generated.steps import new_delete_opportunity_step as new_delete_opportunity_step
from ._generated.steps import new_find_leads_by_email_step as new_find_leads_by_email_step
from ._generated.steps import new_get_activity_paging_token_step as new_get_activity_paging_token_step
from ._generated.steps import new_get_company_by_external_id_step as new_get_company_by_external_id_step
from ._generated.steps import new_get_lead_step as new_get_lead_step
from ._generated.steps import (
    new_get_opportunity_by_external_id_step as new_get_opportunity_by_external_id_step,
)
from ._generated.steps import new_list_activities_step as new_list_activities_step
from ._generated.steps import new_list_activity_types_step as new_list_activity_types_step
from ._generated.steps import new_update_lead_step as new_update_lead_step
from ._generated.steps import new_upsert_company_step as new_upsert_company_step
from ._generated.steps import new_upsert_lead_by_email_step as new_upsert_lead_by_email_step
from ._generated.steps import new_upsert_opportunity_step as new_upsert_opportunity_step
