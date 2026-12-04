# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one cursor page of ad sets in an ad account."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meta_ads_insights import (
    Connection,
    ListMarketingObjectsInput,
    MarketingObjectsPage,
    new_list_ad_sets_step,
)

FLOW_TYPE = "MetaAdsInsightsListAdSetsPython"
CONNECTION_NAME = "meta-ads-insights"
_RESULT = dex.Attribute("meta-ads-insights-list-ad-sets", MarketingObjectsPage)


@dataclass(frozen=True)
class ListAdSetsRequest:
    """Non-secret inputs for the listAdSets Flow."""

    accountId: str
    limit: int = 0
    after: str = ""


def map_to_operation_input(request: ListAdSetsRequest) -> ListMarketingObjectsInput:
    """Convert the Flow start input to the Meta Ads Insights query input."""
    return ListMarketingObjectsInput(account_id=request.accountId, limit=request.limit, after=request.after)


# dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
# dex:explanation text:"Start the Meta Ads Insights request."
class _StartRequest(dex.Step[ListAdSetsRequest]):
    def get_step_type(self) -> str:
        return "StartListAdSets"

    def execute(self, context: dex.Context, input: ListAdSetsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListAdSets"), input)


# dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[MarketingObjectsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListAdSets"

    def execute(self, context: dex.Context, input: QueryResult[MarketingObjectsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListAdSetsFlow(dex.Flow[ListAdSetsRequest]):
    """Read one cursor page of ad sets in an ad account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Meta Ads Insights connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("ad inspection requires the static meta-ads-insights connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_ad_sets_step(
            step_type="CallListAdSets",
            step_input_type=ListAdSetsRequest,
            annotations={
                "groupId": "meta-ads-insights",
                "groupLabel": "Meta Ads Insights",
                "explanation": "Read one cursor page of ad sets in an ad account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MetaAdsInsightsListAdSetsPython"

    def get_steps(self) -> dex.StepList[ListAdSetsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
