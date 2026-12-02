# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CampaignIdentity, CampaignsList, CanvasIdentity, CanvasesList, DeleteUserProfileInput, GetUserProfileInput, ListCampaignsInput, ListCanvasesInput, ListSegmentsInput, SegmentIdentity, SegmentsList, TargetedSendResult, TriggerCampaignSendInput, TriggerCanvasSendInput, UpdateUserProfileInput, UserDeleteResult, UserProfile, UserWriteResult
from .definitions import CONNECTOR_ID, ACCEPTED, DEFECT, DELETED, DELETE_USER_PROFILE_DEFINITION, FOUND, GET_USER_PROFILE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CAMPAIGNS_DEFINITION, LIST_CANVASES_DEFINITION, LIST_SEGMENTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SENT, TRIGGER_CAMPAIGN_SEND_DEFINITION, TRIGGER_CANVAS_SEND_DEFINITION, UNCERTAIN, UPDATE_USER_PROFILE_DEFINITION

def get_user_profile_found(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_profile_found, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_not_found(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_profile_not_found, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_provider_rejected(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_profile_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_invalid_response(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_profile_invalid_response, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_defect(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_profile_defect, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_retry(failure: Failure, after_seconds: float = 0) -> Case[UserProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_user_profile_retry, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_found_default() -> Case[UserProfile]:
    return Case.branch_result(FOUND, UserProfile(external_id='sample-user-1', braze_id='sample-braze-1', first_name='Avery', last_name='Reader', email='reader@example.com'))

setattr(get_user_profile_found_default, '__module__', "dex_connectors.braze.brazemock")

def get_user_profile_user_missing() -> Case[UserProfile]:
    return Case.branch_result(NOT_FOUND, UserProfile(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getUserProfile", "Braze did not find the user."))

setattr(get_user_profile_user_missing, '__module__', "dex_connectors.braze.brazemock")

def update_user_profile_accepted(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(ACCEPTED, value, failure)

setattr(update_user_profile_accepted, '__module__', "dex_connectors.braze.brazemock")

def update_user_profile_provider_rejected(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_user_profile_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def update_user_profile_invalid_response(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_user_profile_invalid_response, '__module__', "dex_connectors.braze.brazemock")

def update_user_profile_defect(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_user_profile_defect, '__module__', "dex_connectors.braze.brazemock")

def update_user_profile_retry(failure: Failure, after_seconds: float = 0) -> Case[UserWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_user_profile_retry, '__module__', "dex_connectors.braze.brazemock")

def update_user_profile_accepted_default() -> Case[UserWriteResult]:
    return Case.branch_result(ACCEPTED, UserWriteResult(external_id='sample-user-1'))

setattr(update_user_profile_accepted_default, '__module__', "dex_connectors.braze.brazemock")

def delete_user_profile_deleted(value: UserDeleteResult, failure: Failure | None = None) -> Case[UserDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_user_profile_deleted, '__module__', "dex_connectors.braze.brazemock")

def delete_user_profile_provider_rejected(value: UserDeleteResult, failure: Failure | None = None) -> Case[UserDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_user_profile_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def delete_user_profile_invalid_response(value: UserDeleteResult, failure: Failure | None = None) -> Case[UserDeleteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_user_profile_invalid_response, '__module__', "dex_connectors.braze.brazemock")

def delete_user_profile_defect(value: UserDeleteResult, failure: Failure | None = None) -> Case[UserDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_user_profile_defect, '__module__', "dex_connectors.braze.brazemock")

def delete_user_profile_retry(failure: Failure, after_seconds: float = 0) -> Case[UserDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_user_profile_retry, '__module__', "dex_connectors.braze.brazemock")

def delete_user_profile_deleted_default() -> Case[UserDeleteResult]:
    return Case.branch_result(DELETED, UserDeleteResult(external_id='sample-user-1', deleted=1))

setattr(delete_user_profile_deleted_default, '__module__', "dex_connectors.braze.brazemock")

def list_campaigns_listed(value: CampaignsList, failure: Failure | None = None) -> Case[CampaignsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.braze.brazemock")

def list_campaigns_provider_rejected(value: CampaignsList, failure: Failure | None = None) -> Case[CampaignsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def list_campaigns_invalid_response(value: CampaignsList, failure: Failure | None = None) -> Case[CampaignsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.braze.brazemock")

def list_campaigns_defect(value: CampaignsList, failure: Failure | None = None) -> Case[CampaignsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.braze.brazemock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsList]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.braze.brazemock")

def list_campaigns_listed_default() -> Case[CampaignsList]:
    return Case.branch_result(LISTED, CampaignsList(campaigns=(CampaignIdentity(id='sample-campaign-1', name='Sample campaign'),)))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.braze.brazemock")

def list_canvases_listed(value: CanvasesList, failure: Failure | None = None) -> Case[CanvasesList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_canvases_listed, '__module__', "dex_connectors.braze.brazemock")

def list_canvases_provider_rejected(value: CanvasesList, failure: Failure | None = None) -> Case[CanvasesList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_canvases_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def list_canvases_invalid_response(value: CanvasesList, failure: Failure | None = None) -> Case[CanvasesList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_canvases_invalid_response, '__module__', "dex_connectors.braze.brazemock")

def list_canvases_defect(value: CanvasesList, failure: Failure | None = None) -> Case[CanvasesList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_canvases_defect, '__module__', "dex_connectors.braze.brazemock")

def list_canvases_retry(failure: Failure, after_seconds: float = 0) -> Case[CanvasesList]:
    return Case.retry(failure, after_seconds)

setattr(list_canvases_retry, '__module__', "dex_connectors.braze.brazemock")

def list_canvases_listed_default() -> Case[CanvasesList]:
    return Case.branch_result(LISTED, CanvasesList(canvases=(CanvasIdentity(id='sample-canvas-1', name='Sample Canvas'),)))

setattr(list_canvases_listed_default, '__module__', "dex_connectors.braze.brazemock")

def list_segments_listed(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_segments_listed, '__module__', "dex_connectors.braze.brazemock")

def list_segments_provider_rejected(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_segments_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def list_segments_invalid_response(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_segments_invalid_response, '__module__', "dex_connectors.braze.brazemock")

def list_segments_defect(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_segments_defect, '__module__', "dex_connectors.braze.brazemock")

def list_segments_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentsList]:
    return Case.retry(failure, after_seconds)

setattr(list_segments_retry, '__module__', "dex_connectors.braze.brazemock")

def list_segments_listed_default() -> Case[SegmentsList]:
    return Case.branch_result(LISTED, SegmentsList(segments=(SegmentIdentity(id='sample-segment-1', name='Sample segment', analytics_tracking_enabled=True),)))

setattr(list_segments_listed_default, '__module__', "dex_connectors.braze.brazemock")

def trigger_campaign_send_sent(value: TargetedSendResult, failure: Failure | None = None) -> Case[TargetedSendResult]:
    return Case.branch_result(SENT, value, failure)

setattr(trigger_campaign_send_sent, '__module__', "dex_connectors.braze.brazemock")

def trigger_campaign_send_provider_rejected(value: TargetedSendResult, failure: Failure | None = None) -> Case[TargetedSendResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trigger_campaign_send_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def trigger_campaign_send_defect(value: TargetedSendResult, failure: Failure | None = None) -> Case[TargetedSendResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trigger_campaign_send_defect, '__module__', "dex_connectors.braze.brazemock")

def trigger_campaign_send_uncertain(value: TargetedSendResult, failure: Failure) -> Case[TargetedSendResult]:
    return Case.uncertain(value, failure)

setattr(trigger_campaign_send_uncertain, '__module__', "dex_connectors.braze.brazemock")

def trigger_campaign_send_retry(failure: Failure, after_seconds: float = 0) -> Case[TargetedSendResult]:
    return Case.retry(failure, after_seconds)

setattr(trigger_campaign_send_retry, '__module__', "dex_connectors.braze.brazemock")

def trigger_campaign_send_sent_default() -> Case[TargetedSendResult]:
    return Case.branch_result(SENT, TargetedSendResult(dispatch_id='sample-dispatch-1'))

setattr(trigger_campaign_send_sent_default, '__module__', "dex_connectors.braze.brazemock")

def trigger_canvas_send_sent(value: TargetedSendResult, failure: Failure | None = None) -> Case[TargetedSendResult]:
    return Case.branch_result(SENT, value, failure)

setattr(trigger_canvas_send_sent, '__module__', "dex_connectors.braze.brazemock")

def trigger_canvas_send_provider_rejected(value: TargetedSendResult, failure: Failure | None = None) -> Case[TargetedSendResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trigger_canvas_send_provider_rejected, '__module__', "dex_connectors.braze.brazemock")

def trigger_canvas_send_defect(value: TargetedSendResult, failure: Failure | None = None) -> Case[TargetedSendResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trigger_canvas_send_defect, '__module__', "dex_connectors.braze.brazemock")

def trigger_canvas_send_uncertain(value: TargetedSendResult, failure: Failure) -> Case[TargetedSendResult]:
    return Case.uncertain(value, failure)

setattr(trigger_canvas_send_uncertain, '__module__', "dex_connectors.braze.brazemock")

def trigger_canvas_send_retry(failure: Failure, after_seconds: float = 0) -> Case[TargetedSendResult]:
    return Case.retry(failure, after_seconds)

setattr(trigger_canvas_send_retry, '__module__', "dex_connectors.braze.brazemock")

def trigger_canvas_send_sent_default() -> Case[TargetedSendResult]:
    return Case.branch_result(SENT, TargetedSendResult(dispatch_id='sample-dispatch-2'))

setattr(trigger_canvas_send_sent_default, '__module__', "dex_connectors.braze.brazemock")


class Mock:

    def __init__(self, connection_name: str = "braze") -> None:
        self.get_user_profile_script: Query[GetUserProfileInput, UserProfile] = Query(GET_USER_PROFILE_DEFINITION)
        self.get_user_profile_script.default(get_user_profile_found_default())
        self.update_user_profile_script: Mutation[UpdateUserProfileInput, UserWriteResult] = Mutation(UPDATE_USER_PROFILE_DEFINITION)
        self.update_user_profile_script.default(update_user_profile_accepted_default())
        self.delete_user_profile_script: Mutation[DeleteUserProfileInput, UserDeleteResult] = Mutation(DELETE_USER_PROFILE_DEFINITION)
        self.delete_user_profile_script.default(delete_user_profile_deleted_default())
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsList] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.list_canvases_script: Query[ListCanvasesInput, CanvasesList] = Query(LIST_CANVASES_DEFINITION)
        self.list_canvases_script.default(list_canvases_listed_default())
        self.list_segments_script: Query[ListSegmentsInput, SegmentsList] = Query(LIST_SEGMENTS_DEFINITION)
        self.list_segments_script.default(list_segments_listed_default())
        self.trigger_campaign_send_script: Mutation[TriggerCampaignSendInput, TargetedSendResult] = Mutation(TRIGGER_CAMPAIGN_SEND_DEFINITION)
        self.trigger_campaign_send_script.default(trigger_campaign_send_sent_default())
        self.trigger_canvas_send_script: Mutation[TriggerCanvasSendInput, TargetedSendResult] = Mutation(TRIGGER_CANVAS_SEND_DEFINITION)
        self.trigger_canvas_send_script.default(trigger_canvas_send_sent_default())
        self._connection = new_connection_with_operations(
            get_user_profile=self.get_user_profile_script,
            update_user_profile=self.update_user_profile_script,
            delete_user_profile=self.delete_user_profile_script,
            list_campaigns=self.list_campaigns_script,
            list_canvases=self.list_canvases_script,
            list_segments=self.list_segments_script,
            trigger_campaign_send=self.trigger_campaign_send_script,
            trigger_canvas_send=self.trigger_canvas_send_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.braze.brazemock")

__all__ = [
    "Mock",
    "get_user_profile_found",
    "get_user_profile_not_found",
    "get_user_profile_provider_rejected",
    "get_user_profile_invalid_response",
    "get_user_profile_defect",
    "get_user_profile_retry",
    "get_user_profile_found_default",
    "get_user_profile_user_missing",
    "update_user_profile_accepted",
    "update_user_profile_provider_rejected",
    "update_user_profile_invalid_response",
    "update_user_profile_defect",
    "update_user_profile_retry",
    "update_user_profile_accepted_default",
    "delete_user_profile_deleted",
    "delete_user_profile_provider_rejected",
    "delete_user_profile_invalid_response",
    "delete_user_profile_defect",
    "delete_user_profile_retry",
    "delete_user_profile_deleted_default",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "list_canvases_listed",
    "list_canvases_provider_rejected",
    "list_canvases_invalid_response",
    "list_canvases_defect",
    "list_canvases_retry",
    "list_canvases_listed_default",
    "list_segments_listed",
    "list_segments_provider_rejected",
    "list_segments_invalid_response",
    "list_segments_defect",
    "list_segments_retry",
    "list_segments_listed_default",
    "trigger_campaign_send_sent",
    "trigger_campaign_send_provider_rejected",
    "trigger_campaign_send_defect",
    "trigger_campaign_send_uncertain",
    "trigger_campaign_send_retry",
    "trigger_campaign_send_sent_default",
    "trigger_canvas_send_sent",
    "trigger_canvas_send_provider_rejected",
    "trigger_canvas_send_defect",
    "trigger_canvas_send_uncertain",
    "trigger_canvas_send_retry",
    "trigger_canvas_send_sent_default",
]
