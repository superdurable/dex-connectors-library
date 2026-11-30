# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List workspace campaigns."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.customerio import CampaignsPage, Connection, ListCampaignsInput, new_list_campaigns_step

from .flow import CONNECTION_NAME


@dataclass(frozen=True)
class ListCampaignsRequest:
    """List workspace campaigns."""


def operation_input(request: ListCampaignsRequest) -> ListCampaignsInput:
    """Build the provider query from the Flow input."""
    return ListCampaignsInput()


# dex:group group-id:customerio group-label:"Customer.io"
# dex:explanation text:"Return the query result."
class _ReturnListCampaigns(dex.Step[QueryResult[CampaignsPage]]):
    def execute(self, context: dex.Context, input: QueryResult[CampaignsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignsFlow(dex.Flow[ListCampaignsRequest]):
    """List workspace campaigns."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Customer.io query requires its static connection")
        self._complete = _ReturnListCampaigns()
        self._query = new_list_campaigns_step(
            step_type="CallListCampaigns",
            step_input_type=ListCampaignsRequest,
            annotations={
                "groupId": "customerio",
                "groupLabel": "Customer.io",
                "explanation": "List workspace campaigns.",
            },
            connection=connection,
            connection_name="customerio",
            map_to_operation_input=operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the example’s stable Flow identity."""
        return "PythonCustomerioListCampaigns"

    def get_steps(self) -> dex.StepList[ListCampaignsRequest]:
        """Register the provider query and its completion Step."""
        return dex.StepList.start_step(self._query).other_steps(self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
