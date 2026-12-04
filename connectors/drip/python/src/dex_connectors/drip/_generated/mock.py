# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountMetadata, AccountsList, CampaignIdentityInput, CampaignMetadata, CampaignState, CampaignSubscription, CampaignSubscriptionsPage, CampaignsPage, DeleteSubscriberInput, DeletedSubscriber, GetSubscriberInput, ListAccountsInput, ListCampaignSubscribersInput, ListCampaignsInput, ListSubscribersInput, SubscribeToCampaignInput, SubscriberCampaignIdentityInput, SubscriberIdentityInput, SubscriberMetadata, SubscribersPage, UpsertSubscriberInput
from .definitions import CONNECTOR_ID, ACTIVATE_CAMPAIGN_DEFINITION, ACTIVE, DEFECT, DELETED, DELETE_SUBSCRIBER_DEFINITION, FOUND, GET_CAMPAIGN_DEFINITION, GET_SUBSCRIBER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_CAMPAIGN_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_DEFINITION, NOT_FOUND, PAUSED, PAUSE_CAMPAIGN_DEFINITION, PROVIDER_REJECTED, REMOVED, REMOVE_SUBSCRIBER_FROM_CAMPAIGN_DEFINITION, SUBSCRIBED, SUBSCRIBE_TO_CAMPAIGN_DEFINITION, UNCERTAIN, UNSUBSCRIBED, UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_DEFINITION, UPSERTED, UPSERT_SUBSCRIBER_DEFINITION

def list_campaigns_listed(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.drip.dripmock")

def list_campaigns_provider_rejected(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def list_campaigns_invalid_response(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def list_campaigns_defect(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.drip.dripmock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.drip.dripmock")

def list_campaigns_listed_campaigns() -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, CampaignsPage(campaigns=(CampaignMetadata(id='123456', name='Welcome Series', status='active'),), page=1, total_pages=1, total_count=1))

setattr(list_campaigns_listed_campaigns, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_found(value: CampaignMetadata, failure: Failure | None = None) -> Case[CampaignMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_found, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_not_found(value: CampaignMetadata, failure: Failure | None = None) -> Case[CampaignMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_not_found, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_provider_rejected(value: CampaignMetadata, failure: Failure | None = None) -> Case[CampaignMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_invalid_response(value: CampaignMetadata, failure: Failure | None = None) -> Case[CampaignMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_defect(value: CampaignMetadata, failure: Failure | None = None) -> Case[CampaignMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_defect, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_retry, '__module__', "dex_connectors.drip.dripmock")

def get_campaign_found_campaign() -> Case[CampaignMetadata]:
    return Case.branch_result(FOUND, CampaignMetadata(id='123456', name='Welcome Series', status='active'))

setattr(get_campaign_found_campaign, '__module__', "dex_connectors.drip.dripmock")

def activate_campaign_active(value: CampaignState, failure: Failure | None = None) -> Case[CampaignState]:
    return Case.branch_result(ACTIVE, value, failure)

setattr(activate_campaign_active, '__module__', "dex_connectors.drip.dripmock")

def activate_campaign_provider_rejected(value: CampaignState, failure: Failure | None = None) -> Case[CampaignState]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(activate_campaign_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def activate_campaign_defect(value: CampaignState, failure: Failure | None = None) -> Case[CampaignState]:
    return Case.branch_result(DEFECT, value, failure)

setattr(activate_campaign_defect, '__module__', "dex_connectors.drip.dripmock")

def activate_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignState]:
    return Case.retry(failure, after_seconds)

setattr(activate_campaign_retry, '__module__', "dex_connectors.drip.dripmock")

def activate_campaign_active_campaign() -> Case[CampaignState]:
    return Case.branch_result(ACTIVE, CampaignState(id='123456', status='active'))

setattr(activate_campaign_active_campaign, '__module__', "dex_connectors.drip.dripmock")

def pause_campaign_paused(value: CampaignState, failure: Failure | None = None) -> Case[CampaignState]:
    return Case.branch_result(PAUSED, value, failure)

setattr(pause_campaign_paused, '__module__', "dex_connectors.drip.dripmock")

def pause_campaign_provider_rejected(value: CampaignState, failure: Failure | None = None) -> Case[CampaignState]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(pause_campaign_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def pause_campaign_defect(value: CampaignState, failure: Failure | None = None) -> Case[CampaignState]:
    return Case.branch_result(DEFECT, value, failure)

setattr(pause_campaign_defect, '__module__', "dex_connectors.drip.dripmock")

def pause_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignState]:
    return Case.retry(failure, after_seconds)

setattr(pause_campaign_retry, '__module__', "dex_connectors.drip.dripmock")

def pause_campaign_paused_campaign() -> Case[CampaignState]:
    return Case.branch_result(PAUSED, CampaignState(id='123456', status='paused'))

setattr(pause_campaign_paused_campaign, '__module__', "dex_connectors.drip.dripmock")

def list_campaign_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaign_subscribers_listed, '__module__', "dex_connectors.drip.dripmock")

def list_campaign_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaign_subscribers_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def list_campaign_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaign_subscribers_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def list_campaign_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaign_subscribers_defect, '__module__', "dex_connectors.drip.dripmock")

def list_campaign_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaign_subscribers_retry, '__module__', "dex_connectors.drip.dripmock")

def list_campaign_subscribers_campaign_subscriber_page() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', status='active'),), page=1, total_pages=1, total_count=1))

setattr(list_campaign_subscribers_campaign_subscriber_page, '__module__', "dex_connectors.drip.dripmock")

def list_subscriber_campaign_subscriptions_listed(value: CampaignSubscriptionsPage, failure: Failure | None = None) -> Case[CampaignSubscriptionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscriber_campaign_subscriptions_listed, '__module__', "dex_connectors.drip.dripmock")

def list_subscriber_campaign_subscriptions_provider_rejected(value: CampaignSubscriptionsPage, failure: Failure | None = None) -> Case[CampaignSubscriptionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriber_campaign_subscriptions_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def list_subscriber_campaign_subscriptions_invalid_response(value: CampaignSubscriptionsPage, failure: Failure | None = None) -> Case[CampaignSubscriptionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriber_campaign_subscriptions_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def list_subscriber_campaign_subscriptions_defect(value: CampaignSubscriptionsPage, failure: Failure | None = None) -> Case[CampaignSubscriptionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriber_campaign_subscriptions_defect, '__module__', "dex_connectors.drip.dripmock")

def list_subscriber_campaign_subscriptions_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignSubscriptionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriber_campaign_subscriptions_retry, '__module__', "dex_connectors.drip.dripmock")

def list_subscriber_campaign_subscriptions_subscriber_subscriptions() -> Case[CampaignSubscriptionsPage]:
    return Case.branch_result(LISTED, CampaignSubscriptionsPage(subscriptions=(CampaignSubscription(id='123456', campaign_id='123456', status='active'),), page=1, total_pages=1, total_count=1))

setattr(list_subscriber_campaign_subscriptions_subscriber_subscriptions, '__module__', "dex_connectors.drip.dripmock")

def subscribe_to_campaign_subscribed(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(SUBSCRIBED, value, failure)

setattr(subscribe_to_campaign_subscribed, '__module__', "dex_connectors.drip.dripmock")

def subscribe_to_campaign_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(subscribe_to_campaign_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def subscribe_to_campaign_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(subscribe_to_campaign_defect, '__module__', "dex_connectors.drip.dripmock")

def subscribe_to_campaign_uncertain(value: SubscriberMetadata, failure: Failure) -> Case[SubscriberMetadata]:
    return Case.uncertain(value, failure)

setattr(subscribe_to_campaign_uncertain, '__module__', "dex_connectors.drip.dripmock")

def subscribe_to_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(subscribe_to_campaign_retry, '__module__', "dex_connectors.drip.dripmock")

def subscribe_to_campaign_campaign_subscribed() -> Case[SubscriberMetadata]:
    return Case.branch_result(SUBSCRIBED, SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', status='active'))

setattr(subscribe_to_campaign_campaign_subscribed, '__module__', "dex_connectors.drip.dripmock")

def remove_subscriber_from_campaign_removed(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_subscriber_from_campaign_removed, '__module__', "dex_connectors.drip.dripmock")

def remove_subscriber_from_campaign_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_subscriber_from_campaign_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def remove_subscriber_from_campaign_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_subscriber_from_campaign_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def remove_subscriber_from_campaign_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_subscriber_from_campaign_defect, '__module__', "dex_connectors.drip.dripmock")

def remove_subscriber_from_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(remove_subscriber_from_campaign_retry, '__module__', "dex_connectors.drip.dripmock")

def remove_subscriber_from_campaign_campaign_removed() -> Case[SubscriberMetadata]:
    return Case.branch_result(REMOVED, SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', status='active'))

setattr(remove_subscriber_from_campaign_campaign_removed, '__module__', "dex_connectors.drip.dripmock")

def unsubscribe_subscriber_from_all_unsubscribed(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(UNSUBSCRIBED, value, failure)

setattr(unsubscribe_subscriber_from_all_unsubscribed, '__module__', "dex_connectors.drip.dripmock")

def unsubscribe_subscriber_from_all_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unsubscribe_subscriber_from_all_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def unsubscribe_subscriber_from_all_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unsubscribe_subscriber_from_all_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def unsubscribe_subscriber_from_all_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unsubscribe_subscriber_from_all_defect, '__module__', "dex_connectors.drip.dripmock")

def unsubscribe_subscriber_from_all_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(unsubscribe_subscriber_from_all_retry, '__module__', "dex_connectors.drip.dripmock")

def unsubscribe_subscriber_from_all_all_mailings_stopped() -> Case[SubscriberMetadata]:
    return Case.branch_result(UNSUBSCRIBED, SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', status='unsubscribed'))

setattr(unsubscribe_subscriber_from_all_all_mailings_stopped, '__module__', "dex_connectors.drip.dripmock")

def list_accounts_listed(value: AccountsList, failure: Failure | None = None) -> Case[AccountsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.drip.dripmock")

def list_accounts_provider_rejected(value: AccountsList, failure: Failure | None = None) -> Case[AccountsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def list_accounts_invalid_response(value: AccountsList, failure: Failure | None = None) -> Case[AccountsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def list_accounts_defect(value: AccountsList, failure: Failure | None = None) -> Case[AccountsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.drip.dripmock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountsList]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.drip.dripmock")

def list_accounts_listed_default() -> Case[AccountsList]:
    return Case.branch_result(LISTED, AccountsList(accounts=(AccountMetadata(id='9999999', name='Sample Account'),)))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscriber_found, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_not_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscriber_not_found, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscriber_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscriber_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscriber_defect, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_subscriber_retry, '__module__', "dex_connectors.drip.dripmock")

def get_subscriber_found_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(FOUND, SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', first_name='Ada', last_name='Lovelace', status='active'))

setattr(get_subscriber_found_default, '__module__', "dex_connectors.drip.dripmock")

def list_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscribers_listed, '__module__', "dex_connectors.drip.dripmock")

def list_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscribers_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def list_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscribers_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def list_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscribers_defect, '__module__', "dex_connectors.drip.dripmock")

def list_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscribers_retry, '__module__', "dex_connectors.drip.dripmock")

def list_subscribers_listed_default() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', first_name='Ada', last_name='Lovelace', status='active'),)))

setattr(list_subscribers_listed_default, '__module__', "dex_connectors.drip.dripmock")

def upsert_subscriber_upserted(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_subscriber_upserted, '__module__', "dex_connectors.drip.dripmock")

def upsert_subscriber_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_subscriber_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def upsert_subscriber_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_subscriber_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def upsert_subscriber_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_subscriber_defect, '__module__', "dex_connectors.drip.dripmock")

def upsert_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(upsert_subscriber_retry, '__module__', "dex_connectors.drip.dripmock")

def upsert_subscriber_upserted_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(UPSERTED, SubscriberMetadata(id='sample-subscriber-id', email='ada@example.com', first_name='Ada', last_name='Lovelace', status='active'))

setattr(upsert_subscriber_upserted_default, '__module__', "dex_connectors.drip.dripmock")

def delete_subscriber_deleted(value: DeletedSubscriber, failure: Failure | None = None) -> Case[DeletedSubscriber]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_subscriber_deleted, '__module__', "dex_connectors.drip.dripmock")

def delete_subscriber_provider_rejected(value: DeletedSubscriber, failure: Failure | None = None) -> Case[DeletedSubscriber]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_subscriber_provider_rejected, '__module__', "dex_connectors.drip.dripmock")

def delete_subscriber_invalid_response(value: DeletedSubscriber, failure: Failure | None = None) -> Case[DeletedSubscriber]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_subscriber_invalid_response, '__module__', "dex_connectors.drip.dripmock")

def delete_subscriber_defect(value: DeletedSubscriber, failure: Failure | None = None) -> Case[DeletedSubscriber]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_subscriber_defect, '__module__', "dex_connectors.drip.dripmock")

def delete_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSubscriber]:
    return Case.retry(failure, after_seconds)

setattr(delete_subscriber_retry, '__module__', "dex_connectors.drip.dripmock")

def delete_subscriber_deleted_default() -> Case[DeletedSubscriber]:
    return Case.branch_result(DELETED, DeletedSubscriber(deleted=True))

setattr(delete_subscriber_deleted_default, '__module__', "dex_connectors.drip.dripmock")


class Mock:

    def __init__(self, connection_name: str = "drip") -> None:
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_campaigns())
        self.get_campaign_script: Query[CampaignIdentityInput, CampaignMetadata] = Query(GET_CAMPAIGN_DEFINITION)
        self.get_campaign_script.default(get_campaign_found_campaign())
        self.activate_campaign_script: Mutation[CampaignIdentityInput, CampaignState] = Mutation(ACTIVATE_CAMPAIGN_DEFINITION)
        self.activate_campaign_script.default(activate_campaign_active_campaign())
        self.pause_campaign_script: Mutation[CampaignIdentityInput, CampaignState] = Mutation(PAUSE_CAMPAIGN_DEFINITION)
        self.pause_campaign_script.default(pause_campaign_paused_campaign())
        self.list_campaign_subscribers_script: Query[ListCampaignSubscribersInput, SubscribersPage] = Query(LIST_CAMPAIGN_SUBSCRIBERS_DEFINITION)
        self.list_campaign_subscribers_script.default(list_campaign_subscribers_campaign_subscriber_page())
        self.list_subscriber_campaign_subscriptions_script: Query[SubscriberIdentityInput, CampaignSubscriptionsPage] = Query(LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriber_campaign_subscriptions_script.default(list_subscriber_campaign_subscriptions_subscriber_subscriptions())
        self.subscribe_to_campaign_script: Mutation[SubscribeToCampaignInput, SubscriberMetadata] = Mutation(SUBSCRIBE_TO_CAMPAIGN_DEFINITION)
        self.subscribe_to_campaign_script.default(subscribe_to_campaign_campaign_subscribed())
        self.remove_subscriber_from_campaign_script: Mutation[SubscriberCampaignIdentityInput, SubscriberMetadata] = Mutation(REMOVE_SUBSCRIBER_FROM_CAMPAIGN_DEFINITION)
        self.remove_subscriber_from_campaign_script.default(remove_subscriber_from_campaign_campaign_removed())
        self.unsubscribe_subscriber_from_all_script: Mutation[SubscriberIdentityInput, SubscriberMetadata] = Mutation(UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_DEFINITION)
        self.unsubscribe_subscriber_from_all_script.default(unsubscribe_subscriber_from_all_all_mailings_stopped())
        self.list_accounts_script: Query[ListAccountsInput, AccountsList] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.get_subscriber_script: Query[GetSubscriberInput, SubscriberMetadata] = Query(GET_SUBSCRIBER_DEFINITION)
        self.get_subscriber_script.default(get_subscriber_found_default())
        self.list_subscribers_script: Query[ListSubscribersInput, SubscribersPage] = Query(LIST_SUBSCRIBERS_DEFINITION)
        self.list_subscribers_script.default(list_subscribers_listed_default())
        self.upsert_subscriber_script: Mutation[UpsertSubscriberInput, SubscriberMetadata] = Mutation(UPSERT_SUBSCRIBER_DEFINITION)
        self.upsert_subscriber_script.default(upsert_subscriber_upserted_default())
        self.delete_subscriber_script: Mutation[DeleteSubscriberInput, DeletedSubscriber] = Mutation(DELETE_SUBSCRIBER_DEFINITION)
        self.delete_subscriber_script.default(delete_subscriber_deleted_default())
        self._connection = new_connection_with_operations(
            list_campaigns=self.list_campaigns_script,
            get_campaign=self.get_campaign_script,
            activate_campaign=self.activate_campaign_script,
            pause_campaign=self.pause_campaign_script,
            list_campaign_subscribers=self.list_campaign_subscribers_script,
            list_subscriber_campaign_subscriptions=self.list_subscriber_campaign_subscriptions_script,
            subscribe_to_campaign=self.subscribe_to_campaign_script,
            remove_subscriber_from_campaign=self.remove_subscriber_from_campaign_script,
            unsubscribe_subscriber_from_all=self.unsubscribe_subscriber_from_all_script,
            list_accounts=self.list_accounts_script,
            get_subscriber=self.get_subscriber_script,
            list_subscribers=self.list_subscribers_script,
            upsert_subscriber=self.upsert_subscriber_script,
            delete_subscriber=self.delete_subscriber_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.drip.dripmock")

__all__ = [
    "Mock",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_campaigns",
    "get_campaign_found",
    "get_campaign_not_found",
    "get_campaign_provider_rejected",
    "get_campaign_invalid_response",
    "get_campaign_defect",
    "get_campaign_retry",
    "get_campaign_found_campaign",
    "activate_campaign_active",
    "activate_campaign_provider_rejected",
    "activate_campaign_defect",
    "activate_campaign_retry",
    "activate_campaign_active_campaign",
    "pause_campaign_paused",
    "pause_campaign_provider_rejected",
    "pause_campaign_defect",
    "pause_campaign_retry",
    "pause_campaign_paused_campaign",
    "list_campaign_subscribers_listed",
    "list_campaign_subscribers_provider_rejected",
    "list_campaign_subscribers_invalid_response",
    "list_campaign_subscribers_defect",
    "list_campaign_subscribers_retry",
    "list_campaign_subscribers_campaign_subscriber_page",
    "list_subscriber_campaign_subscriptions_listed",
    "list_subscriber_campaign_subscriptions_provider_rejected",
    "list_subscriber_campaign_subscriptions_invalid_response",
    "list_subscriber_campaign_subscriptions_defect",
    "list_subscriber_campaign_subscriptions_retry",
    "list_subscriber_campaign_subscriptions_subscriber_subscriptions",
    "subscribe_to_campaign_subscribed",
    "subscribe_to_campaign_provider_rejected",
    "subscribe_to_campaign_defect",
    "subscribe_to_campaign_uncertain",
    "subscribe_to_campaign_retry",
    "subscribe_to_campaign_campaign_subscribed",
    "remove_subscriber_from_campaign_removed",
    "remove_subscriber_from_campaign_provider_rejected",
    "remove_subscriber_from_campaign_invalid_response",
    "remove_subscriber_from_campaign_defect",
    "remove_subscriber_from_campaign_retry",
    "remove_subscriber_from_campaign_campaign_removed",
    "unsubscribe_subscriber_from_all_unsubscribed",
    "unsubscribe_subscriber_from_all_provider_rejected",
    "unsubscribe_subscriber_from_all_invalid_response",
    "unsubscribe_subscriber_from_all_defect",
    "unsubscribe_subscriber_from_all_retry",
    "unsubscribe_subscriber_from_all_all_mailings_stopped",
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "get_subscriber_found",
    "get_subscriber_not_found",
    "get_subscriber_provider_rejected",
    "get_subscriber_invalid_response",
    "get_subscriber_defect",
    "get_subscriber_retry",
    "get_subscriber_found_default",
    "list_subscribers_listed",
    "list_subscribers_provider_rejected",
    "list_subscribers_invalid_response",
    "list_subscribers_defect",
    "list_subscribers_retry",
    "list_subscribers_listed_default",
    "upsert_subscriber_upserted",
    "upsert_subscriber_provider_rejected",
    "upsert_subscriber_invalid_response",
    "upsert_subscriber_defect",
    "upsert_subscriber_retry",
    "upsert_subscriber_upserted_default",
    "delete_subscriber_deleted",
    "delete_subscriber_provider_rejected",
    "delete_subscriber_invalid_response",
    "delete_subscriber_defect",
    "delete_subscriber_retry",
    "delete_subscriber_deleted_default",
]
