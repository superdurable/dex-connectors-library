# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetItemInput identifies a table row by all of its S, N, or B key attributes.
@dataclass(frozen=True, slots=True)
class GetItemInput:
    table_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableName'})
    key: dict[str, Any] | None = None
    consistent_read: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'consistentRead'})


setattr(GetItemInput, '__module__', 'dex_connectors.amazon_dynamodb.models')


# ItemResult returns the item's AttributeValue map when it exists.
@dataclass(frozen=True, slots=True)
class ItemResult:
    exists: bool = False
    item: dict[str, Any] | None = None


setattr(ItemResult, '__module__', 'dex_connectors.amazon_dynamodb.models')


# PutItemInput supplies a complete item including its table primary key.
@dataclass(frozen=True, slots=True)
class PutItemInput:
    # TableName identifies the table in the configured Region.
    table_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableName'})
    # Item is the complete map of DynamoDB AttributeValue objects.
    item: dict[str, Any] | None = None


setattr(PutItemInput, '__module__', 'dex_connectors.amazon_dynamodb.models')


# ItemWriteResult confirms DynamoDB accepted a write without storing item values.
@dataclass(frozen=True, slots=True)
class ItemWriteResult:
    # Applied reports that DynamoDB accepted the write.
    applied: bool = False


setattr(ItemWriteResult, '__module__', 'dex_connectors.amazon_dynamodb.models')


# UpdateItemInput sets absolute values on one item by complete primary key.
@dataclass(frozen=True, slots=True)
class UpdateItemInput:
    # TableName identifies the table in the configured Region.
    table_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableName'})
    # Key is the complete table primary key.
    key: dict[str, Any] | None = None
    # Attributes contains non-key attributes to set to absolute values.
    attributes: dict[str, Any] | None = None


setattr(UpdateItemInput, '__module__', 'dex_connectors.amazon_dynamodb.models')


# DeleteItemInput identifies one item by its complete primary key.
@dataclass(frozen=True, slots=True)
class DeleteItemInput:
    # TableName identifies the table in the configured Region.
    table_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableName'})
    # Key is the complete table primary key.
    key: dict[str, Any] | None = None


setattr(DeleteItemInput, '__module__', 'dex_connectors.amazon_dynamodb.models')


# ScanItemsInput selects one bounded page of table items.
@dataclass(frozen=True, slots=True)
class ScanItemsInput:
    # TableName identifies the table in the configured Region.
    table_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableName'})
    # Limit bounds evaluated items, 1 to 1000; zero uses DynamoDB's page limit.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # ExclusiveStartKey resumes from a prior page's LastEvaluatedKey; nil starts at the beginning.
    exclusive_start_key: dict[str, Any] = _dataclass_field(default_factory=dict, metadata={'dex_json_name': 'exclusiveStartKey', 'dex_json_omit_default': True})


setattr(ScanItemsInput, '__module__', 'dex_connectors.amazon_dynamodb.models')


# ItemPage contains one bounded scan page and its continuation key.
@dataclass(frozen=True, slots=True)
class ItemPage:
    # Items are the returned DynamoDB AttributeValue maps.
    items: tuple[dict[str, Any] | None, ...] = ()
    # Count is the number of returned items.
    count: int = 0
    # LastEvaluatedKey is the continuation key, or empty at the end.
    last_evaluated_key: dict[str, Any] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastEvaluatedKey'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


ItemPage.__annotations__['items'] = tuple[dict[str, Any] | None, ...] | None
ItemPage.__dataclass_fields__['items'].type = tuple[dict[str, Any] | None, ...] | None
setattr(ItemPage, '__module__', 'dex_connectors.amazon_dynamodb.models')
