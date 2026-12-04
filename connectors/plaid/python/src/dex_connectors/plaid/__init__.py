# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Plaid account and Item operations for Dex Flows."""

from .client import Client, Config, Credentials, GetAccountsOperation, GetItemOperation, RemoveItemOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    AccountsSnapshot,
    AccountSummary,
    GetAccountsInput,
    GetItemInput,
    ItemRemoval,
    ItemSummary,
    RemoveItemInput,
)
from .steps import new_get_accounts_step, new_get_item_step, new_remove_item_step

__all__ = [
    "AccountSummary",
    "AccountsSnapshot",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetAccountsInput",
    "GetAccountsOperation",
    "GetItemInput",
    "ItemSummary",
    "RemoveItemInput",
    "ItemRemoval",
    "GetItemOperation",
    "RemoveItemOperation",
    "new_get_item_step",
    "new_remove_item_step",
    "new_connection",
    "new_connection_with_operations",
    "new_get_accounts_step",
    "new_project_connection",
]
