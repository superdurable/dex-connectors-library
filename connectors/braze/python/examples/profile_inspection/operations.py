# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Braze read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.braze import (
    CampaignsList,
    CanvasesList,
    Connection,
    DeleteUserProfileInput,
    ListCampaignsInput,
    ListCanvasesInput,
    ListSegmentsInput,
    SegmentsList,
    TargetedSendResult,
    TriggerCampaignSendInput,
    TriggerCanvasSendInput,
    UpdateUserProfileInput,
    UserDeleteResult,
    UserWriteResult,
    new_delete_user_profile_step,
    new_list_campaigns_step,
    new_list_canvases_step,
    new_list_segments_step,
    new_trigger_campaign_send_step,
    new_trigger_canvas_send_step,
    new_update_user_profile_step,
)

CONNECTION_NAME = "braze"


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the accepted result."
class _UpdateUserProfileCompleted(dex.Step[MutationResult[UserWriteResult]]):
    def get_step_type(self) -> str:
        return "BrazeUpdateUserProfileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateUserProfileFlow(dex.Flow[UpdateUserProfileInput]):
    """Submit absolute attributes for one Braze profile."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateUserProfileCompleted()
        self._operation = new_update_user_profile_step(
            step_type="BrazeUpdateUserProfile",
            step_input_type=UpdateUserProfileInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "Submit absolute attributes for one Braze profile.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            accepted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeUpdateUserProfilePython"

    def get_steps(self) -> dex.StepList[UpdateUserProfileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the deleted result."
class _DeleteUserProfileCompleted(dex.Step[MutationResult[UserDeleteResult]]):
    def get_step_type(self) -> str:
        return "BrazeDeleteUserProfileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserDeleteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteUserProfileFlow(dex.Flow[DeleteUserProfileInput]):
    """Queue deletion of one Braze profile."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteUserProfileCompleted()
        self._operation = new_delete_user_profile_step(
            step_type="BrazeDeleteUserProfile",
            step_input_type=DeleteUserProfileInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "Queue deletion of one Braze profile.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeDeleteUserProfilePython"

    def get_steps(self) -> dex.StepList[DeleteUserProfileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the listed result."
class _ListCampaignsCompleted(dex.Step[QueryResult[CampaignsList]]):
    def get_step_type(self) -> str:
        return "BrazeListCampaignsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CampaignsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCampaignsFlow(dex.Flow[ListCampaignsInput]):
    """List one page of Braze campaign identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCampaignsCompleted()
        self._operation = new_list_campaigns_step(
            step_type="BrazeListCampaigns",
            step_input_type=ListCampaignsInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "List one page of Braze campaign identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeListCampaignsPython"

    def get_steps(self) -> dex.StepList[ListCampaignsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the listed result."
class _ListCanvasesCompleted(dex.Step[QueryResult[CanvasesList]]):
    def get_step_type(self) -> str:
        return "BrazeListCanvasesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CanvasesList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCanvasesFlow(dex.Flow[ListCanvasesInput]):
    """List one page of Braze Canvas identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCanvasesCompleted()
        self._operation = new_list_canvases_step(
            step_type="BrazeListCanvases",
            step_input_type=ListCanvasesInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "List one page of Braze Canvas identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeListCanvasesPython"

    def get_steps(self) -> dex.StepList[ListCanvasesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the listed result."
class _ListSegmentsCompleted(dex.Step[QueryResult[SegmentsList]]):
    def get_step_type(self) -> str:
        return "BrazeListSegmentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SegmentsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSegmentsFlow(dex.Flow[ListSegmentsInput]):
    """List one page of Braze segment identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSegmentsCompleted()
        self._operation = new_list_segments_step(
            step_type="BrazeListSegments",
            step_input_type=ListSegmentsInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "List one page of Braze segment identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeListSegmentsPython"

    def get_steps(self) -> dex.StepList[ListSegmentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the sent result."
class _TriggerCampaignSendCompleted(dex.Step[MutationResult[TargetedSendResult]]):
    def get_step_type(self) -> str:
        return "BrazeTriggerCampaignSendCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TargetedSendResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TriggerCampaignSendFlow(dex.Flow[TriggerCampaignSendInput]):
    """Dispatch one Braze campaign to an existing user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TriggerCampaignSendCompleted()
        self._operation = new_trigger_campaign_send_step(
            step_type="BrazeTriggerCampaignSend",
            step_input_type=TriggerCampaignSendInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "Dispatch one Braze campaign to an existing user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeTriggerCampaignSendPython"

    def get_steps(self) -> dex.StepList[TriggerCampaignSendInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braze group-label:"Braze"
# dex:explanation text:"Return the sent result."
class _TriggerCanvasSendCompleted(dex.Step[MutationResult[TargetedSendResult]]):
    def get_step_type(self) -> str:
        return "BrazeTriggerCanvasSendCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TargetedSendResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TriggerCanvasSendFlow(dex.Flow[TriggerCanvasSendInput]):
    """Dispatch one Braze Canvas to an existing user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TriggerCanvasSendCompleted()
        self._operation = new_trigger_canvas_send_step(
            step_type="BrazeTriggerCanvasSend",
            step_input_type=TriggerCanvasSendInput,
            annotations={
                "groupId": "braze",
                "groupLabel": "Braze",
                "explanation": "Dispatch one Braze Canvas to an existing user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrazeTriggerCanvasSendPython"

    def get_steps(self) -> dex.StepList[TriggerCanvasSendInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
