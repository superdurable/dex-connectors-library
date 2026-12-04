# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Failure as Failure
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Case as _Case
from dex_connectors.sdk.connectormock import Mutation as Mutation
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import delete_object_deleted as delete_object_deleted
from .._generated.mock import delete_object_deleted_default_object as delete_object_deleted_default_object
from .._generated.mock import get_object_found as get_object_found
from .._generated.mock import get_object_found_default_object as get_object_found_default_object
from .._generated.mock import get_object_missing as get_object_missing
from .._generated.mock import list_indices_listed as list_indices_listed
from .._generated.mock import list_indices_listed_default_indices as list_indices_listed_default_indices
from .._generated.mock import partial_update_object_updated as partial_update_object_updated
from .._generated.mock import (
    partial_update_object_updated_default_object as partial_update_object_updated_default_object,
)
from .._generated.mock import save_object_saved as save_object_saved
from .._generated.mock import save_object_saved_default_object as _save_object_saved_default_object
from .._generated.mock import search_searched as search_searched
from .._generated.mock import search_searched_default_index as _search_searched_default_index
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import SAVE_OBJECT_DEFINITION as SAVE_OBJECT_DEFINITION
from ..client import SAVED as SAVED
from ..client import SEARCH_DEFINITION as SEARCH_DEFINITION
from ..client import SEARCHED as SEARCHED
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import SavedObject as SavedObject
from ..models import SavedObject as _SavedObject
from ..models import SaveObjectInput as SaveObjectInput
from ..models import SearchHit as SearchHit
from ..models import SearchInput as SearchInput
from ..models import SearchPage as SearchPage
from ..models import SearchPage as _SearchPage


def save_object_default_answer() -> _Case[_SavedObject]:
    """Return the manifest's saveObject default answer."""
    return _save_object_saved_default_object()


def search_default_answer() -> _Case[_SearchPage]:
    """Return the manifest's search default answer."""
    return _search_searched_default_index()


__all__ = [
    "delete_object_deleted",
    "delete_object_deleted_default_object",
    "get_object_found",
    "get_object_found_default_object",
    "get_object_missing",
    "list_indices_listed",
    "list_indices_listed_default_indices",
    "partial_update_object_updated",
    "partial_update_object_updated_default_object",
    "Mock",
    "search_searched",
    "search_default_answer",
    "save_object_saved",
    "save_object_default_answer",
]

Mock.__doc__ = "Script Algolia operations, defaulting to their manifest answers."

search_searched.__doc__ = "Script the searched route."
save_object_saved.__doc__ = "Script the saved route."
