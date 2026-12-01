# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""GetResponse Queries for Dex Flows."""

from .client import Client, Config, Credentials, GetContactOperation, ListContactsOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    ContactMetadata,
    ContactsPage,
    CreateContactInput,
    CreateContactOutput,
    DeleteContactInput,
    DeleteContactOutput,
    GetContactInput,
    ListContactsInput,
    UpdateContactInput,
)
from .mutations import CreateContactOperation, DeleteContactOperation, UpdateContactOperation
from .steps import (
    new_create_contact_step,
    new_delete_contact_step,
    new_get_contact_step,
    new_list_contacts_step,
    new_update_contact_step,
)

__all__ = [
    "UpdateContactOperation",
    "DeleteContactOperation",
    "CreateContactOperation",
    "new_update_contact_step",
    "new_delete_contact_step",
    "new_create_contact_step",
    "UpdateContactInput",
    "DeleteContactOutput",
    "DeleteContactInput",
    "CreateContactOutput",
    "CreateContactInput",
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
