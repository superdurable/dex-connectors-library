# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CampaignIdentity, CampaignProfile, CampaignSummary, CampaignsPage, ClientMetadata, ClientsList, CreateDraftCampaignInput, CreateListInput, CreateSegmentInput, DeleteCampaignInput, DeleteListInput, DeleteSegmentInput, DeleteSubscriberInput, GetCampaignSummaryInput, GetListInput, GetSegmentInput, GetSubscriberInput, ListCampaignsInput, ListClientsInput, ListIdentity, ListProfile, ListSegmentsInput, ListSubscriberListsInput, ListSubscribersInput, SegmentIdentity, SegmentProfile, SegmentRule, SegmentRuleGroup, SegmentsList, SendCampaignInput, SendCampaignPreviewInput, SubscriberIdentity, SubscriberListIdentity, SubscriberLists, SubscriberProfile, SubscribersPage, UnscheduleCampaignInput, UnsubscribeSubscriberInput, UpdateListInput, UpdateSegmentInput, UpdateSubscriberInput, UpsertSubscriberInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_DRAFT_CAMPAIGN_DEFINITION, CREATE_LIST_DEFINITION, CREATE_SEGMENT_DEFINITION, DEFECT, DELETED, DELETE_CAMPAIGN_DEFINITION, DELETE_LIST_DEFINITION, DELETE_SEGMENT_DEFINITION, DELETE_SUBSCRIBER_DEFINITION, FOUND, GET_CAMPAIGN_SUMMARY_DEFINITION, GET_LIST_DEFINITION, GET_SEGMENT_DEFINITION, GET_SUBSCRIBER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CAMPAIGNS_DEFINITION, LIST_CLIENTS_DEFINITION, LIST_SEGMENTS_DEFINITION, LIST_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBER_LISTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SAVED, SEND_CAMPAIGN_DEFINITION, SEND_CAMPAIGN_PREVIEW_DEFINITION, SENT, UNCERTAIN, UNSCHEDULED, UNSCHEDULE_CAMPAIGN_DEFINITION, UNSUBSCRIBED, UNSUBSCRIBE_SUBSCRIBER_DEFINITION, UPDATED, UPDATE_LIST_DEFINITION, UPDATE_SEGMENT_DEFINITION, UPDATE_SUBSCRIBER_DEFINITION, UPSERT_SUBSCRIBER_DEFINITION

def list_campaigns_listed(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_campaigns_provider_rejected(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_campaigns_invalid_response(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_campaigns_defect(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_campaigns_listed_default() -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, CampaignsPage(campaigns=(CampaignProfile(id='campaign-1', name='Autumn newsletter', subject='New issue', status='draft'),), page_number=1, page_size=1, total_records=1, number_of_pages=1))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_found(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_summary_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_not_found(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_summary_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_provider_rejected(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_summary_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_invalid_response(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_summary_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_defect(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_summary_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_summary_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_campaign_summary_found_default() -> Case[CampaignSummary]:
    return Case.branch_result(FOUND, CampaignSummary(name='Autumn newsletter', recipients=100, total_opened=20, clicks=5, unsubscribed=1))

setattr(get_campaign_summary_found_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_draft_campaign_created(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_draft_campaign_created, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_draft_campaign_provider_rejected(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_draft_campaign_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_draft_campaign_uncertain(value: CampaignIdentity, failure: Failure) -> Case[CampaignIdentity]:
    return Case.uncertain(value, failure)

setattr(create_draft_campaign_uncertain, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_draft_campaign_defect(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_draft_campaign_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_draft_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_draft_campaign_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_draft_campaign_created_default() -> Case[CampaignIdentity]:
    return Case.branch_result(CREATED, CampaignIdentity(id='campaign-2', name='Autumn issue'))

setattr(create_draft_campaign_created_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_sent(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(SENT, value, failure)

setattr(send_campaign_sent, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_provider_rejected(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_campaign_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_uncertain(value: CampaignIdentity, failure: Failure) -> Case[CampaignIdentity]:
    return Case.uncertain(value, failure)

setattr(send_campaign_uncertain, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_defect(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_campaign_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignIdentity]:
    return Case.retry(failure, after_seconds)

setattr(send_campaign_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_sent_default() -> Case[CampaignIdentity]:
    return Case.branch_result(SENT, CampaignIdentity(id='campaign-1', name=''))

setattr(send_campaign_sent_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_preview_sent(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(SENT, value, failure)

setattr(send_campaign_preview_sent, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_preview_provider_rejected(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_campaign_preview_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_preview_uncertain(value: CampaignIdentity, failure: Failure) -> Case[CampaignIdentity]:
    return Case.uncertain(value, failure)

setattr(send_campaign_preview_uncertain, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_preview_defect(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_campaign_preview_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_preview_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignIdentity]:
    return Case.retry(failure, after_seconds)

setattr(send_campaign_preview_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def send_campaign_preview_sent_default() -> Case[CampaignIdentity]:
    return Case.branch_result(SENT, CampaignIdentity(id='campaign-1', name=''))

setattr(send_campaign_preview_sent_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unschedule_campaign_unscheduled(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(UNSCHEDULED, value, failure)

setattr(unschedule_campaign_unscheduled, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unschedule_campaign_provider_rejected(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unschedule_campaign_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unschedule_campaign_invalid_response(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unschedule_campaign_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unschedule_campaign_defect(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unschedule_campaign_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unschedule_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignIdentity]:
    return Case.retry(failure, after_seconds)

setattr(unschedule_campaign_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unschedule_campaign_unscheduled_default() -> Case[CampaignIdentity]:
    return Case.branch_result(UNSCHEDULED, CampaignIdentity(id='campaign-1', name=''))

setattr(unschedule_campaign_unscheduled_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_campaign_deleted(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_campaign_deleted, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_campaign_provider_rejected(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_campaign_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_campaign_invalid_response(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_campaign_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_campaign_defect(value: CampaignIdentity, failure: Failure | None = None) -> Case[CampaignIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_campaign_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_campaign_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_campaign_deleted_default() -> Case[CampaignIdentity]:
    return Case.branch_result(DELETED, CampaignIdentity(id='campaign-1', name=''))

setattr(delete_campaign_deleted_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_segments_listed(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_segments_listed, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_segments_provider_rejected(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_segments_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_segments_invalid_response(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_segments_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_segments_defect(value: SegmentsList, failure: Failure | None = None) -> Case[SegmentsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_segments_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_segments_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentsList]:
    return Case.retry(failure, after_seconds)

setattr(list_segments_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_segments_listed_default() -> Case[SegmentsList]:
    return Case.branch_result(LISTED, SegmentsList(segments=(SegmentIdentity(id='segment-1', list_id='list-1', title='Recent readers'),)))

setattr(list_segments_listed_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_found(value: SegmentProfile, failure: Failure | None = None) -> Case[SegmentProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_segment_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_not_found(value: SegmentProfile, failure: Failure | None = None) -> Case[SegmentProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_segment_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_provider_rejected(value: SegmentProfile, failure: Failure | None = None) -> Case[SegmentProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_segment_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_invalid_response(value: SegmentProfile, failure: Failure | None = None) -> Case[SegmentProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_segment_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_defect(value: SegmentProfile, failure: Failure | None = None) -> Case[SegmentProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_segment_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_segment_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_segment_found_default() -> Case[SegmentProfile]:
    return Case.branch_result(FOUND, SegmentProfile(id='segment-1', list_id='list-1', title='Recent readers', active_subscribers=1, rule_groups=(SegmentRuleGroup(rules=(SegmentRule(rule_type='EmailAddress', clause='CONTAINS @example.com'),)),)))

setattr(get_segment_found_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_segment_created(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_segment_created, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_segment_provider_rejected(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_segment_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_segment_uncertain(value: SegmentIdentity, failure: Failure) -> Case[SegmentIdentity]:
    return Case.uncertain(value, failure)

setattr(create_segment_uncertain, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_segment_defect(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_segment_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_segment_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_segment_created_default() -> Case[SegmentIdentity]:
    return Case.branch_result(CREATED, SegmentIdentity(id='segment-2', list_id='list-1', title='Campaign readers'))

setattr(create_segment_created_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_updated(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_segment_updated, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_not_found(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_segment_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_provider_rejected(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_segment_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_invalid_response(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_segment_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_defect(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_segment_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentIdentity]:
    return Case.retry(failure, after_seconds)

setattr(update_segment_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_segment_updated_default() -> Case[SegmentIdentity]:
    return Case.branch_result(UPDATED, SegmentIdentity(id='segment-1', list_id='', title='Updated readers'))

setattr(update_segment_updated_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_segment_deleted(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_segment_deleted, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_segment_provider_rejected(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_segment_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_segment_invalid_response(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_segment_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_segment_defect(value: SegmentIdentity, failure: Failure | None = None) -> Case[SegmentIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_segment_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_segment_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_segment_deleted_default() -> Case[SegmentIdentity]:
    return Case.branch_result(DELETED, SegmentIdentity(id='segment-1', list_id='', title=''))

setattr(delete_segment_deleted_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_found(value: ListProfile, failure: Failure | None = None) -> Case[ListProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_list_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_not_found(value: ListProfile, failure: Failure | None = None) -> Case[ListProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_list_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_provider_rejected(value: ListProfile, failure: Failure | None = None) -> Case[ListProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_list_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_invalid_response(value: ListProfile, failure: Failure | None = None) -> Case[ListProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_list_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_defect(value: ListProfile, failure: Failure | None = None) -> Case[ListProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_list_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ListProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_list_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_list_found_default() -> Case[ListProfile]:
    return Case.branch_result(FOUND, ListProfile(id='list-1', title='Newsletter', unsubscribe_setting='AllClientLists', confirmed_opt_in=False))

setattr(get_list_found_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_list_created(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_list_created, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_list_provider_rejected(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_list_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_list_uncertain(value: ListIdentity, failure: Failure) -> Case[ListIdentity]:
    return Case.uncertain(value, failure)

setattr(create_list_uncertain, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_list_defect(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_list_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ListIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_list_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def create_list_created_default() -> Case[ListIdentity]:
    return Case.branch_result(CREATED, ListIdentity(id='list-2', title='Campaign updates'))

setattr(create_list_created_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_updated(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_list_updated, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_not_found(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_list_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_provider_rejected(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_list_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_invalid_response(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_list_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_defect(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_list_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ListIdentity]:
    return Case.retry(failure, after_seconds)

setattr(update_list_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_list_updated_default() -> Case[ListIdentity]:
    return Case.branch_result(UPDATED, ListIdentity(id='list-1', title='Updated newsletter'))

setattr(update_list_updated_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_list_deleted(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_list_deleted, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_list_provider_rejected(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_list_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_list_invalid_response(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_list_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_list_defect(value: ListIdentity, failure: Failure | None = None) -> Case[ListIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_list_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ListIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_list_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_list_deleted_default() -> Case[ListIdentity]:
    return Case.branch_result(DELETED, ListIdentity(id='list-1', title=''))

setattr(delete_list_deleted_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscribers_listed, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscribers_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscribers_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscribers_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscribers_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscribers_listed_default() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberProfile(email='subscriber@example.com', name='Sample Subscriber', state='Active'),), page_number=1, page_size=100, total_records=1, number_of_pages=1))

setattr(list_subscribers_listed_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscriber_lists_listed(value: SubscriberLists, failure: Failure | None = None) -> Case[SubscriberLists]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscriber_lists_listed, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscriber_lists_provider_rejected(value: SubscriberLists, failure: Failure | None = None) -> Case[SubscriberLists]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriber_lists_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscriber_lists_invalid_response(value: SubscriberLists, failure: Failure | None = None) -> Case[SubscriberLists]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriber_lists_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscriber_lists_defect(value: SubscriberLists, failure: Failure | None = None) -> Case[SubscriberLists]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriber_lists_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscriber_lists_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberLists]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriber_lists_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_subscriber_lists_listed_default() -> Case[SubscriberLists]:
    return Case.branch_result(LISTED, SubscriberLists(lists=(SubscriberListIdentity(id='list-1', name='Newsletter'),)))

setattr(list_subscriber_lists_listed_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_found(value: SubscriberProfile, failure: Failure | None = None) -> Case[SubscriberProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscriber_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_not_found(value: SubscriberProfile, failure: Failure | None = None) -> Case[SubscriberProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscriber_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_provider_rejected(value: SubscriberProfile, failure: Failure | None = None) -> Case[SubscriberProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscriber_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_invalid_response(value: SubscriberProfile, failure: Failure | None = None) -> Case[SubscriberProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscriber_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_defect(value: SubscriberProfile, failure: Failure | None = None) -> Case[SubscriberProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscriber_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_subscriber_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def get_subscriber_found_default() -> Case[SubscriberProfile]:
    return Case.branch_result(FOUND, SubscriberProfile(email='member@example.com', name='Member', state='Active'))

setattr(get_subscriber_found_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def upsert_subscriber_saved(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(SAVED, value, failure)

setattr(upsert_subscriber_saved, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def upsert_subscriber_provider_rejected(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_subscriber_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def upsert_subscriber_invalid_response(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_subscriber_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def upsert_subscriber_defect(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_subscriber_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def upsert_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberIdentity]:
    return Case.retry(failure, after_seconds)

setattr(upsert_subscriber_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def upsert_subscriber_saved_default() -> Case[SubscriberIdentity]:
    return Case.branch_result(SAVED, SubscriberIdentity(email='member@example.com'))

setattr(upsert_subscriber_saved_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_updated(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_subscriber_updated, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_not_found(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_subscriber_not_found, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_provider_rejected(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_subscriber_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_invalid_response(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_subscriber_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_defect(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_subscriber_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberIdentity]:
    return Case.retry(failure, after_seconds)

setattr(update_subscriber_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def update_subscriber_updated_default() -> Case[SubscriberIdentity]:
    return Case.branch_result(UPDATED, SubscriberIdentity(email='member@example.com'))

setattr(update_subscriber_updated_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_subscriber_deleted(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_subscriber_deleted, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_subscriber_provider_rejected(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_subscriber_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_subscriber_invalid_response(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_subscriber_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_subscriber_defect(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_subscriber_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_subscriber_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def delete_subscriber_deleted_default() -> Case[SubscriberIdentity]:
    return Case.branch_result(DELETED, SubscriberIdentity(email='member@example.com'))

setattr(delete_subscriber_deleted_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unsubscribe_subscriber_unsubscribed(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(UNSUBSCRIBED, value, failure)

setattr(unsubscribe_subscriber_unsubscribed, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unsubscribe_subscriber_provider_rejected(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unsubscribe_subscriber_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unsubscribe_subscriber_invalid_response(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unsubscribe_subscriber_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unsubscribe_subscriber_defect(value: SubscriberIdentity, failure: Failure | None = None) -> Case[SubscriberIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unsubscribe_subscriber_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unsubscribe_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberIdentity]:
    return Case.retry(failure, after_seconds)

setattr(unsubscribe_subscriber_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def unsubscribe_subscriber_unsubscribed_default() -> Case[SubscriberIdentity]:
    return Case.branch_result(UNSUBSCRIBED, SubscriberIdentity(email='member@example.com'))

setattr(unsubscribe_subscriber_unsubscribed_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_clients_listed(value: ClientsList, failure: Failure | None = None) -> Case[ClientsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_clients_listed, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_clients_provider_rejected(value: ClientsList, failure: Failure | None = None) -> Case[ClientsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_clients_provider_rejected, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_clients_invalid_response(value: ClientsList, failure: Failure | None = None) -> Case[ClientsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_clients_invalid_response, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_clients_defect(value: ClientsList, failure: Failure | None = None) -> Case[ClientsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_clients_defect, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_clients_retry(failure: Failure, after_seconds: float = 0) -> Case[ClientsList]:
    return Case.retry(failure, after_seconds)

setattr(list_clients_retry, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

def list_clients_listed_default() -> Case[ClientsList]:
    return Case.branch_result(LISTED, ClientsList(clients=(ClientMetadata(id='sample-client-id', name='Sample Client'),)))

setattr(list_clients_listed_default, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")


class Mock:

    def __init__(self, connection_name: str = "campaignmonitor") -> None:
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.get_campaign_summary_script: Query[GetCampaignSummaryInput, CampaignSummary] = Query(GET_CAMPAIGN_SUMMARY_DEFINITION)
        self.get_campaign_summary_script.default(get_campaign_summary_found_default())
        self.create_draft_campaign_script: Mutation[CreateDraftCampaignInput, CampaignIdentity] = Mutation(CREATE_DRAFT_CAMPAIGN_DEFINITION)
        self.create_draft_campaign_script.default(create_draft_campaign_created_default())
        self.send_campaign_script: Mutation[SendCampaignInput, CampaignIdentity] = Mutation(SEND_CAMPAIGN_DEFINITION)
        self.send_campaign_script.default(send_campaign_sent_default())
        self.send_campaign_preview_script: Mutation[SendCampaignPreviewInput, CampaignIdentity] = Mutation(SEND_CAMPAIGN_PREVIEW_DEFINITION)
        self.send_campaign_preview_script.default(send_campaign_preview_sent_default())
        self.unschedule_campaign_script: Mutation[UnscheduleCampaignInput, CampaignIdentity] = Mutation(UNSCHEDULE_CAMPAIGN_DEFINITION)
        self.unschedule_campaign_script.default(unschedule_campaign_unscheduled_default())
        self.delete_campaign_script: Mutation[DeleteCampaignInput, CampaignIdentity] = Mutation(DELETE_CAMPAIGN_DEFINITION)
        self.delete_campaign_script.default(delete_campaign_deleted_default())
        self.list_segments_script: Query[ListSegmentsInput, SegmentsList] = Query(LIST_SEGMENTS_DEFINITION)
        self.list_segments_script.default(list_segments_listed_default())
        self.get_segment_script: Query[GetSegmentInput, SegmentProfile] = Query(GET_SEGMENT_DEFINITION)
        self.get_segment_script.default(get_segment_found_default())
        self.create_segment_script: Mutation[CreateSegmentInput, SegmentIdentity] = Mutation(CREATE_SEGMENT_DEFINITION)
        self.create_segment_script.default(create_segment_created_default())
        self.update_segment_script: Mutation[UpdateSegmentInput, SegmentIdentity] = Mutation(UPDATE_SEGMENT_DEFINITION)
        self.update_segment_script.default(update_segment_updated_default())
        self.delete_segment_script: Mutation[DeleteSegmentInput, SegmentIdentity] = Mutation(DELETE_SEGMENT_DEFINITION)
        self.delete_segment_script.default(delete_segment_deleted_default())
        self.get_list_script: Query[GetListInput, ListProfile] = Query(GET_LIST_DEFINITION)
        self.get_list_script.default(get_list_found_default())
        self.create_list_script: Mutation[CreateListInput, ListIdentity] = Mutation(CREATE_LIST_DEFINITION)
        self.create_list_script.default(create_list_created_default())
        self.update_list_script: Mutation[UpdateListInput, ListIdentity] = Mutation(UPDATE_LIST_DEFINITION)
        self.update_list_script.default(update_list_updated_default())
        self.delete_list_script: Mutation[DeleteListInput, ListIdentity] = Mutation(DELETE_LIST_DEFINITION)
        self.delete_list_script.default(delete_list_deleted_default())
        self.list_subscribers_script: Query[ListSubscribersInput, SubscribersPage] = Query(LIST_SUBSCRIBERS_DEFINITION)
        self.list_subscribers_script.default(list_subscribers_listed_default())
        self.list_subscriber_lists_script: Query[ListSubscriberListsInput, SubscriberLists] = Query(LIST_SUBSCRIBER_LISTS_DEFINITION)
        self.list_subscriber_lists_script.default(list_subscriber_lists_listed_default())
        self.get_subscriber_script: Query[GetSubscriberInput, SubscriberProfile] = Query(GET_SUBSCRIBER_DEFINITION)
        self.get_subscriber_script.default(get_subscriber_found_default())
        self.upsert_subscriber_script: Mutation[UpsertSubscriberInput, SubscriberIdentity] = Mutation(UPSERT_SUBSCRIBER_DEFINITION)
        self.upsert_subscriber_script.default(upsert_subscriber_saved_default())
        self.update_subscriber_script: Mutation[UpdateSubscriberInput, SubscriberIdentity] = Mutation(UPDATE_SUBSCRIBER_DEFINITION)
        self.update_subscriber_script.default(update_subscriber_updated_default())
        self.delete_subscriber_script: Mutation[DeleteSubscriberInput, SubscriberIdentity] = Mutation(DELETE_SUBSCRIBER_DEFINITION)
        self.delete_subscriber_script.default(delete_subscriber_deleted_default())
        self.unsubscribe_subscriber_script: Mutation[UnsubscribeSubscriberInput, SubscriberIdentity] = Mutation(UNSUBSCRIBE_SUBSCRIBER_DEFINITION)
        self.unsubscribe_subscriber_script.default(unsubscribe_subscriber_unsubscribed_default())
        self.list_clients_script: Query[ListClientsInput, ClientsList] = Query(LIST_CLIENTS_DEFINITION)
        self.list_clients_script.default(list_clients_listed_default())
        self._connection = new_connection_with_operations(
            list_campaigns=self.list_campaigns_script,
            get_campaign_summary=self.get_campaign_summary_script,
            create_draft_campaign=self.create_draft_campaign_script,
            send_campaign=self.send_campaign_script,
            send_campaign_preview=self.send_campaign_preview_script,
            unschedule_campaign=self.unschedule_campaign_script,
            delete_campaign=self.delete_campaign_script,
            list_segments=self.list_segments_script,
            get_segment=self.get_segment_script,
            create_segment=self.create_segment_script,
            update_segment=self.update_segment_script,
            delete_segment=self.delete_segment_script,
            get_list=self.get_list_script,
            create_list=self.create_list_script,
            update_list=self.update_list_script,
            delete_list=self.delete_list_script,
            list_subscribers=self.list_subscribers_script,
            list_subscriber_lists=self.list_subscriber_lists_script,
            get_subscriber=self.get_subscriber_script,
            upsert_subscriber=self.upsert_subscriber_script,
            update_subscriber=self.update_subscriber_script,
            delete_subscriber=self.delete_subscriber_script,
            unsubscribe_subscriber=self.unsubscribe_subscriber_script,
            list_clients=self.list_clients_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.campaignmonitor.campaignmonitormock")

__all__ = [
    "Mock",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "get_campaign_summary_found",
    "get_campaign_summary_not_found",
    "get_campaign_summary_provider_rejected",
    "get_campaign_summary_invalid_response",
    "get_campaign_summary_defect",
    "get_campaign_summary_retry",
    "get_campaign_summary_found_default",
    "create_draft_campaign_created",
    "create_draft_campaign_provider_rejected",
    "create_draft_campaign_uncertain",
    "create_draft_campaign_defect",
    "create_draft_campaign_retry",
    "create_draft_campaign_created_default",
    "send_campaign_sent",
    "send_campaign_provider_rejected",
    "send_campaign_uncertain",
    "send_campaign_defect",
    "send_campaign_retry",
    "send_campaign_sent_default",
    "send_campaign_preview_sent",
    "send_campaign_preview_provider_rejected",
    "send_campaign_preview_uncertain",
    "send_campaign_preview_defect",
    "send_campaign_preview_retry",
    "send_campaign_preview_sent_default",
    "unschedule_campaign_unscheduled",
    "unschedule_campaign_provider_rejected",
    "unschedule_campaign_invalid_response",
    "unschedule_campaign_defect",
    "unschedule_campaign_retry",
    "unschedule_campaign_unscheduled_default",
    "delete_campaign_deleted",
    "delete_campaign_provider_rejected",
    "delete_campaign_invalid_response",
    "delete_campaign_defect",
    "delete_campaign_retry",
    "delete_campaign_deleted_default",
    "list_segments_listed",
    "list_segments_provider_rejected",
    "list_segments_invalid_response",
    "list_segments_defect",
    "list_segments_retry",
    "list_segments_listed_default",
    "get_segment_found",
    "get_segment_not_found",
    "get_segment_provider_rejected",
    "get_segment_invalid_response",
    "get_segment_defect",
    "get_segment_retry",
    "get_segment_found_default",
    "create_segment_created",
    "create_segment_provider_rejected",
    "create_segment_uncertain",
    "create_segment_defect",
    "create_segment_retry",
    "create_segment_created_default",
    "update_segment_updated",
    "update_segment_not_found",
    "update_segment_provider_rejected",
    "update_segment_invalid_response",
    "update_segment_defect",
    "update_segment_retry",
    "update_segment_updated_default",
    "delete_segment_deleted",
    "delete_segment_provider_rejected",
    "delete_segment_invalid_response",
    "delete_segment_defect",
    "delete_segment_retry",
    "delete_segment_deleted_default",
    "get_list_found",
    "get_list_not_found",
    "get_list_provider_rejected",
    "get_list_invalid_response",
    "get_list_defect",
    "get_list_retry",
    "get_list_found_default",
    "create_list_created",
    "create_list_provider_rejected",
    "create_list_uncertain",
    "create_list_defect",
    "create_list_retry",
    "create_list_created_default",
    "update_list_updated",
    "update_list_not_found",
    "update_list_provider_rejected",
    "update_list_invalid_response",
    "update_list_defect",
    "update_list_retry",
    "update_list_updated_default",
    "delete_list_deleted",
    "delete_list_provider_rejected",
    "delete_list_invalid_response",
    "delete_list_defect",
    "delete_list_retry",
    "delete_list_deleted_default",
    "list_subscribers_listed",
    "list_subscribers_provider_rejected",
    "list_subscribers_invalid_response",
    "list_subscribers_defect",
    "list_subscribers_retry",
    "list_subscribers_listed_default",
    "list_subscriber_lists_listed",
    "list_subscriber_lists_provider_rejected",
    "list_subscriber_lists_invalid_response",
    "list_subscriber_lists_defect",
    "list_subscriber_lists_retry",
    "list_subscriber_lists_listed_default",
    "get_subscriber_found",
    "get_subscriber_not_found",
    "get_subscriber_provider_rejected",
    "get_subscriber_invalid_response",
    "get_subscriber_defect",
    "get_subscriber_retry",
    "get_subscriber_found_default",
    "upsert_subscriber_saved",
    "upsert_subscriber_provider_rejected",
    "upsert_subscriber_invalid_response",
    "upsert_subscriber_defect",
    "upsert_subscriber_retry",
    "upsert_subscriber_saved_default",
    "update_subscriber_updated",
    "update_subscriber_not_found",
    "update_subscriber_provider_rejected",
    "update_subscriber_invalid_response",
    "update_subscriber_defect",
    "update_subscriber_retry",
    "update_subscriber_updated_default",
    "delete_subscriber_deleted",
    "delete_subscriber_provider_rejected",
    "delete_subscriber_invalid_response",
    "delete_subscriber_defect",
    "delete_subscriber_retry",
    "delete_subscriber_deleted_default",
    "unsubscribe_subscriber_unsubscribed",
    "unsubscribe_subscriber_provider_rejected",
    "unsubscribe_subscriber_invalid_response",
    "unsubscribe_subscriber_defect",
    "unsubscribe_subscriber_retry",
    "unsubscribe_subscriber_unsubscribed_default",
    "list_clients_listed",
    "list_clients_provider_rejected",
    "list_clients_invalid_response",
    "list_clients_defect",
    "list_clients_retry",
    "list_clients_listed_default",
]
