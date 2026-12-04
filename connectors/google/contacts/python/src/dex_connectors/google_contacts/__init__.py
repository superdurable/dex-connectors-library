# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Google Contacts operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    Contact,
    ContactRevision,
    ContactsPage,
    CreateContactInput,
    DeleteContactInput,
    DeletedContact,
    GetContactInput,
    ListContactsInput,
    UpdateContactInput,
)
from .operations import (
    CreateContactOperation,
    DeleteContactOperation,
    GetContactOperation,
    GetContactRevisionOperation,
    ListContactsOperation,
    UpdateContactOperation,
)
from .steps import (
    new_create_contact_step,
    new_delete_contact_step,
    new_get_contact_revision_step,
    new_get_contact_step,
    new_list_contacts_step,
    new_update_contact_step,
)

__all__ = [
    "UpdateContactOperation",
    "GetContactRevisionOperation",
    "DeleteContactOperation",
    "new_update_contact_step",
    "new_get_contact_revision_step",
    "new_delete_contact_step",
    "UpdateContactInput",
    "DeletedContact",
    "DeleteContactInput",
    "ContactRevision",
    "Client",
    "Config",
    "Connection",
    "Contact",
    "ContactsPage",
    "CreateContactInput",
    "CreateContactOperation",
    "Credentials",
    "GetContactInput",
    "GetContactOperation",
    "ListContactsInput",
    "ListContactsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_create_contact_step",
    "new_get_contact_step",
    "new_list_contacts_step",
    "new_project_connection",
]
