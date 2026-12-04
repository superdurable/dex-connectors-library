# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable TikTok advertising resource Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.tiktok import (
    AdgroupsPage,
    AdgroupWriteResult,
    AdsPage,
    AdvertisingStatusResult,
    AdWriteResult,
    CampaignWriteResult,
    Connection,
    CreateAdgroupInput,
    CreateAdInput,
    CreateCampaignInput,
    ListAdgroupsInput,
    ListAdsInput,
    UpdateAdgroupInput,
    UpdateAdgroupStatusInput,
    UpdateAdInput,
    UpdateAdStatusInput,
    UpdateCampaignInput,
    UpdateCampaignStatusInput,
    new_create_ad_step,
    new_create_adgroup_step,
    new_create_campaign_step,
    new_list_adgroups_step,
    new_list_ads_step,
    new_update_ad_status_step,
    new_update_ad_step,
    new_update_adgroup_status_step,
    new_update_adgroup_step,
    new_update_campaign_status_step,
    new_update_campaign_step,
)

CONNECTION_NAME = "tiktok-business"


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the created result."
class _CreateAdCompleted(dex.Step[MutationResult[AdWriteResult]]):
    def get_step_type(self) -> str:
        return "TikTokCreateAdCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAdFlow(dex.Flow[CreateAdInput]):
    """Create a regular single-video ad."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAdCompleted()
        self._operation = new_create_ad_step(
            step_type="TikTokCreateAd",
            step_input_type=CreateAdInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Create a regular single-video ad.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokCreateAdPython"

    def get_steps(self) -> dex.StepList[CreateAdInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the updated result."
class _UpdateAdCompleted(dex.Step[MutationResult[AdWriteResult]]):
    def get_step_type(self) -> str:
        return "TikTokUpdateAdCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAdFlow(dex.Flow[UpdateAdInput]):
    """Replace an ad's name or text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAdCompleted()
        self._operation = new_update_ad_step(
            step_type="TikTokUpdateAd",
            step_input_type=UpdateAdInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Replace an ad's name or text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokUpdateAdPython"

    def get_steps(self) -> dex.StepList[UpdateAdInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the created result."
class _CreateAdgroupCompleted(dex.Step[MutationResult[AdgroupWriteResult]]):
    def get_step_type(self) -> str:
        return "TikTokCreateAdgroupCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdgroupWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAdgroupFlow(dex.Flow[CreateAdgroupInput]):
    """Create a regular ad group."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAdgroupCompleted()
        self._operation = new_create_adgroup_step(
            step_type="TikTokCreateAdgroup",
            step_input_type=CreateAdgroupInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Create a regular ad group.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokCreateAdgroupPython"

    def get_steps(self) -> dex.StepList[CreateAdgroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the updated result."
class _UpdateAdgroupCompleted(dex.Step[MutationResult[AdgroupWriteResult]]):
    def get_step_type(self) -> str:
        return "TikTokUpdateAdgroupCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdgroupWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAdgroupFlow(dex.Flow[UpdateAdgroupInput]):
    """Replace an ad group name or budget."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAdgroupCompleted()
        self._operation = new_update_adgroup_step(
            step_type="TikTokUpdateAdgroup",
            step_input_type=UpdateAdgroupInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Replace an ad group name or budget.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokUpdateAdgroupPython"

    def get_steps(self) -> dex.StepList[UpdateAdgroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the created result."
class _CreateCampaignCompleted(dex.Step[MutationResult[CampaignWriteResult]]):
    def get_step_type(self) -> str:
        return "TikTokCreateCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCampaignFlow(dex.Flow[CreateCampaignInput]):
    """Create a regular campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCampaignCompleted()
        self._operation = new_create_campaign_step(
            step_type="TikTokCreateCampaign",
            step_input_type=CreateCampaignInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Create a regular campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokCreateCampaignPython"

    def get_steps(self) -> dex.StepList[CreateCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the updated result."
class _UpdateCampaignCompleted(dex.Step[MutationResult[CampaignWriteResult]]):
    def get_step_type(self) -> str:
        return "TikTokUpdateCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCampaignFlow(dex.Flow[UpdateCampaignInput]):
    """Replace a campaign name or budget."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCampaignCompleted()
        self._operation = new_update_campaign_step(
            step_type="TikTokUpdateCampaign",
            step_input_type=UpdateCampaignInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Replace a campaign name or budget.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokUpdateCampaignPython"

    def get_steps(self) -> dex.StepList[UpdateCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the updated result."
class _UpdateCampaignStatusCompleted(dex.Step[MutationResult[AdvertisingStatusResult]]):
    def get_step_type(self) -> str:
        return "TikTokUpdateCampaignStatusCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[AdvertisingStatusResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCampaignStatusFlow(dex.Flow[UpdateCampaignStatusInput]):
    """Set a campaign status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCampaignStatusCompleted()
        self._operation = new_update_campaign_status_step(
            step_type="TikTokUpdateCampaignStatus",
            step_input_type=UpdateCampaignStatusInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Set a campaign status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokUpdateCampaignStatusPython"

    def get_steps(self) -> dex.StepList[UpdateCampaignStatusInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the updated result."
class _UpdateAdgroupStatusCompleted(dex.Step[MutationResult[AdvertisingStatusResult]]):
    def get_step_type(self) -> str:
        return "TikTokUpdateAdgroupStatusCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[AdvertisingStatusResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAdgroupStatusFlow(dex.Flow[UpdateAdgroupStatusInput]):
    """Set an ad group status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAdgroupStatusCompleted()
        self._operation = new_update_adgroup_status_step(
            step_type="TikTokUpdateAdgroupStatus",
            step_input_type=UpdateAdgroupStatusInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Set an ad group status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokUpdateAdgroupStatusPython"

    def get_steps(self) -> dex.StepList[UpdateAdgroupStatusInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the updated result."
class _UpdateAdStatusCompleted(dex.Step[MutationResult[AdvertisingStatusResult]]):
    def get_step_type(self) -> str:
        return "TikTokUpdateAdStatusCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[AdvertisingStatusResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAdStatusFlow(dex.Flow[UpdateAdStatusInput]):
    """Set an ad status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAdStatusCompleted()
        self._operation = new_update_ad_status_step(
            step_type="TikTokUpdateAdStatus",
            step_input_type=UpdateAdStatusInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Set an ad status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokUpdateAdStatusPython"

    def get_steps(self) -> dex.StepList[UpdateAdStatusInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the listed result."
class _ListAdgroupsCompleted(dex.Step[QueryResult[AdgroupsPage]]):
    def get_step_type(self) -> str:
        return "TikTokListAdgroupsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdgroupsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAdgroupsFlow(dex.Flow[ListAdgroupsInput]):
    """Read one page of ad groups."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAdgroupsCompleted()
        self._operation = new_list_adgroups_step(
            step_type="TikTokListAdgroups",
            step_input_type=ListAdgroupsInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Read one page of ad groups.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokListAdgroupsPython"

    def get_steps(self) -> dex.StepList[ListAdgroupsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:tiktok-business group-label:"TikTok"
# dex:explanation text:"Return the listed result."
class _ListAdsCompleted(dex.Step[QueryResult[AdsPage]]):
    def get_step_type(self) -> str:
        return "TikTokListAdsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAdsFlow(dex.Flow[ListAdsInput]):
    """Read one page of ads."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAdsCompleted()
        self._operation = new_list_ads_step(
            step_type="TikTokListAds",
            step_input_type=ListAdsInput,
            annotations={
                "groupId": "tiktok-business",
                "groupLabel": "TikTok",
                "explanation": "Read one page of ads.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TikTokListAdsPython"

    def get_steps(self) -> dex.StepList[ListAdsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
