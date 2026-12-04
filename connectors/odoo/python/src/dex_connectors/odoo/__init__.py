# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Odoo JSON-2 operations for Dex Flows."""

from .client import Client, Config, Credentials, SearchPartnersOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import Contact as Contact
from .models import ContactsPage as ContactsPage
from .models import CreateContactInput as CreateContactInput
from .models import CreatedContact as CreatedContact
from .models import CreatedOpportunity as CreatedOpportunity
from .models import CreatedRecord as CreatedRecord
from .models import CreateOpportunityInput as CreateOpportunityInput
from .models import CreateRecordInput as CreateRecordInput
from .models import DeleteContactInput as DeleteContactInput
from .models import DeletedContact as DeletedContact
from .models import DeletedOpportunity as DeletedOpportunity
from .models import DeletedRecord as DeletedRecord
from .models import DeleteOpportunityInput as DeleteOpportunityInput
from .models import DeleteRecordInput as DeleteRecordInput
from .models import GetContactInput as GetContactInput
from .models import GetOpportunityInput as GetOpportunityInput
from .models import GetRecordInput as GetRecordInput
from .models import ListContactsInput as ListContactsInput
from .models import ListOpportunitiesInput as ListOpportunitiesInput
from .models import ListRecordsInput as ListRecordsInput
from .models import OpportunitiesPage as OpportunitiesPage
from .models import Opportunity as Opportunity
from .models import Partner, PartnerSearchPage, SearchPartnersInput
from .models import Record as Record
from .models import RecordsPage as RecordsPage
from .models import UpdateContactInput as UpdateContactInput
from .models import UpdatedContact as UpdatedContact
from .models import UpdatedOpportunity as UpdatedOpportunity
from .models import UpdatedRecord as UpdatedRecord
from .models import UpdateOpportunityInput as UpdateOpportunityInput
from .models import UpdateRecordInput as UpdateRecordInput
from .steps import new_create_contact_step as new_create_contact_step
from .steps import new_create_opportunity_step as new_create_opportunity_step
from .steps import new_create_record_step as new_create_record_step
from .steps import new_delete_contact_step as new_delete_contact_step
from .steps import new_delete_opportunity_step as new_delete_opportunity_step
from .steps import new_delete_record_step as new_delete_record_step
from .steps import new_get_contact_step as new_get_contact_step
from .steps import new_get_opportunity_step as new_get_opportunity_step
from .steps import new_get_record_step as new_get_record_step
from .steps import new_list_contacts_step as new_list_contacts_step
from .steps import new_list_opportunities_step as new_list_opportunities_step
from .steps import new_list_records_step as new_list_records_step
from .steps import new_search_partners_step
from .steps import new_update_contact_step as new_update_contact_step
from .steps import new_update_opportunity_step as new_update_opportunity_step
from .steps import new_update_record_step as new_update_record_step

__all__ = [
    "PartnerSearchPage",
    "Partner",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "SearchPartnersInput",
    "SearchPartnersOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_search_partners_step",
    "new_project_connection",
    "Contact",
    "ContactsPage",
    "CreateContactInput",
    "CreateOpportunityInput",
    "CreateRecordInput",
    "CreatedContact",
    "CreatedOpportunity",
    "CreatedRecord",
    "DeleteContactInput",
    "DeleteOpportunityInput",
    "DeleteRecordInput",
    "DeletedContact",
    "DeletedOpportunity",
    "DeletedRecord",
    "GetContactInput",
    "GetOpportunityInput",
    "GetRecordInput",
    "ListContactsInput",
    "ListOpportunitiesInput",
    "ListRecordsInput",
    "OpportunitiesPage",
    "Opportunity",
    "Record",
    "RecordsPage",
    "UpdateContactInput",
    "UpdateOpportunityInput",
    "UpdateRecordInput",
    "UpdatedContact",
    "UpdatedOpportunity",
    "UpdatedRecord",
    "new_list_contacts_step",
    "new_get_contact_step",
    "new_create_contact_step",
    "new_update_contact_step",
    "new_delete_contact_step",
    "new_list_opportunities_step",
    "new_get_opportunity_step",
    "new_create_opportunity_step",
    "new_update_opportunity_step",
    "new_delete_opportunity_step",
    "new_list_records_step",
    "new_get_record_step",
    "new_create_record_step",
    "new_update_record_step",
    "new_delete_record_step",
]
