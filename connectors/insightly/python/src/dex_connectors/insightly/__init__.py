# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Insightly Queries for Dex Flows."""

from .client import Client, Config, Credentials, GetContactOperation, ListContactsOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    ContactMetadata,
    ContactsPage,
    CreateRecordInput,
    DeletedRecord,
    DeleteRecordInput,
    GetContactInput,
    GetRecordInput,
    ListContactsInput,
    ListRecordsInput,
    Record,
    RecordsPage,
    SearchRecordsInput,
    UpdateRecordInput,
)
from .records import (
    CreateRecordOperation,
    DeleteRecordOperation,
    GetRecordOperation,
    ListRecordsOperation,
    SearchRecordsOperation,
    UpdateRecordOperation,
)
from .steps import (
    new_create_record_step,
    new_delete_record_step,
    new_get_contact_step,
    new_get_record_step,
    new_list_contacts_step,
    new_list_records_step,
    new_search_records_step,
    new_update_record_step,
)

__all__ = [
    "CreateRecordInput",
    "DeleteRecordInput",
    "DeletedRecord",
    "GetRecordInput",
    "ListRecordsInput",
    "Record",
    "RecordsPage",
    "SearchRecordsInput",
    "UpdateRecordInput",
    "ListRecordsOperation",
    "GetRecordOperation",
    "SearchRecordsOperation",
    "CreateRecordOperation",
    "UpdateRecordOperation",
    "DeleteRecordOperation",
    "new_list_records_step",
    "new_get_record_step",
    "new_search_records_step",
    "new_create_record_step",
    "new_update_record_step",
    "new_delete_record_step",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "ContactMetadata",
    "ContactsPage",
    "GetContactInput",
    "GetContactOperation",
    "ListContactsInput",
    "ListContactsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_contact_step",
    "new_list_contacts_step",
    "new_project_connection",
]
