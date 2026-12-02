# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable MicrosoftAdvertising management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.microsoft_advertising import (
    AdGroupMutationResult,
    AdGroupsPage,
    AdGroupSummary,
    AdMutationResult,
    AdsPage,
    AdSummary,
    CampaignMutationResult,
    CampaignSummary,
    Connection,
    CreateAdGroupInput,
    CreateCampaignInput,
    CreateKeywordInput,
    CreateResponsiveSearchAdInput,
    DeleteAdGroupInput,
    DeleteAdInput,
    DeleteCampaignInput,
    DeleteKeywordInput,
    GetAdGroupInput,
    GetAdInput,
    GetCampaignInput,
    GetKeywordInput,
    KeywordMutationResult,
    KeywordsPage,
    KeywordSummary,
    ListAdGroupsInput,
    ListAdsInput,
    ListKeywordsInput,
    UpdateAdGroupInput,
    UpdateAdInput,
    UpdateCampaignInput,
    UpdateKeywordInput,
    new_create_ad_group_step,
    new_create_campaign_step,
    new_create_keyword_step,
    new_create_responsive_search_ad_step,
    new_delete_ad_group_step,
    new_delete_ad_step,
    new_delete_campaign_step,
    new_delete_keyword_step,
    new_get_ad_group_step,
    new_get_ad_step,
    new_get_campaign_step,
    new_get_keyword_step,
    new_list_ad_groups_step,
    new_list_ads_step,
    new_list_keywords_step,
    new_update_ad_group_step,
    new_update_ad_step,
    new_update_campaign_step,
    new_update_keyword_step,
)

CONNECTION_NAME = "microsoft-advertising"


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the listed result."
class _ListAdsCompleted(dex.Step[QueryResult[AdsPage]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingListAdsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAdsFlow(dex.Flow[ListAdsInput]):
    """List responsive search ads in one ad group."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAdsCompleted()
        self._operation = new_list_ads_step(
            step_type="MicrosoftAdvertisingListAds",
            step_input_type=ListAdsInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "List responsive search ads in one ad group.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingListAdsPython"

    def get_steps(self) -> dex.StepList[ListAdsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the found result."
class _GetAdCompleted(dex.Step[QueryResult[AdSummary]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingGetAdCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAdFlow(dex.Flow[GetAdInput]):
    """Read one responsive search ad by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAdCompleted()
        self._operation = new_get_ad_step(
            step_type="MicrosoftAdvertisingGetAd",
            step_input_type=GetAdInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Read one responsive search ad by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingGetAdPython"

    def get_steps(self) -> dex.StepList[GetAdInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the created result."
class _CreateResponsiveSearchAdCompleted(dex.Step[MutationResult[AdMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingCreateResponsiveSearchAdCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateResponsiveSearchAdFlow(dex.Flow[CreateResponsiveSearchAdInput]):
    """Create one paused responsive search ad."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateResponsiveSearchAdCompleted()
        self._operation = new_create_responsive_search_ad_step(
            step_type="MicrosoftAdvertisingCreateResponsiveSearchAd",
            step_input_type=CreateResponsiveSearchAdInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Create one paused responsive search ad.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingCreateResponsiveSearchAdPython"

    def get_steps(self) -> dex.StepList[CreateResponsiveSearchAdInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the updated result."
class _UpdateAdCompleted(dex.Step[MutationResult[AdMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingUpdateAdCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAdFlow(dex.Flow[UpdateAdInput]):
    """Replace an ad's serving status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAdCompleted()
        self._operation = new_update_ad_step(
            step_type="MicrosoftAdvertisingUpdateAd",
            step_input_type=UpdateAdInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Replace an ad's serving status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingUpdateAdPython"

    def get_steps(self) -> dex.StepList[UpdateAdInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the deleted result."
class _DeleteAdCompleted(dex.Step[MutationResult[AdMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingDeleteAdCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAdFlow(dex.Flow[DeleteAdInput]):
    """Delete one ad by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAdCompleted()
        self._operation = new_delete_ad_step(
            step_type="MicrosoftAdvertisingDeleteAd",
            step_input_type=DeleteAdInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Delete one ad by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingDeleteAdPython"

    def get_steps(self) -> dex.StepList[DeleteAdInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the listed result."
class _ListKeywordsCompleted(dex.Step[QueryResult[KeywordsPage]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingListKeywordsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[KeywordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListKeywordsFlow(dex.Flow[ListKeywordsInput]):
    """List keywords in one ad group."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListKeywordsCompleted()
        self._operation = new_list_keywords_step(
            step_type="MicrosoftAdvertisingListKeywords",
            step_input_type=ListKeywordsInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "List keywords in one ad group.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingListKeywordsPython"

    def get_steps(self) -> dex.StepList[ListKeywordsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the found result."
class _GetKeywordCompleted(dex.Step[QueryResult[KeywordSummary]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingGetKeywordCompleted"

    def execute(self, context: dex.Context, input: QueryResult[KeywordSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetKeywordFlow(dex.Flow[GetKeywordInput]):
    """Read one keyword by ID in an ad group."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetKeywordCompleted()
        self._operation = new_get_keyword_step(
            step_type="MicrosoftAdvertisingGetKeyword",
            step_input_type=GetKeywordInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Read one keyword by ID in an ad group.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingGetKeywordPython"

    def get_steps(self) -> dex.StepList[GetKeywordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the created result."
class _CreateKeywordCompleted(dex.Step[MutationResult[KeywordMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingCreateKeywordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[KeywordMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateKeywordFlow(dex.Flow[CreateKeywordInput]):
    """Create one paused keyword in an ad group."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateKeywordCompleted()
        self._operation = new_create_keyword_step(
            step_type="MicrosoftAdvertisingCreateKeyword",
            step_input_type=CreateKeywordInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Create one paused keyword in an ad group.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingCreateKeywordPython"

    def get_steps(self) -> dex.StepList[CreateKeywordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the updated result."
class _UpdateKeywordCompleted(dex.Step[MutationResult[KeywordMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingUpdateKeywordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[KeywordMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateKeywordFlow(dex.Flow[UpdateKeywordInput]):
    """Replace one keyword's status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateKeywordCompleted()
        self._operation = new_update_keyword_step(
            step_type="MicrosoftAdvertisingUpdateKeyword",
            step_input_type=UpdateKeywordInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Replace one keyword's status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingUpdateKeywordPython"

    def get_steps(self) -> dex.StepList[UpdateKeywordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the deleted result."
class _DeleteKeywordCompleted(dex.Step[MutationResult[KeywordMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingDeleteKeywordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[KeywordMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteKeywordFlow(dex.Flow[DeleteKeywordInput]):
    """Delete one keyword by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteKeywordCompleted()
        self._operation = new_delete_keyword_step(
            step_type="MicrosoftAdvertisingDeleteKeyword",
            step_input_type=DeleteKeywordInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Delete one keyword by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingDeleteKeywordPython"

    def get_steps(self) -> dex.StepList[DeleteKeywordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the listed result."
class _ListAdGroupsCompleted(dex.Step[QueryResult[AdGroupsPage]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingListAdGroupsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdGroupsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAdGroupsFlow(dex.Flow[ListAdGroupsInput]):
    """List ad groups in one campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAdGroupsCompleted()
        self._operation = new_list_ad_groups_step(
            step_type="MicrosoftAdvertisingListAdGroups",
            step_input_type=ListAdGroupsInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "List ad groups in one campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingListAdGroupsPython"

    def get_steps(self) -> dex.StepList[ListAdGroupsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the found result."
class _GetAdGroupCompleted(dex.Step[QueryResult[AdGroupSummary]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingGetAdGroupCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AdGroupSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAdGroupFlow(dex.Flow[GetAdGroupInput]):
    """Read one ad group in a campaign by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAdGroupCompleted()
        self._operation = new_get_ad_group_step(
            step_type="MicrosoftAdvertisingGetAdGroup",
            step_input_type=GetAdGroupInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Read one ad group in a campaign by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingGetAdGroupPython"

    def get_steps(self) -> dex.StepList[GetAdGroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the created result."
class _CreateAdGroupCompleted(dex.Step[MutationResult[AdGroupMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingCreateAdGroupCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdGroupMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAdGroupFlow(dex.Flow[CreateAdGroupInput]):
    """Create a paused ad group with a unique name within its campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAdGroupCompleted()
        self._operation = new_create_ad_group_step(
            step_type="MicrosoftAdvertisingCreateAdGroup",
            step_input_type=CreateAdGroupInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Create a paused ad group with a unique name within its campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingCreateAdGroupPython"

    def get_steps(self) -> dex.StepList[CreateAdGroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the updated result."
class _UpdateAdGroupCompleted(dex.Step[MutationResult[AdGroupMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingUpdateAdGroupCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdGroupMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAdGroupFlow(dex.Flow[UpdateAdGroupInput]):
    """Replace an ad group's name or status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAdGroupCompleted()
        self._operation = new_update_ad_group_step(
            step_type="MicrosoftAdvertisingUpdateAdGroup",
            step_input_type=UpdateAdGroupInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Replace an ad group's name or status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingUpdateAdGroupPython"

    def get_steps(self) -> dex.StepList[UpdateAdGroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the deleted result."
class _DeleteAdGroupCompleted(dex.Step[MutationResult[AdGroupMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingDeleteAdGroupCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AdGroupMutationResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAdGroupFlow(dex.Flow[DeleteAdGroupInput]):
    """Delete one ad group in its campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAdGroupCompleted()
        self._operation = new_delete_ad_group_step(
            step_type="MicrosoftAdvertisingDeleteAdGroup",
            step_input_type=DeleteAdGroupInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Delete one ad group in its campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingDeleteAdGroupPython"

    def get_steps(self) -> dex.StepList[DeleteAdGroupInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the found result."
class _GetCampaignCompleted(dex.Step[QueryResult[CampaignSummary]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingGetCampaignCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignFlow(dex.Flow[GetCampaignInput]):
    """Read one campaign by ID in an account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCampaignCompleted()
        self._operation = new_get_campaign_step(
            step_type="MicrosoftAdvertisingGetCampaign",
            step_input_type=GetCampaignInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Read one campaign by ID in an account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingGetCampaignPython"

    def get_steps(self) -> dex.StepList[GetCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the created result."
class _CreateCampaignCompleted(dex.Step[MutationResult[CampaignMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingCreateCampaignCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[CampaignMutationResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCampaignFlow(dex.Flow[CreateCampaignInput]):
    """Create one paused search campaign with its daily budget."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCampaignCompleted()
        self._operation = new_create_campaign_step(
            step_type="MicrosoftAdvertisingCreateCampaign",
            step_input_type=CreateCampaignInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Create one paused search campaign with its daily budget.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingCreateCampaignPython"

    def get_steps(self) -> dex.StepList[CreateCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the updated result."
class _UpdateCampaignCompleted(dex.Step[MutationResult[CampaignMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingUpdateCampaignCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[CampaignMutationResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCampaignFlow(dex.Flow[UpdateCampaignInput]):
    """Set a campaign name, status, or daily budget."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCampaignCompleted()
        self._operation = new_update_campaign_step(
            step_type="MicrosoftAdvertisingUpdateCampaign",
            step_input_type=UpdateCampaignInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Set a campaign name, status, or daily budget.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingUpdateCampaignPython"

    def get_steps(self) -> dex.StepList[UpdateCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
# dex:explanation text:"Return the deleted result."
class _DeleteCampaignCompleted(dex.Step[MutationResult[CampaignMutationResult]]):
    def get_step_type(self) -> str:
        return "MicrosoftAdvertisingDeleteCampaignCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[CampaignMutationResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCampaignFlow(dex.Flow[DeleteCampaignInput]):
    """Delete one campaign by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCampaignCompleted()
        self._operation = new_delete_campaign_step(
            step_type="MicrosoftAdvertisingDeleteCampaign",
            step_input_type=DeleteCampaignInput,
            annotations={
                "groupId": "microsoft-advertising",
                "groupLabel": "Microsoft Advertising",
                "explanation": "Delete one campaign by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MicrosoftAdvertisingDeleteCampaignPython"

    def get_steps(self) -> dex.StepList[DeleteCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
