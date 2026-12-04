# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the selected campaign."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.customerio import CampaignSummary, Connection, GetCampaignInput, new_get_campaign_step

from .flow import CONNECTION_NAME


@dataclass(frozen=True)
class GetCampaignRequest:
    """Read the selected campaign."""

    campaign_id: int = field(metadata={"dex_json_name": "campaignId"})


def operation_input(request: GetCampaignRequest) -> GetCampaignInput:
    """Build the provider query from the Flow input."""
    return GetCampaignInput(request.campaign_id)


# dex:group group-id:customerio group-label:"Customer.io"
# dex:explanation text:"Return the query result."
class _ReturnGetCampaign(dex.Step[QueryResult[CampaignSummary]]):
    def execute(self, context: dex.Context, input: QueryResult[CampaignSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignFlow(dex.Flow[GetCampaignRequest]):
    """Read the selected campaign."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Customer.io query requires its static connection")
        self._complete = _ReturnGetCampaign()
        self._query = new_get_campaign_step(
            step_type="CallGetCampaign",
            step_input_type=GetCampaignRequest,
            annotations={
                "groupId": "customerio",
                "groupLabel": "Customer.io",
                "explanation": "Read the selected campaign.",
            },
            connection=connection,
            connection_name="customerio",
            map_to_operation_input=operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the example’s stable Flow identity."""
        return "PythonCustomerioGetCampaign"

    def get_steps(self) -> dex.StepList[GetCampaignRequest]:
        """Register the provider query and its completion Step."""
        return dex.StepList.start_step(self._query).other_steps(self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
