# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Microsoft Dynamics 365 Sales contact and account operations for Dex Flows."""

from .client import Client, Config, Credentials, FindContactOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import Account as Account
from .models import AccountDeletion as AccountDeletion
from .models import Accounts as Accounts
from .models import Contact, FindContactInput
from .models import CreateAccountInput as CreateAccountInput
from .models import DeleteAccountInput as DeleteAccountInput
from .models import GetAccountInput as GetAccountInput
from .models import ListAccountsInput as ListAccountsInput
from .models import UpdateAccountInput as UpdateAccountInput
from .steps import new_create_account_step as new_create_account_step
from .steps import new_delete_account_step as new_delete_account_step
from .steps import new_find_contact_step
from .steps import new_get_account_step as new_get_account_step
from .steps import new_list_accounts_step as new_list_accounts_step
from .steps import new_update_account_step as new_update_account_step

__all__ = [
    "Account",
    "Accounts",
    "AccountDeletion",
    "ListAccountsInput",
    "GetAccountInput",
    "CreateAccountInput",
    "UpdateAccountInput",
    "DeleteAccountInput",
    "new_list_accounts_step",
    "new_get_account_step",
    "new_create_account_step",
    "new_update_account_step",
    "new_delete_account_step",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "FindContactInput",
    "Contact",
    "FindContactOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_find_contact_step",
    "new_project_connection",
]
