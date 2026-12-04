# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one lead’s identity fields from its Meta lead ID."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meta_facebook_lead_ads import Connection, GetLeadInput, LeadMetadata, new_get_lead_step


# dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
# dex:explanation text:"Return the lead identity and creation time."
class _ReturnLead(dex.Step[QueryResult[LeadMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnFacebookLead"

    def execute(self, context: dex.Context, input: QueryResult[LeadMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class LeadInspectionFlow(dex.Flow[GetLeadInput]):
    """Read lead metadata on the facebook-lead-ads connection."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _ReturnLead()
        self._get_lead = new_get_lead_step(
            step_type="GetFacebookLead",
            step_input_type=GetLeadInput,
            annotations={
                "groupId": "facebook-lead-ads",
                "groupLabel": "Facebook Lead Ads",
                "explanation": "Fetch the lead identity without requesting form answers.",
            },
            connection=connection,
            connection_name="facebook-lead-ads",
            map_to_operation_input=lambda request: request,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "FacebookLeadInspection"

    def get_steps(self) -> dex.StepList[GetLeadInput]:
        return dex.StepList.start_step(self._get_lead).other_steps(self._complete)
