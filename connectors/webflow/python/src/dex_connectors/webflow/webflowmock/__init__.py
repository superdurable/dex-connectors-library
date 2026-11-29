# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import (
    get_collection_default_get_collection as get_collection_default_get_collection,  # noqa: E501
)
from .._generated.mock import (
    get_collection_item_default_get_collection_item as get_collection_item_default_get_collection_item,
)
from .._generated.mock import (
    get_live_collection_item_default_get_live_collection_item as get_live_collection_item_default_get_live_collection_item,  # noqa: E501
)
from .._generated.mock import (
    list_collection_items_default_list_collection_items as list_collection_items_default_list_collection_items,  # noqa: E501
)
from .._generated.mock import (
    list_collections_default_list_collections as list_collections_default_list_collections,  # noqa: E501
)
from .._generated.mock import (
    list_live_collection_items_default_list_live_collection_items as list_live_collection_items_default_list_live_collection_items,  # noqa: E501
)
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import GET_COLLECTION_ITEM_DEFINITION as GET_COLLECTION_ITEM_DEFINITION
from ..client import LIST_COLLECTION_ITEMS_DEFINITION as LIST_COLLECTION_ITEMS_DEFINITION
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import GetCollectionItemInput as GetCollectionItemInput
from ..models import GetCollectionItemOutput as GetCollectionItemOutput
from ..models import ListCollectionItemsInput as ListCollectionItemsInput
from ..models import ListCollectionItemsOutput as ListCollectionItemsOutput

__all__ = [
    "list_collections_default_list_collections",
    "get_collection_default_get_collection",
    "list_live_collection_items_default_list_live_collection_items",
    "get_live_collection_item_default_get_live_collection_item",
    "Mock",
    "list_collection_items_default_list_collection_items",
    "get_collection_item_default_get_collection_item",
]

Mock.__doc__ = "Script Webflow Queries, defaulting to their manifest answers."

list_collection_items_default_list_collection_items.__doc__ = (
    "Return the manifest's listCollectionItems defaultListCollectionItems answer."
)
get_collection_item_default_get_collection_item.__doc__ = (
    "Return the manifest's getCollectionItem defaultGetCollectionItem answer."
)
