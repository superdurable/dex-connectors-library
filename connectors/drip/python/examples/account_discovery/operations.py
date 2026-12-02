# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Drip campaign and subscriber Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.drip import (
    CampaignIdentityInput,
    CampaignMetadata,
    CampaignsPage,
    CampaignState,
    CampaignSubscriptionsPage,
    Connection,
    DeletedSubscriber,
    DeleteSubscriberInput,
    ListCampaignsInput,
    ListCampaignSubscribersInput,
    ListSubscribersInput,
    SubscriberCampaignIdentityInput,
    SubscriberIdentityInput,
    SubscriberMetadata,
    SubscribersPage,
    SubscribeToCampaignInput,
    UpsertSubscriberInput,
    new_activate_campaign_step,
    new_delete_subscriber_step,
    new_get_campaign_step,
    new_list_campaign_subscribers_step,
    new_list_campaigns_step,
    new_list_subscriber_campaign_subscriptions_step,
    new_list_subscribers_step,
    new_pause_campaign_step,
    new_remove_subscriber_from_campaign_step,
    new_subscribe_to_campaign_step,
    new_unsubscribe_subscriber_from_all_step,
    new_upsert_subscriber_step,
)

CONNECTION_NAME = "drip"


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the listed result."
class _ListCampaignsCompleted(dex.Step[QueryResult[CampaignsPage]]):
    def get_step_type(self) -> str:
        return "DripListCampaignsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignsFlow(dex.Flow[ListCampaignsInput]):
    """List one page of email series campaign names and statuses."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignsCompleted()
        self._operation = new_list_campaigns_step(
            step_type="DripListCampaigns",
            step_input_type=ListCampaignsInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "List one page of email series campaign names and statuses.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripListCampaignsPython"

    def get_steps(self) -> dex.StepList[ListCampaignsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the found result."
class _GetCampaignCompleted(dex.Step[QueryResult[CampaignMetadata]]):
    def get_step_type(self) -> str:
        return "DripGetCampaignCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignFlow(dex.Flow[CampaignIdentityInput]):
    """Read one email series campaign's identity, name, and status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCampaignCompleted()
        self._operation = new_get_campaign_step(
            step_type="DripGetCampaign",
            step_input_type=CampaignIdentityInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Read one email series campaign's identity, name, and status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripGetCampaignPython"

    def get_steps(self) -> dex.StepList[CampaignIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the active result."
class _ActivateCampaignCompleted(dex.Step[MutationResult[CampaignState]]):
    def get_step_type(self) -> str:
        return "DripActivateCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignState]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ActivateCampaignFlow(dex.Flow[CampaignIdentityInput]):
    """Activate the campaign or confirm that it is already active."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ActivateCampaignCompleted()
        self._operation = new_activate_campaign_step(
            step_type="DripActivateCampaign",
            step_input_type=CampaignIdentityInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Activate the campaign or confirm that it is already active.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            active=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripActivateCampaignPython"

    def get_steps(self) -> dex.StepList[CampaignIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the paused result."
class _PauseCampaignCompleted(dex.Step[MutationResult[CampaignState]]):
    def get_step_type(self) -> str:
        return "DripPauseCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignState]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PauseCampaignFlow(dex.Flow[CampaignIdentityInput]):
    """Pause the campaign or confirm that it is already paused."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PauseCampaignCompleted()
        self._operation = new_pause_campaign_step(
            step_type="DripPauseCampaign",
            step_input_type=CampaignIdentityInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Pause the campaign or confirm that it is already paused.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            paused=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripPauseCampaignPython"

    def get_steps(self) -> dex.StepList[CampaignIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the listed result."
class _ListCampaignSubscribersCompleted(dex.Step[QueryResult[SubscribersPage]]):
    def get_step_type(self) -> str:
        return "DripListCampaignSubscribersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscribersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignSubscribersFlow(dex.Flow[ListCampaignSubscribersInput]):
    """List one bounded page of subscribers in an email series campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignSubscribersCompleted()
        self._operation = new_list_campaign_subscribers_step(
            step_type="DripListCampaignSubscribers",
            step_input_type=ListCampaignSubscribersInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "List one bounded page of subscribers in an email series campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripListCampaignSubscribersPython"

    def get_steps(self) -> dex.StepList[ListCampaignSubscribersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the listed result."
class _ListSubscriberCampaignSubscriptionsCompleted(dex.Step[QueryResult[CampaignSubscriptionsPage]]):
    def get_step_type(self) -> str:
        return "DripListSubscriberCampaignSubscriptionsCompleted"

    def execute(
        self, context: dex.Context, input: QueryResult[CampaignSubscriptionsPage]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriberCampaignSubscriptionsFlow(dex.Flow[SubscriberIdentityInput]):
    """Read one subscriber's email series campaign subscriptions and states."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriberCampaignSubscriptionsCompleted()
        self._operation = new_list_subscriber_campaign_subscriptions_step(
            step_type="DripListSubscriberCampaignSubscriptions",
            step_input_type=SubscriberIdentityInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Read one subscriber's email series campaign subscriptions and states.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripListSubscriberCampaignSubscriptionsPython"

    def get_steps(self) -> dex.StepList[SubscriberIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the subscribed result."
class _SubscribeToCampaignCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "DripSubscribeToCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SubscribeToCampaignFlow(dex.Flow[SubscribeToCampaignInput]):
    """Subscribe an email address with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SubscribeToCampaignCompleted()
        self._operation = new_subscribe_to_campaign_step(
            step_type="DripSubscribeToCampaign",
            step_input_type=SubscribeToCampaignInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Subscribe an email address with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            subscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripSubscribeToCampaignPython"

    def get_steps(self) -> dex.StepList[SubscribeToCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the removed result."
class _RemoveSubscriberFromCampaignCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "DripRemoveSubscriberFromCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveSubscriberFromCampaignFlow(dex.Flow[SubscriberCampaignIdentityInput]):
    """Remove one subscriber from one email series campaign."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveSubscriberFromCampaignCompleted()
        self._operation = new_remove_subscriber_from_campaign_step(
            step_type="DripRemoveSubscriberFromCampaign",
            step_input_type=SubscriberCampaignIdentityInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Remove one subscriber from one email series campaign.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripRemoveSubscriberFromCampaignPython"

    def get_steps(self) -> dex.StepList[SubscriberCampaignIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the unsubscribed result."
class _UnsubscribeSubscriberFromAllCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "DripUnsubscribeSubscriberFromAllCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnsubscribeSubscriberFromAllFlow(dex.Flow[SubscriberIdentityInput]):
    """Ensure a subscriber is unsubscribed from all Drip mailings."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnsubscribeSubscriberFromAllCompleted()
        self._operation = new_unsubscribe_subscriber_from_all_step(
            step_type="DripUnsubscribeSubscriberFromAll",
            step_input_type=SubscriberIdentityInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Ensure a subscriber is unsubscribed from all Drip mailings.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unsubscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripUnsubscribeSubscriberFromAllPython"

    def get_steps(self) -> dex.StepList[SubscriberIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the listed result."
class _ListSubscribersCompleted(dex.Step[QueryResult[SubscribersPage]]):
    def get_step_type(self) -> str:
        return "DripListSubscribersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscribersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscribersFlow(dex.Flow[ListSubscribersInput]):
    """Read one bounded page of subscriber identities and statuses."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscribersCompleted()
        self._operation = new_list_subscribers_step(
            step_type="DripListSubscribers",
            step_input_type=ListSubscribersInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Read one bounded page of subscriber identities and statuses.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripListSubscribersPython"

    def get_steps(self) -> dex.StepList[ListSubscribersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the upserted result."
class _UpsertSubscriberCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "DripUpsertSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertSubscriberFlow(dex.Flow[UpsertSubscriberInput]):
    """Create or update one subscriber by email using Drip's upsert endpoint."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertSubscriberCompleted()
        self._operation = new_upsert_subscriber_step(
            step_type="DripUpsertSubscriber",
            step_input_type=UpsertSubscriberInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Create or update one subscriber by email using Drip's upsert endpoint.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            upserted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripUpsertSubscriberPython"

    def get_steps(self) -> dex.StepList[UpsertSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:drip group-label:"Drip"
# dex:explanation text:"Return the deleted result."
class _DeleteSubscriberCompleted(dex.Step[MutationResult[DeletedSubscriber]]):
    def get_step_type(self) -> str:
        return "DripDeleteSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSubscriber]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSubscriberFlow(dex.Flow[DeleteSubscriberInput]):
    """Permanently delete one subscriber by ID or email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSubscriberCompleted()
        self._operation = new_delete_subscriber_step(
            step_type="DripDeleteSubscriber",
            step_input_type=DeleteSubscriberInput,
            annotations={
                "groupId": "drip",
                "groupLabel": "Drip",
                "explanation": "Permanently delete one subscriber by ID or email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DripDeleteSubscriberPython"

    def get_steps(self) -> dex.StepList[DeleteSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
