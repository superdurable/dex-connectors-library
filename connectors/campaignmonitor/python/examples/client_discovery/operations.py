# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Campaign Monitor campaign, list, segment, and subscriber Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.campaignmonitor import (
    CampaignIdentity,
    CampaignsPage,
    CampaignSummary,
    Connection,
    CreateDraftCampaignInput,
    CreateListInput,
    CreateSegmentInput,
    DeleteCampaignInput,
    DeleteListInput,
    DeleteSegmentInput,
    DeleteSubscriberInput,
    GetCampaignSummaryInput,
    GetListInput,
    GetSegmentInput,
    GetSubscriberInput,
    ListCampaignsInput,
    ListIdentity,
    ListProfile,
    ListSegmentsInput,
    ListSubscriberListsInput,
    ListSubscribersInput,
    SegmentIdentity,
    SegmentProfile,
    SegmentsList,
    SendCampaignInput,
    SendCampaignPreviewInput,
    SubscriberIdentity,
    SubscriberLists,
    SubscriberProfile,
    SubscribersPage,
    UnscheduleCampaignInput,
    UnsubscribeSubscriberInput,
    UpdateListInput,
    UpdateSegmentInput,
    UpdateSubscriberInput,
    UpsertSubscriberInput,
    new_create_draft_campaign_step,
    new_create_list_step,
    new_create_segment_step,
    new_delete_campaign_step,
    new_delete_list_step,
    new_delete_segment_step,
    new_delete_subscriber_step,
    new_get_campaign_summary_step,
    new_get_list_step,
    new_get_segment_step,
    new_get_subscriber_step,
    new_list_campaigns_step,
    new_list_segments_step,
    new_list_subscriber_lists_step,
    new_list_subscribers_step,
    new_send_campaign_preview_step,
    new_send_campaign_step,
    new_unschedule_campaign_step,
    new_unsubscribe_subscriber_step,
    new_update_list_step,
    new_update_segment_step,
    new_update_subscriber_step,
    new_upsert_subscriber_step,
)

CONNECTION_NAME = "campaignmonitor"


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the listed result."
class _ListCampaignsCompleted(dex.Step[QueryResult[CampaignsPage]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorListCampaignsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignsFlow(dex.Flow[ListCampaignsInput]):
    """List draft, scheduled, or sent campaigns for one client."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignsCompleted()
        self._operation = new_list_campaigns_step(
            step_type="CampaignMonitorListCampaigns",
            step_input_type=ListCampaignsInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "List draft, scheduled, or sent campaigns for one client.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorListCampaignsPython"

    def get_steps(self) -> dex.StepList[ListCampaignsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the found result."
class _GetCampaignSummaryCompleted(dex.Step[QueryResult[CampaignSummary]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorGetCampaignSummaryCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCampaignSummaryFlow(dex.Flow[GetCampaignSummaryInput]):
    """Read sent campaign result counts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCampaignSummaryCompleted()
        self._operation = new_get_campaign_summary_step(
            step_type="CampaignMonitorGetCampaignSummary",
            step_input_type=GetCampaignSummaryInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Read sent campaign result counts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorGetCampaignSummaryPython"

    def get_steps(self) -> dex.StepList[GetCampaignSummaryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the created result."
class _CreateDraftCampaignCompleted(dex.Step[MutationResult[CampaignIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorCreateDraftCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDraftCampaignFlow(dex.Flow[CreateDraftCampaignInput]):
    """Create a draft campaign with hosted HTML and selected recipients."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDraftCampaignCompleted()
        self._operation = new_create_draft_campaign_step(
            step_type="CampaignMonitorCreateDraftCampaign",
            step_input_type=CreateDraftCampaignInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Create a draft campaign with hosted HTML and selected recipients.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorCreateDraftCampaignPython"

    def get_steps(self) -> dex.StepList[CreateDraftCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the sent result."
class _SendCampaignCompleted(dex.Step[MutationResult[CampaignIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorSendCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendCampaignFlow(dex.Flow[SendCampaignInput]):
    """Send or schedule an existing draft campaign in the client's timezone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendCampaignCompleted()
        self._operation = new_send_campaign_step(
            step_type="CampaignMonitorSendCampaign",
            step_input_type=SendCampaignInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Send or schedule an existing draft campaign in the client's timezone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorSendCampaignPython"

    def get_steps(self) -> dex.StepList[SendCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the sent result."
class _SendCampaignPreviewCompleted(dex.Step[MutationResult[CampaignIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorSendCampaignPreviewCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendCampaignPreviewFlow(dex.Flow[SendCampaignPreviewInput]):
    """Send a draft campaign preview to selected addresses."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendCampaignPreviewCompleted()
        self._operation = new_send_campaign_preview_step(
            step_type="CampaignMonitorSendCampaignPreview",
            step_input_type=SendCampaignPreviewInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Send a draft campaign preview to selected addresses.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorSendCampaignPreviewPython"

    def get_steps(self) -> dex.StepList[SendCampaignPreviewInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the unscheduled result."
class _UnscheduleCampaignCompleted(dex.Step[MutationResult[CampaignIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorUnscheduleCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnscheduleCampaignFlow(dex.Flow[UnscheduleCampaignInput]):
    """Move a scheduled campaign back to drafts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnscheduleCampaignCompleted()
        self._operation = new_unschedule_campaign_step(
            step_type="CampaignMonitorUnscheduleCampaign",
            step_input_type=UnscheduleCampaignInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Move a scheduled campaign back to drafts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unscheduled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorUnscheduleCampaignPython"

    def get_steps(self) -> dex.StepList[UnscheduleCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the deleted result."
class _DeleteCampaignCompleted(dex.Step[MutationResult[CampaignIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorDeleteCampaignCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CampaignIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCampaignFlow(dex.Flow[DeleteCampaignInput]):
    """Delete a campaign by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCampaignCompleted()
        self._operation = new_delete_campaign_step(
            step_type="CampaignMonitorDeleteCampaign",
            step_input_type=DeleteCampaignInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Delete a campaign by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorDeleteCampaignPython"

    def get_steps(self) -> dex.StepList[DeleteCampaignInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the listed result."
class _ListSegmentsCompleted(dex.Step[QueryResult[SegmentsList]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorListSegmentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SegmentsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSegmentsFlow(dex.Flow[ListSegmentsInput]):
    """List segment IDs and names for one subscriber list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSegmentsCompleted()
        self._operation = new_list_segments_step(
            step_type="CampaignMonitorListSegments",
            step_input_type=ListSegmentsInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "List segment IDs and names for one subscriber list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorListSegmentsPython"

    def get_steps(self) -> dex.StepList[ListSegmentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the found result."
class _GetSegmentCompleted(dex.Step[QueryResult[SegmentProfile]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorGetSegmentCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SegmentProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSegmentFlow(dex.Flow[GetSegmentInput]):
    """Read a segment's title, list, rules, and active count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSegmentCompleted()
        self._operation = new_get_segment_step(
            step_type="CampaignMonitorGetSegment",
            step_input_type=GetSegmentInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Read a segment's title, list, rules, and active count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorGetSegmentPython"

    def get_steps(self) -> dex.StepList[GetSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the created result."
class _CreateSegmentCompleted(dex.Step[MutationResult[SegmentIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorCreateSegmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SegmentIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSegmentFlow(dex.Flow[CreateSegmentInput]):
    """Create a segment with optional rule groups."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSegmentCompleted()
        self._operation = new_create_segment_step(
            step_type="CampaignMonitorCreateSegment",
            step_input_type=CreateSegmentInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Create a segment with optional rule groups.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorCreateSegmentPython"

    def get_steps(self) -> dex.StepList[CreateSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the updated result."
class _UpdateSegmentCompleted(dex.Step[MutationResult[SegmentIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorUpdateSegmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SegmentIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSegmentFlow(dex.Flow[UpdateSegmentInput]):
    """Replace a segment's title and optionally its complete rule groups."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSegmentCompleted()
        self._operation = new_update_segment_step(
            step_type="CampaignMonitorUpdateSegment",
            step_input_type=UpdateSegmentInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Replace a segment's title and optionally its complete rule groups.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorUpdateSegmentPython"

    def get_steps(self) -> dex.StepList[UpdateSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the deleted result."
class _DeleteSegmentCompleted(dex.Step[MutationResult[SegmentIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorDeleteSegmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SegmentIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSegmentFlow(dex.Flow[DeleteSegmentInput]):
    """Delete one segment by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSegmentCompleted()
        self._operation = new_delete_segment_step(
            step_type="CampaignMonitorDeleteSegment",
            step_input_type=DeleteSegmentInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Delete one segment by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorDeleteSegmentPython"

    def get_steps(self) -> dex.StepList[DeleteSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the found result."
class _GetListCompleted(dex.Step[QueryResult[ListProfile]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorGetListCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetListFlow(dex.Flow[GetListInput]):
    """Read one subscriber list's settings."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetListCompleted()
        self._operation = new_get_list_step(
            step_type="CampaignMonitorGetList",
            step_input_type=GetListInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Read one subscriber list's settings.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorGetListPython"

    def get_steps(self) -> dex.StepList[GetListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the created result."
class _CreateListCompleted(dex.Step[MutationResult[ListIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorCreateListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ListIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateListFlow(dex.Flow[CreateListInput]):
    """Create a subscriber list for one client."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateListCompleted()
        self._operation = new_create_list_step(
            step_type="CampaignMonitorCreateList",
            step_input_type=CreateListInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Create a subscriber list for one client.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorCreateListPython"

    def get_steps(self) -> dex.StepList[CreateListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the updated result."
class _UpdateListCompleted(dex.Step[MutationResult[ListIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorUpdateListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ListIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateListFlow(dex.Flow[UpdateListInput]):
    """Replace one list's basic settings without suppression-list scrubbing."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateListCompleted()
        self._operation = new_update_list_step(
            step_type="CampaignMonitorUpdateList",
            step_input_type=UpdateListInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Replace one list's basic settings without suppression-list scrubbing.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorUpdateListPython"

    def get_steps(self) -> dex.StepList[UpdateListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the deleted result."
class _DeleteListCompleted(dex.Step[MutationResult[ListIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorDeleteListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ListIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteListFlow(dex.Flow[DeleteListInput]):
    """Delete one subscriber list by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteListCompleted()
        self._operation = new_delete_list_step(
            step_type="CampaignMonitorDeleteList",
            step_input_type=DeleteListInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Delete one subscriber list by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorDeleteListPython"

    def get_steps(self) -> dex.StepList[DeleteListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the listed result."
class _ListSubscribersCompleted(dex.Step[QueryResult[SubscribersPage]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorListSubscribersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscribersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscribersFlow(dex.Flow[ListSubscribersInput]):
    """List one page of subscribers in a selected list state."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscribersCompleted()
        self._operation = new_list_subscribers_step(
            step_type="CampaignMonitorListSubscribers",
            step_input_type=ListSubscribersInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "List one page of subscribers in a selected list state.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorListSubscribersPython"

    def get_steps(self) -> dex.StepList[ListSubscribersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the listed result."
class _ListSubscriberListsCompleted(dex.Step[QueryResult[SubscriberLists]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorListSubscriberListsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriberLists]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriberListsFlow(dex.Flow[ListSubscriberListsInput]):
    """List subscriber list IDs and names for one client."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriberListsCompleted()
        self._operation = new_list_subscriber_lists_step(
            step_type="CampaignMonitorListSubscriberLists",
            step_input_type=ListSubscriberListsInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "List subscriber list IDs and names for one client.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorListSubscriberListsPython"

    def get_steps(self) -> dex.StepList[ListSubscriberListsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the found result."
class _GetSubscriberCompleted(dex.Step[QueryResult[SubscriberProfile]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorGetSubscriberCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriberProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubscriberFlow(dex.Flow[GetSubscriberInput]):
    """Read one subscriber's email, name, and state."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubscriberCompleted()
        self._operation = new_get_subscriber_step(
            step_type="CampaignMonitorGetSubscriber",
            step_input_type=GetSubscriberInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Read one subscriber's email, name, and state.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorGetSubscriberPython"

    def get_steps(self) -> dex.StepList[GetSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the saved result."
class _UpsertSubscriberCompleted(dex.Step[MutationResult[SubscriberIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorUpsertSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertSubscriberFlow(dex.Flow[UpsertSubscriberInput]):
    """Add a subscriber or replace the existing subscriber's name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertSubscriberCompleted()
        self._operation = new_upsert_subscriber_step(
            step_type="CampaignMonitorUpsertSubscriber",
            step_input_type=UpsertSubscriberInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Add a subscriber or replace the existing subscriber's name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            saved=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorUpsertSubscriberPython"

    def get_steps(self) -> dex.StepList[UpsertSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the updated result."
class _UpdateSubscriberCompleted(dex.Step[MutationResult[SubscriberIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorUpdateSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSubscriberFlow(dex.Flow[UpdateSubscriberInput]):
    """Replace one existing subscriber's name without resubscribing."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSubscriberCompleted()
        self._operation = new_update_subscriber_step(
            step_type="CampaignMonitorUpdateSubscriber",
            step_input_type=UpdateSubscriberInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Replace one existing subscriber's name without resubscribing.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorUpdateSubscriberPython"

    def get_steps(self) -> dex.StepList[UpdateSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the deleted result."
class _DeleteSubscriberCompleted(dex.Step[MutationResult[SubscriberIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorDeleteSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSubscriberFlow(dex.Flow[DeleteSubscriberInput]):
    """Mark one active subscriber deleted in a list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSubscriberCompleted()
        self._operation = new_delete_subscriber_step(
            step_type="CampaignMonitorDeleteSubscriber",
            step_input_type=DeleteSubscriberInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Mark one active subscriber deleted in a list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorDeleteSubscriberPython"

    def get_steps(self) -> dex.StepList[DeleteSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
# dex:explanation text:"Return the unsubscribed result."
class _UnsubscribeSubscriberCompleted(dex.Step[MutationResult[SubscriberIdentity]]):
    def get_step_type(self) -> str:
        return "CampaignMonitorUnsubscribeSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnsubscribeSubscriberFlow(dex.Flow[UnsubscribeSubscriberInput]):
    """Unsubscribe one active subscriber and apply the list's suppression policy."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnsubscribeSubscriberCompleted()
        self._operation = new_unsubscribe_subscriber_step(
            step_type="CampaignMonitorUnsubscribeSubscriber",
            step_input_type=UnsubscribeSubscriberInput,
            annotations={
                "groupId": "campaignmonitor",
                "groupLabel": "CampaignMonitor",
                "explanation": "Unsubscribe one active subscriber and apply the list's suppression policy.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unsubscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CampaignMonitorUnsubscribeSubscriberPython"

    def get_steps(self) -> dex.StepList[UnsubscribeSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
