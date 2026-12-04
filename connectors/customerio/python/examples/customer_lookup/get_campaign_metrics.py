# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read campaign metrics for a UTC window."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.customerio import (
    CampaignMetrics,
    Connection,
    GetCampaignMetricsInput,
    new_get_campaign_metrics_step,
)

from .flow import CONNECTION_NAME


@dataclass(frozen=True)
class GetCampaignMetricsRequest:
    """Read campaign metrics for a UTC window."""

    campaign_id: int = field(metadata={"dex_json_name": "campaignId"})
    start_unix: int = field(metadata={"dex_json_name": "startUnix"})
    end_unix: int = field(metadata={"dex_json_name": "endUnix"})
    resolution: str


def operation_input(request: GetCampaignMetricsRequest) -> GetCampaignMetricsInput:
    """Build the provider query from the Flow input."""
    return GetCampaignMetricsInput(
        request.campaign_id, request.start_unix, request.end_unix, request.resolution
    )


# dex:group group-id:customerio group-label:"Customer.io"
# dex:explanation text:"Return the query result."
class _ReturnGetCampaignMetrics(dex.Step[QueryResult[CampaignMetrics]]):
    def execute(self, context: dex.Context, input: QueryResult[CampaignMetrics]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignMetricsFlow(dex.Flow[GetCampaignMetricsRequest]):
    """Read campaign metrics for a UTC window."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Customer.io query requires its static connection")
        self._complete = _ReturnGetCampaignMetrics()
        self._query = new_get_campaign_metrics_step(
            step_type="CallGetCampaignMetrics",
            step_input_type=GetCampaignMetricsRequest,
            annotations={
                "groupId": "customerio",
                "groupLabel": "Customer.io",
                "explanation": "Read campaign metrics for a UTC window.",
            },
            connection=connection,
            connection_name="customerio",
            map_to_operation_input=operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the example’s stable Flow identity."""
        return "PythonCustomerioGetCampaignMetrics"

    def get_steps(self) -> dex.StepList[GetCampaignMetricsRequest]:
        """Register the provider query and its completion Step."""
        return dex.StepList.start_step(self._query).other_steps(self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
