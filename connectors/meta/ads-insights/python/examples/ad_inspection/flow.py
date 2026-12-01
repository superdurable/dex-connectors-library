# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one ad’s identity and delivery status."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meta_ads_insights import AdMetadata, Connection, GetAdInput, new_get_ad_step

FLOW_TYPE = "MetaAdsInsightsAdInspectionPython"
CONNECTION_NAME = "meta-ads-insights"
_RESULT = dex.Attribute("meta-ads-insights-python-ad-metadata", AdMetadata)


@dataclass(frozen=True)
class AdInspectionRequest:
    """Non-secret inputs for the getAd Flow."""

    adId: str


def map_to_operation_input(request: AdInspectionRequest) -> GetAdInput:
    """Convert the Flow start input to the Meta Ads Insights query input."""
    return GetAdInput(ad_id=request.adId)


# dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
# dex:explanation text:"Start the Meta Ads Insights request."
class _StartRequest(dex.Step[AdInspectionRequest]):
    def get_step_type(self) -> str:
        return "StartGetAd"

    def execute(self, context: dex.Context, input: AdInspectionRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetAd"), input)


# dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[AdMetadata]]):
    def get_step_type(self) -> str:
        return "CompleteGetAd"

    def execute(self, context: dex.Context, input: QueryResult[AdMetadata]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class AdInspectionFlow(dex.Flow[AdInspectionRequest]):
    """Read one ad’s identity and delivery status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Meta Ads Insights connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("ad inspection requires the static meta-ads-insights connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_ad_step(
            step_type="CallGetAd",
            step_input_type=AdInspectionRequest,
            annotations={
                "groupId": "meta-ads-insights",
                "groupLabel": "Meta Ads Insights",
                "explanation": "Read one ad’s identity and delivery status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MetaAdsInsightsAdInspectionPython"

    def get_steps(self) -> dex.StepList[AdInspectionRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
