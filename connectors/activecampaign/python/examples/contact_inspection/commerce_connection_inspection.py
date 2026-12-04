# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first commerce connection on a selected page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    ConnectionMetadata,
    ConnectionsPage,
    GetConnectionInput,
    ListConnectionsInput,
    new_get_connection_step,
    new_list_connections_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class CommerceConnectionPageSelection:
    """Select a zero-based offset and page size for the commerce connection inspection."""

    service: str = ""
    external_id: str = field(default="", metadata={"dex_json_name": "externalId"})
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class CommerceConnectionInspection:
    """The selected commerce connection, or an empty result when the page has no rows."""

    record: ConnectionMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[CommerceConnectionPageSelection]):
    def get_step_type(self) -> str:
        return "StartCommerceConnectionPage"

    def execute(self, context: dex.Context, input: CommerceConnectionPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListConnections"),
            ListConnectionsInput(
                service=input.service, external_id=input.external_id, offset=input.offset, limit=input.limit
            ),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectCommerceConnection(dex.Step[QueryResult[ConnectionsPage]]):
    def get_step_type(self) -> str:
        return "SelectCommerceConnection"

    def execute(self, context: dex.Context, input: QueryResult[ConnectionsPage]) -> dex.StepDecision:
        if not input.value.connections:
            return dex.graceful_complete(CommerceConnectionInspection())
        return dex.go_to(
            dex.StepRef("GetConnection"), GetConnectionInput(connection_id=input.value.connections[0].id)
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnCommerceConnection(dex.Step[QueryResult[ConnectionMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnCommerceConnection"

    def execute(self, context: dex.Context, input: QueryResult[ConnectionMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(CommerceConnectionInspection(input.value))


class CommerceConnectionInspectionFlow(dex.Flow[CommerceConnectionPageSelection]):
    """List commerce connections and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectCommerceConnection()
        self.complete = _ReturnCommerceConnection()
        self.page = new_list_connections_step(
            step_type="ListConnections",
            step_input_type=ListConnectionsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of commerce connections.",
            },
        )
        self.detail = new_get_connection_step(
            step_type="GetConnection",
            step_input_type=GetConnectionInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected commerce connection by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignCommerceConnectionInspectionPython"

    def get_steps(self) -> dex.StepList[CommerceConnectionPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
