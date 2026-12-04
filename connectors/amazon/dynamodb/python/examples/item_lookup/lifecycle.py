# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Scan a page or write, update, and delete a disposable DynamoDB item."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amazon_dynamodb import (
    Connection,
    DeleteItemInput,
    ItemPage,
    ItemWriteResult,
    PutItemInput,
    ScanItemsInput,
    UpdateItemInput,
    new_delete_item_step,
    new_put_item_step,
    new_scan_items_step,
    new_update_item_step,
)

CONNECTION_NAME = "amazon-dynamodb"


@dataclass(frozen=True, slots=True)
class ItemLifecycleRequest:
    """A test table and an unused string partition key."""

    table_name: str = field(metadata={"dex_json_name": "tableName"})
    partition_key_name: str = field(metadata={"dex_json_name": "partitionKeyName"})
    partition_key_value: str = field(metadata={"dex_json_name": "partitionKeyValue"})

    def primary_key(self) -> dict[str, dict[str, str]]:
        """Build the DynamoDB AttributeValue key for a string partition key."""
        return {self.partition_key_name: {"S": self.partition_key_value}}


_REQUEST = dex.Attribute("amazon-dynamodb-test-item-request", ItemLifecycleRequest)


# dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
# dex:explanation text:"Return the item values from this page."
class _Scanned(dex.Step[QueryResult[ItemPage]]):
    def execute(self, context: dex.Context, input: QueryResult[ItemPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
# dex:explanation text:"Persist the primary key before writing the test item."
class _StartLifecycle(dex.Step[ItemLifecycleRequest]):
    def execute(self, context: dex.Context, input: ItemLifecycleRequest) -> dex.StepDecision:
        _REQUEST.set(context, input)
        return dex.go_to(dex.StepRef("PutDynamoDBTestItem"), input)


# dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
# dex:explanation text:"Set an absolute status on the disposable item."
class _Written(dex.Step[MutationResult[ItemWriteResult]]):
    def execute(self, context: dex.Context, input: MutationResult[ItemWriteResult]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("UpdateDynamoDBTestItem"),
            UpdateItemInput(
                request.table_name, request.primary_key(), {"dex_example_status": {"S": "updated"}}
            ),
        )


# dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
# dex:explanation text:"Remove the disposable item by its original key."
class _Updated(dex.Step[MutationResult[ItemWriteResult]]):
    def execute(self, context: dex.Context, input: MutationResult[ItemWriteResult]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("DeleteDynamoDBTestItem"), DeleteItemInput(request.table_name, request.primary_key())
        )


# dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
# dex:explanation text:"Confirm deletion of the disposable item."
class _Deleted(dex.Step[MutationResult[ItemWriteResult]]):
    def execute(self, context: dex.Context, input: MutationResult[ItemWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _put_input(request: ItemLifecycleRequest) -> PutItemInput:
    return PutItemInput(request.table_name, {**request.primary_key(), "dex_example_status": {"S": "initial"}})


class ItemScanFlow(dex.Flow[ScanItemsInput]):
    """Scan items through the static DynamoDB connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind a page lookup to this connection."""
        self.complete = _Scanned()
        self.scan_items = new_scan_items_step(
            step_type="ScanDynamoDBItems",
            step_input_type=ScanItemsInput,
            annotations={
                "groupId": "amazon-dynamodb-item",
                "groupLabel": "DynamoDB Item",
                "explanation": "Read one page of DynamoDB items.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            scanned=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable scan Flow identity."""
        return "DynamoDBItemScanPython"

    def get_steps(self) -> dex.StepList[ScanItemsInput]:
        """Register the scan and its completion Step."""
        return dex.StepList.start_step(self.scan_items).other_steps(self.complete)


class ItemLifecycleFlow(dex.Flow[ItemLifecycleRequest]):
    """Write, update, and remove a disposable item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the three item mutations to the static connection."""
        self.start = _StartLifecycle()
        self.written = _Written()
        self.updated = _Updated()
        self.deleted = _Deleted()
        self.put = new_put_item_step(
            step_type="PutDynamoDBTestItem",
            step_input_type=ItemLifecycleRequest,
            annotations={
                "groupId": "amazon-dynamodb-item",
                "groupLabel": "DynamoDB Item",
                "explanation": "Put a disposable item at the supplied test key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_put_input,
            written=self.written,
        )
        self.update = new_update_item_step(
            step_type="UpdateDynamoDBTestItem",
            step_input_type=UpdateItemInput,
            annotations={
                "groupId": "amazon-dynamodb-item",
                "groupLabel": "DynamoDB Item",
                "explanation": "Set an absolute status on the disposable item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.updated,
        )
        self.delete = new_delete_item_step(
            step_type="DeleteDynamoDBTestItem",
            step_input_type=DeleteItemInput,
            annotations={
                "groupId": "amazon-dynamodb-item",
                "groupLabel": "DynamoDB Item",
                "explanation": "Delete the disposable item by its original key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self.deleted,
        )

    def get_flow_type(self) -> str:
        """Return the stable lifecycle Flow identity."""
        return "DynamoDBTestItemLifecyclePython"

    def get_steps(self) -> dex.StepList[ItemLifecycleRequest]:
        """Register the put, update, and delete Steps."""
        return dex.StepList.start_step(self.start).other_steps(
            self.put, self.written, self.update, self.updated, self.delete, self.deleted
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the primary key used by the later writes."""
        return dex.PersistenceSchema.of(_REQUEST)
