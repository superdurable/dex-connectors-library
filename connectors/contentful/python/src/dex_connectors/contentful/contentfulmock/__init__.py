# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import (
    get_asset_default_get_asset,
    get_asset_defect,
    get_asset_found,
    get_asset_invalid_response,
    get_asset_not_found,
    get_asset_provider_rejected,
    get_asset_retry,
    get_content_type_default_get_content_type,
    get_content_type_defect,
    get_content_type_found,
    get_content_type_invalid_response,
    get_content_type_not_found,
    get_content_type_provider_rejected,
    get_content_type_retry,
    get_entry_defect,
    get_entry_found,
    get_entry_invalid_response,
    get_entry_not_found,
    get_entry_provider_rejected,
    get_entry_retry,
    get_space_default_get_space,
    get_space_defect,
    get_space_found,
    get_space_invalid_response,
    get_space_not_found,
    get_space_provider_rejected,
    get_space_retry,
    list_assets_default_list_assets,
    list_assets_defect,
    list_assets_invalid_response,
    list_assets_listed,
    list_assets_provider_rejected,
    list_assets_retry,
    list_content_types_default_list_content_types,
    list_content_types_defect,
    list_content_types_invalid_response,
    list_content_types_listed,
    list_content_types_provider_rejected,
    list_content_types_retry,
    list_entries_defect,
    list_entries_invalid_response,
    list_entries_listed,
    list_entries_provider_rejected,
    list_entries_retry,
    list_locales_default_list_locales,
    list_locales_defect,
    list_locales_invalid_response,
    list_locales_listed,
    list_locales_provider_rejected,
    list_locales_retry,
)
from .._generated.mock import get_entry_default_get_entry as get_entry_default_get_entry
from .._generated.mock import list_entries_default_list_entries as list_entries_default_list_entries
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import GET_ENTRY_DEFINITION as GET_ENTRY_DEFINITION
from ..client import LIST_ENTRIES_DEFINITION as LIST_ENTRIES_DEFINITION
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import GetEntryInput as GetEntryInput
from ..models import GetEntryOutput as GetEntryOutput
from ..models import ListEntriesInput as ListEntriesInput
from ..models import ListEntriesOutput as ListEntriesOutput

__all__ = [
    "get_entry_found",
    "get_entry_not_found",
    "get_entry_provider_rejected",
    "get_entry_invalid_response",
    "get_entry_defect",
    "get_entry_retry",
    "list_entries_listed",
    "list_entries_provider_rejected",
    "list_entries_invalid_response",
    "list_entries_defect",
    "list_entries_retry",
    "get_asset_found",
    "get_asset_not_found",
    "get_asset_provider_rejected",
    "get_asset_invalid_response",
    "get_asset_defect",
    "get_asset_retry",
    "get_asset_default_get_asset",
    "list_assets_listed",
    "list_assets_provider_rejected",
    "list_assets_invalid_response",
    "list_assets_defect",
    "list_assets_retry",
    "list_assets_default_list_assets",
    "get_content_type_found",
    "get_content_type_not_found",
    "get_content_type_provider_rejected",
    "get_content_type_invalid_response",
    "get_content_type_defect",
    "get_content_type_retry",
    "get_content_type_default_get_content_type",
    "list_content_types_listed",
    "list_content_types_provider_rejected",
    "list_content_types_invalid_response",
    "list_content_types_defect",
    "list_content_types_retry",
    "list_content_types_default_list_content_types",
    "get_space_found",
    "get_space_not_found",
    "get_space_provider_rejected",
    "get_space_invalid_response",
    "get_space_defect",
    "get_space_retry",
    "get_space_default_get_space",
    "list_locales_listed",
    "list_locales_provider_rejected",
    "list_locales_invalid_response",
    "list_locales_defect",
    "list_locales_retry",
    "list_locales_default_list_locales",
    "Mock",
    "get_entry_default_get_entry",
    "list_entries_default_list_entries",
]

Mock.__doc__ = "Script Contentful Queries, defaulting to their manifest answers."

get_entry_default_get_entry.__doc__ = "Return the manifest's getEntry defaultGetEntry answer."
list_entries_default_list_entries.__doc__ = "Return the manifest's listEntries defaultListEntries answer."
