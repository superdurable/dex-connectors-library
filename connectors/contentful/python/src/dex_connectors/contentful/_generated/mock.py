# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ContentfulPageInput, ContentfulReadOutput, GetAssetInput, GetContentTypeInput, GetEntryInput, GetEntryOutput, GetSpaceInput, ListEntriesInput, ListEntriesOutput
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_ASSET_DEFINITION, GET_CONTENT_TYPE_DEFINITION, GET_ENTRY_DEFINITION, GET_SPACE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ASSETS_DEFINITION, LIST_CONTENT_TYPES_DEFINITION, LIST_ENTRIES_DEFINITION, LIST_LOCALES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_entry_found(value: GetEntryOutput, failure: Failure | None = None) -> Case[GetEntryOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_entry_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_entry_not_found(value: GetEntryOutput, failure: Failure | None = None) -> Case[GetEntryOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_entry_not_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_entry_provider_rejected(value: GetEntryOutput, failure: Failure | None = None) -> Case[GetEntryOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_entry_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def get_entry_invalid_response(value: GetEntryOutput, failure: Failure | None = None) -> Case[GetEntryOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_entry_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def get_entry_defect(value: GetEntryOutput, failure: Failure | None = None) -> Case[GetEntryOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_entry_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def get_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[GetEntryOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_entry_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def get_entry_default_get_entry() -> Case[GetEntryOutput]:
    return Case.branch_result(FOUND, GetEntryOutput(data={'sys': {'id': 'entry-meridian', 'type': 'Entry'}, 'fields': {'title': 'Meridian'}}))

setattr(get_entry_default_get_entry, '__module__', "dex_connectors.contentful.contentfulmock")

def list_entries_listed(value: ListEntriesOutput, failure: Failure | None = None) -> Case[ListEntriesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_entries_listed, '__module__', "dex_connectors.contentful.contentfulmock")

def list_entries_provider_rejected(value: ListEntriesOutput, failure: Failure | None = None) -> Case[ListEntriesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_entries_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def list_entries_invalid_response(value: ListEntriesOutput, failure: Failure | None = None) -> Case[ListEntriesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_entries_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def list_entries_defect(value: ListEntriesOutput, failure: Failure | None = None) -> Case[ListEntriesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_entries_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def list_entries_retry(failure: Failure, after_seconds: float = 0) -> Case[ListEntriesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_entries_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def list_entries_default_list_entries() -> Case[ListEntriesOutput]:
    return Case.branch_result(LISTED, ListEntriesOutput(data={'items': [{'sys': {'id': 'entry-meridian', 'type': 'Entry'}, 'fields': {'title': 'Meridian'}}], 'total': 1, 'skip': 0, 'limit': 100}))

setattr(list_entries_default_list_entries, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_found(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_asset_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_not_found(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_asset_not_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_provider_rejected(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_asset_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_invalid_response(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_asset_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_defect(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_asset_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_retry(failure: Failure, after_seconds: float = 0) -> Case[ContentfulReadOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_asset_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def get_asset_default_get_asset() -> Case[ContentfulReadOutput]:
    return Case.branch_result(FOUND, ContentfulReadOutput(data={'sys': {'id': 'asset-meridian', 'type': 'Asset'}, 'fields': {'title': 'Meridian logo'}}))

setattr(get_asset_default_get_asset, '__module__', "dex_connectors.contentful.contentfulmock")

def list_assets_listed(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_assets_listed, '__module__', "dex_connectors.contentful.contentfulmock")

def list_assets_provider_rejected(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_assets_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def list_assets_invalid_response(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_assets_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def list_assets_defect(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_assets_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def list_assets_retry(failure: Failure, after_seconds: float = 0) -> Case[ContentfulReadOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_assets_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def list_assets_default_list_assets() -> Case[ContentfulReadOutput]:
    return Case.branch_result(LISTED, ContentfulReadOutput(data={'items': [{'sys': {'id': 'asset-meridian', 'type': 'Asset'}}], 'total': 1, 'skip': 0, 'limit': 100}))

setattr(list_assets_default_list_assets, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_found(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_content_type_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_not_found(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_content_type_not_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_provider_rejected(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_content_type_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_invalid_response(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_content_type_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_defect(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_content_type_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_retry(failure: Failure, after_seconds: float = 0) -> Case[ContentfulReadOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_content_type_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def get_content_type_default_get_content_type() -> Case[ContentfulReadOutput]:
    return Case.branch_result(FOUND, ContentfulReadOutput(data={'sys': {'id': 'article', 'type': 'ContentType'}, 'name': 'Article', 'fields': []}))

setattr(get_content_type_default_get_content_type, '__module__', "dex_connectors.contentful.contentfulmock")

def list_content_types_listed(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_content_types_listed, '__module__', "dex_connectors.contentful.contentfulmock")

def list_content_types_provider_rejected(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_content_types_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def list_content_types_invalid_response(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_content_types_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def list_content_types_defect(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_content_types_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def list_content_types_retry(failure: Failure, after_seconds: float = 0) -> Case[ContentfulReadOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_content_types_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def list_content_types_default_list_content_types() -> Case[ContentfulReadOutput]:
    return Case.branch_result(LISTED, ContentfulReadOutput(data={'items': [{'sys': {'id': 'article', 'type': 'ContentType'}}], 'total': 1, 'skip': 0, 'limit': 100}))

setattr(list_content_types_default_list_content_types, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_found(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_space_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_not_found(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_space_not_found, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_provider_rejected(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_space_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_invalid_response(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_space_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_defect(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_space_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_retry(failure: Failure, after_seconds: float = 0) -> Case[ContentfulReadOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_space_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def get_space_default_get_space() -> Case[ContentfulReadOutput]:
    return Case.branch_result(FOUND, ContentfulReadOutput(data={'sys': {'id': 'space-meridian', 'type': 'Space'}, 'name': 'Meridian', 'locales': [{'code': 'en-US', 'default': True, 'name': 'English'}]}))

setattr(get_space_default_get_space, '__module__', "dex_connectors.contentful.contentfulmock")

def list_locales_listed(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_locales_listed, '__module__', "dex_connectors.contentful.contentfulmock")

def list_locales_provider_rejected(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_locales_provider_rejected, '__module__', "dex_connectors.contentful.contentfulmock")

def list_locales_invalid_response(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_locales_invalid_response, '__module__', "dex_connectors.contentful.contentfulmock")

def list_locales_defect(value: ContentfulReadOutput, failure: Failure | None = None) -> Case[ContentfulReadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_locales_defect, '__module__', "dex_connectors.contentful.contentfulmock")

def list_locales_retry(failure: Failure, after_seconds: float = 0) -> Case[ContentfulReadOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_locales_retry, '__module__', "dex_connectors.contentful.contentfulmock")

def list_locales_default_list_locales() -> Case[ContentfulReadOutput]:
    return Case.branch_result(LISTED, ContentfulReadOutput(data={'items': [{'code': 'en-US', 'default': True, 'name': 'English'}], 'total': 1, 'skip': 0, 'limit': 100}))

setattr(list_locales_default_list_locales, '__module__', "dex_connectors.contentful.contentfulmock")


class Mock:

    def __init__(self, connection_name: str = "contentful") -> None:
        self.get_entry_script: Query[GetEntryInput, GetEntryOutput] = Query(GET_ENTRY_DEFINITION)
        self.get_entry_script.default(get_entry_default_get_entry())
        self.list_entries_script: Query[ListEntriesInput, ListEntriesOutput] = Query(LIST_ENTRIES_DEFINITION)
        self.list_entries_script.default(list_entries_default_list_entries())
        self.get_asset_script: Query[GetAssetInput, ContentfulReadOutput] = Query(GET_ASSET_DEFINITION)
        self.get_asset_script.default(get_asset_default_get_asset())
        self.list_assets_script: Query[ContentfulPageInput, ContentfulReadOutput] = Query(LIST_ASSETS_DEFINITION)
        self.list_assets_script.default(list_assets_default_list_assets())
        self.get_content_type_script: Query[GetContentTypeInput, ContentfulReadOutput] = Query(GET_CONTENT_TYPE_DEFINITION)
        self.get_content_type_script.default(get_content_type_default_get_content_type())
        self.list_content_types_script: Query[ContentfulPageInput, ContentfulReadOutput] = Query(LIST_CONTENT_TYPES_DEFINITION)
        self.list_content_types_script.default(list_content_types_default_list_content_types())
        self.get_space_script: Query[GetSpaceInput, ContentfulReadOutput] = Query(GET_SPACE_DEFINITION)
        self.get_space_script.default(get_space_default_get_space())
        self.list_locales_script: Query[ContentfulPageInput, ContentfulReadOutput] = Query(LIST_LOCALES_DEFINITION)
        self.list_locales_script.default(list_locales_default_list_locales())
        self._connection = new_connection_with_operations(
            get_entry=self.get_entry_script,
            list_entries=self.list_entries_script,
            get_asset=self.get_asset_script,
            list_assets=self.list_assets_script,
            get_content_type=self.get_content_type_script,
            list_content_types=self.list_content_types_script,
            get_space=self.get_space_script,
            list_locales=self.list_locales_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.contentful.contentfulmock")

__all__ = [
    "Mock",
    "get_entry_found",
    "get_entry_not_found",
    "get_entry_provider_rejected",
    "get_entry_invalid_response",
    "get_entry_defect",
    "get_entry_retry",
    "get_entry_default_get_entry",
    "list_entries_listed",
    "list_entries_provider_rejected",
    "list_entries_invalid_response",
    "list_entries_defect",
    "list_entries_retry",
    "list_entries_default_list_entries",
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
]
