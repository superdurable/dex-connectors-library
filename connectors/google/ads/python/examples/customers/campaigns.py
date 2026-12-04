# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Ads campaign management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_ads import (
    CampaignMutationResult,
    CampaignPage,
    CampaignRow,
    Connection,
    CreateCampaignInput,
    GetCampaignInput,
    ListCampaignsInput,
    UpdateCampaignStatusInput,
    new_create_campaign_step,
    new_get_campaign_step,
    new_list_campaigns_step,
    new_remove_campaign_step,
    new_update_campaign_status_step,
)

CONNECTION_NAME = "google-ads"


# dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
# dex:explanation text:"Return the listed result."
class _ListCampaignsCompleted(dex.Step[QueryResult[CampaignPage]]):
    def execute(self, context: dex.Context, input: QueryResult[CampaignPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignsFlow(dex.Flow[ListCampaignsInput]):
    """Read a page of campaigns with performance totals."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignsCompleted()
        self._operation = new_list_campaigns_step(
            step_type="GoogleAdsListCampaigns",
            step_input_type=ListCampaignsInput,
            annotations={
                "groupId": "google-ads-campaigns",
                "groupLabel": "Google Ads Campaigns",
                "explanation": "Read a page of campaigns with performance totals.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleAdsListCampaignsPython"

    def get_steps(self) -> dex.StepList[ListCampaignsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
# dex:explanation text:"Return the found result."
class _GetCampaignCompleted(dex.Step[QueryResult[CampaignRow]]):
    def execute(self, context: dex.Context, input: QueryResult[CampaignRow]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignFlow(dex.Flow[GetCampaignInput]):
    """Read a campaign by customer and campaign ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCampaignCompleted()
        self._operation = new_get_campaign_step(
            step_type="GoogleAdsGetCampaign",
            step_input_type=GetCampaignInput,
            annotations={
                "groupId": "google-ads-campaigns",
                "groupLabel": "Google Ads Campaigns",
                "explanation": "Read a campaign by customer and campaign ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleAdsGetCampaignPython"

    def get_steps(self) -> dex.StepList[GetCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
# dex:explanation text:"Return the created result."
class _CreateCampaignCompleted(dex.Step[MutationResult[CampaignMutationResult]]):
    def execute(
        self, context: dex.Context, input: MutationResult[CampaignMutationResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCampaignFlow(dex.Flow[CreateCampaignInput]):
    """Create a paused Search campaign using an existing budget."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCampaignCompleted()
        self._operation = new_create_campaign_step(
            step_type="GoogleAdsCreateCampaign",
            step_input_type=CreateCampaignInput,
            annotations={
                "groupId": "google-ads-campaigns",
                "groupLabel": "Google Ads Campaigns",
                "explanation": "Create a paused Search campaign using an existing budget.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleAdsCreateCampaignPython"

    def get_steps(self) -> dex.StepList[CreateCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
# dex:explanation text:"Return the updated result."
class _UpdateCampaignStatusCompleted(dex.Step[MutationResult[CampaignMutationResult]]):
    def execute(
        self, context: dex.Context, input: MutationResult[CampaignMutationResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCampaignStatusFlow(dex.Flow[UpdateCampaignStatusInput]):
    """Replace a campaign serving status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCampaignStatusCompleted()
        self._operation = new_update_campaign_status_step(
            step_type="GoogleAdsUpdateCampaignStatus",
            step_input_type=UpdateCampaignStatusInput,
            annotations={
                "groupId": "google-ads-campaigns",
                "groupLabel": "Google Ads Campaigns",
                "explanation": "Replace a campaign serving status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleAdsUpdateCampaignStatusPython"

    def get_steps(self) -> dex.StepList[UpdateCampaignStatusInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
# dex:explanation text:"Return the removed result."
class _RemoveCampaignCompleted(dex.Step[MutationResult[CampaignMutationResult]]):
    def execute(
        self, context: dex.Context, input: MutationResult[CampaignMutationResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveCampaignFlow(dex.Flow[GetCampaignInput]):
    """Remove the specified campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveCampaignCompleted()
        self._operation = new_remove_campaign_step(
            step_type="GoogleAdsRemoveCampaign",
            step_input_type=GetCampaignInput,
            annotations={
                "groupId": "google-ads-campaigns",
                "groupLabel": "Google Ads Campaigns",
                "explanation": "Remove the specified campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleAdsRemoveCampaignPython"

    def get_steps(self) -> dex.StepList[GetCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
