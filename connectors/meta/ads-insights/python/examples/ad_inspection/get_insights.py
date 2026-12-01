# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one cursor page of an ad object’s performance metrics."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meta_ads_insights import Connection, GetInsightsInput, InsightsPage, new_get_insights_step

FLOW_TYPE = "MetaAdsInsightsGetInsightsPython"
CONNECTION_NAME = "meta-ads-insights"
_RESULT = dex.Attribute("meta-ads-insights-get-insights", InsightsPage)


@dataclass(frozen=True)
class GetInsightsRequest:
    """Non-secret inputs for the getInsights Flow."""

    objectId: str
    datePreset: str = ""
    limit: int = 0
    after: str = ""


def map_to_operation_input(request: GetInsightsRequest) -> GetInsightsInput:
    """Convert the Flow start input to the Meta Ads Insights query input."""
    return GetInsightsInput(
        object_id=request.objectId, date_preset=request.datePreset, limit=request.limit, after=request.after
    )


# dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
# dex:explanation text:"Start the Meta Ads Insights request."
class _StartRequest(dex.Step[GetInsightsRequest]):
    def get_step_type(self) -> str:
        return "StartGetInsights"

    def execute(self, context: dex.Context, input: GetInsightsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetInsights"), input)


# dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[InsightsPage]]):
    def get_step_type(self) -> str:
        return "CompleteGetInsights"

    def execute(self, context: dex.Context, input: QueryResult[InsightsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetInsightsFlow(dex.Flow[GetInsightsRequest]):
    """Read one cursor page of an ad object’s performance metrics."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Meta Ads Insights connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("ad inspection requires the static meta-ads-insights connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_insights_step(
            step_type="CallGetInsights",
            step_input_type=GetInsightsRequest,
            annotations={
                "groupId": "meta-ads-insights",
                "groupLabel": "Meta Ads Insights",
                "explanation": "Read one cursor page of an ad object’s performance metrics.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MetaAdsInsightsGetInsightsPython"

    def get_steps(self) -> dex.StepList[GetInsightsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
