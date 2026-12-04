# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable LinkedIn Ads campaign and account Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.linkedin_ads import (
    AdAccount,
    Campaign,
    CampaignGroup,
    CampaignGroupsPage,
    CampaignsPage,
    Connection,
    Creative,
    CreativesPage,
    GetAdAccountInput,
    GetCampaignGroupInput,
    GetCampaignInput,
    GetCreativeInput,
    ListCampaignGroupsInput,
    ListCampaignsInput,
    ListCreativesInput,
    new_get_ad_account_step,
    new_get_campaign_group_step,
    new_get_campaign_step,
    new_get_creative_step,
    new_list_campaign_groups_step,
    new_list_campaigns_step,
    new_list_creatives_step,
)

CONNECTION_NAME = "linkedin-ads"


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the listed result."
class _ListCampaignGroupsCompleted(dex.Step[QueryResult[CampaignGroupsPage]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsListCampaignGroupsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignGroupsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignGroupsFlow(dex.Flow[ListCampaignGroupsInput]):
    """Read campaign groups by status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignGroupsCompleted()
        self._operation = new_list_campaign_groups_step(
            step_type="LinkedInAdsListCampaignGroups",
            step_input_type=ListCampaignGroupsInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read campaign groups by status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsListCampaignGroupsPython"

    def get_steps(self) -> dex.StepList[ListCampaignGroupsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the listed result."
class _ListCampaignsCompleted(dex.Step[QueryResult[CampaignsPage]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsListCampaignsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignsFlow(dex.Flow[ListCampaignsInput]):
    """Read campaigns by status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignsCompleted()
        self._operation = new_list_campaigns_step(
            step_type="LinkedInAdsListCampaigns",
            step_input_type=ListCampaignsInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read campaigns by status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsListCampaignsPython"

    def get_steps(self) -> dex.StepList[ListCampaignsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the listed result."
class _ListCreativesCompleted(dex.Step[QueryResult[CreativesPage]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsListCreativesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CreativesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCreativesFlow(dex.Flow[ListCreativesInput]):
    """Read creatives for one campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCreativesCompleted()
        self._operation = new_list_creatives_step(
            step_type="LinkedInAdsListCreatives",
            step_input_type=ListCreativesInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read creatives for one campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsListCreativesPython"

    def get_steps(self) -> dex.StepList[ListCreativesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the found result."
class _GetAdAccountCompleted(dex.Step[QueryResult[AdAccount]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsGetAdAccountCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdAccount]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAdAccountFlow(dex.Flow[GetAdAccountInput]):
    """Read one advertising account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAdAccountCompleted()
        self._operation = new_get_ad_account_step(
            step_type="LinkedInAdsGetAdAccount",
            step_input_type=GetAdAccountInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read one advertising account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsGetAdAccountPython"

    def get_steps(self) -> dex.StepList[GetAdAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the found result."
class _GetCampaignGroupCompleted(dex.Step[QueryResult[CampaignGroup]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsGetCampaignGroupCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignGroup]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignGroupFlow(dex.Flow[GetCampaignGroupInput]):
    """Read one campaign group."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCampaignGroupCompleted()
        self._operation = new_get_campaign_group_step(
            step_type="LinkedInAdsGetCampaignGroup",
            step_input_type=GetCampaignGroupInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read one campaign group.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsGetCampaignGroupPython"

    def get_steps(self) -> dex.StepList[GetCampaignGroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the found result."
class _GetCampaignCompleted(dex.Step[QueryResult[Campaign]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsGetCampaignCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Campaign]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignFlow(dex.Flow[GetCampaignInput]):
    """Read one campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCampaignCompleted()
        self._operation = new_get_campaign_step(
            step_type="LinkedInAdsGetCampaign",
            step_input_type=GetCampaignInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read one campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsGetCampaignPython"

    def get_steps(self) -> dex.StepList[GetCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
# dex:explanation text:"Return the found result."
class _GetCreativeCompleted(dex.Step[QueryResult[Creative]]):
    def get_step_type(self) -> str:
        return "LinkedInAdsGetCreativeCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Creative]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCreativeFlow(dex.Flow[GetCreativeInput]):
    """Read one creative by its sponsored creative URN."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCreativeCompleted()
        self._operation = new_get_creative_step(
            step_type="LinkedInAdsGetCreative",
            step_input_type=GetCreativeInput,
            annotations={
                "groupId": "linkedin-ads",
                "groupLabel": "LinkedIn Ads",
                "explanation": "Read one creative by its sponsored creative URN.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "LinkedInAdsGetCreativePython"

    def get_steps(self) -> dex.StepList[GetCreativeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
