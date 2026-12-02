# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateTopicInput, ListSubscriptionsByTopicInput, ListSubscriptionsInput, ListTopicsInput, NotificationReceivedTriggerConfiguration, PublishMessageInput, PublishedMessage, SNSNotification, SetSubscriptionAttributeInput, SetTopicAttributeInput, SubscribeEndpointInput, SubscriptionARNInput, SubscriptionAttributes, SubscriptionIdentity, SubscriptionPage, SubscriptionSummary, TopicARNInput, TopicAttributes, TopicIdentity, TopicPage
from .definitions import CONNECTOR_ID, CREATED, CREATE_TOPIC_DEFINITION, DEFECT, DELETED, DELETE_TOPIC_DEFINITION, FOUND, GET_SUBSCRIPTION_ATTRIBUTES_DEFINITION, GET_TOPIC_ATTRIBUTES_DEFINITION, INVALID_RESPONSE, LIST_SUBSCRIPTIONS_BY_TOPIC_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TOPICS_DEFINITION, MISSING, PAGE, PROVIDER_REJECTED, PUBLISHED, PUBLISH_MESSAGE_DEFINITION, SET_SUBSCRIPTION_ATTRIBUTE_DEFINITION, SET_TOPIC_ATTRIBUTE_DEFINITION, SUBSCRIBED, SUBSCRIBE_ENDPOINT_DEFINITION, UNCERTAIN, UNSUBSCRIBED, UNSUBSCRIBE_ENDPOINT_DEFINITION, UPDATED

def create_topic_created(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_topic_created, '__module__', "dex_connectors.amazon_sns.snsmock")

def create_topic_provider_rejected(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_topic_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def create_topic_defect(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_topic_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def create_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_topic_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def create_topic_created_default() -> Case[TopicIdentity]:
    return Case.branch_result(CREATED, TopicIdentity(topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic'))

setattr(create_topic_created_default, '__module__', "dex_connectors.amazon_sns.snsmock")

def delete_topic_deleted(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_topic_deleted, '__module__', "dex_connectors.amazon_sns.snsmock")

def delete_topic_provider_rejected(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_topic_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def delete_topic_defect(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_topic_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def delete_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_topic_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def delete_topic_deleted_default() -> Case[TopicIdentity]:
    return Case.branch_result(DELETED, TopicIdentity(topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic'))

setattr(delete_topic_deleted_default, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_topic_attribute_updated(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_topic_attribute_updated, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_topic_attribute_provider_rejected(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_topic_attribute_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_topic_attribute_defect(value: TopicIdentity, failure: Failure | None = None) -> Case[TopicIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_topic_attribute_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_topic_attribute_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicIdentity]:
    return Case.retry(failure, after_seconds)

setattr(set_topic_attribute_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_topic_attribute_updated_default() -> Case[TopicIdentity]:
    return Case.branch_result(UPDATED, TopicIdentity(topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic'))

setattr(set_topic_attribute_updated_default, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_found(value: TopicAttributes, failure: Failure | None = None) -> Case[TopicAttributes]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_topic_attributes_found, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_missing(value: TopicAttributes, failure: Failure | None = None) -> Case[TopicAttributes]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_topic_attributes_missing, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_provider_rejected(value: TopicAttributes, failure: Failure | None = None) -> Case[TopicAttributes]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_topic_attributes_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_invalid_response(value: TopicAttributes, failure: Failure | None = None) -> Case[TopicAttributes]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_topic_attributes_invalid_response, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_defect(value: TopicAttributes, failure: Failure | None = None) -> Case[TopicAttributes]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_topic_attributes_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicAttributes]:
    return Case.retry(failure, after_seconds)

setattr(get_topic_attributes_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_topic_attributes_found_topic_attributes() -> Case[TopicAttributes]:
    return Case.branch_result(FOUND, TopicAttributes(topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', attributes={'DisplayName': 'Operations', 'TracingConfig': 'PassThrough'}))

setattr(get_topic_attributes_found_topic_attributes, '__module__', "dex_connectors.amazon_sns.snsmock")

def publish_message_published(value: PublishedMessage, failure: Failure | None = None) -> Case[PublishedMessage]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_message_published, '__module__', "dex_connectors.amazon_sns.snsmock")

def publish_message_provider_rejected(value: PublishedMessage, failure: Failure | None = None) -> Case[PublishedMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_message_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def publish_message_uncertain(value: PublishedMessage, failure: Failure) -> Case[PublishedMessage]:
    return Case.uncertain(value, failure)

setattr(publish_message_uncertain, '__module__', "dex_connectors.amazon_sns.snsmock")

def publish_message_defect(value: PublishedMessage, failure: Failure | None = None) -> Case[PublishedMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_message_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def publish_message_retry(failure: Failure, after_seconds: float = 0) -> Case[PublishedMessage]:
    return Case.retry(failure, after_seconds)

setattr(publish_message_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def publish_message_published_default() -> Case[PublishedMessage]:
    return Case.branch_result(PUBLISHED, PublishedMessage(message_id='example-message-id'))

setattr(publish_message_published_default, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_topics_page(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_topics_page, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_topics_provider_rejected(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_topics_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_topics_invalid_response(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_topics_invalid_response, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_topics_defect(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_topics_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_topics_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicPage]:
    return Case.retry(failure, after_seconds)

setattr(list_topics_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_topics_page_default() -> Case[TopicPage]:
    return Case.branch_result(PAGE, TopicPage(topic_ar_ns=('arn:aws:sns:us-east-1:123456789012:example-topic',), next_token=''))

setattr(list_topics_page_default, '__module__', "dex_connectors.amazon_sns.snsmock")

def subscribe_endpoint_subscribed(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(SUBSCRIBED, value, failure)

setattr(subscribe_endpoint_subscribed, '__module__', "dex_connectors.amazon_sns.snsmock")

def subscribe_endpoint_provider_rejected(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(subscribe_endpoint_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def subscribe_endpoint_uncertain(value: SubscriptionIdentity, failure: Failure) -> Case[SubscriptionIdentity]:
    return Case.uncertain(value, failure)

setattr(subscribe_endpoint_uncertain, '__module__', "dex_connectors.amazon_sns.snsmock")

def subscribe_endpoint_defect(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(subscribe_endpoint_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def subscribe_endpoint_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionIdentity]:
    return Case.retry(failure, after_seconds)

setattr(subscribe_endpoint_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def subscribe_endpoint_subscribed_default() -> Case[SubscriptionIdentity]:
    return Case.branch_result(SUBSCRIBED, SubscriptionIdentity(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:11111111-1111-4111-8111-111111111111', topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', protocol='https', endpoint='https://example.com/sns'))

setattr(subscribe_endpoint_subscribed_default, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_by_topic_page(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_subscriptions_by_topic_page, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_by_topic_provider_rejected(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriptions_by_topic_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_by_topic_invalid_response(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriptions_by_topic_invalid_response, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_by_topic_defect(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriptions_by_topic_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_by_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriptions_by_topic_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_by_topic_topic_subscription_pages() -> Case[SubscriptionPage]:
    return Case.paged(PAGE, (SubscriptionPage(subscriptions=(SubscriptionSummary(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:11111111-1111-4111-8111-111111111111', topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', protocol='https', endpoint='https://example.com/sns', owner='123456789012'),), next_token='subscription-page-2'), SubscriptionPage(subscriptions=(SubscriptionSummary(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:22222222-2222-4222-8222-222222222222', topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', protocol='email', endpoint='reader@example.net', owner='123456789012'),), next_token='subscription-page-3'), SubscriptionPage(subscriptions=(SubscriptionSummary(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:33333333-3333-4333-8333-333333333333', topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', protocol='sqs', endpoint='arn:aws:sqs:us-east-1:123456789012:queue', owner='123456789012'),))))

setattr(list_subscriptions_by_topic_topic_subscription_pages, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_page(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_subscriptions_page, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_provider_rejected(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriptions_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_invalid_response(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriptions_invalid_response, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_defect(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriptions_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriptions_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def list_subscriptions_account_subscription_pages() -> Case[SubscriptionPage]:
    return Case.paged(PAGE, (SubscriptionPage(subscriptions=(SubscriptionSummary(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:11111111-1111-4111-8111-111111111111', topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', protocol='https', endpoint='https://example.com/sns', owner='123456789012'),), next_token='account-page-2'), SubscriptionPage(subscriptions=(SubscriptionSummary(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:22222222-2222-4222-8222-222222222222', topic_arn='arn:aws:sns:us-east-1:123456789012:example-topic', protocol='email', endpoint='reader@example.net', owner='123456789012'),), next_token='account-page-3'), SubscriptionPage(subscriptions=())))

setattr(list_subscriptions_account_subscription_pages, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_found(value: SubscriptionAttributes, failure: Failure | None = None) -> Case[SubscriptionAttributes]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscription_attributes_found, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_missing(value: SubscriptionAttributes, failure: Failure | None = None) -> Case[SubscriptionAttributes]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_subscription_attributes_missing, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_provider_rejected(value: SubscriptionAttributes, failure: Failure | None = None) -> Case[SubscriptionAttributes]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscription_attributes_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_invalid_response(value: SubscriptionAttributes, failure: Failure | None = None) -> Case[SubscriptionAttributes]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscription_attributes_invalid_response, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_defect(value: SubscriptionAttributes, failure: Failure | None = None) -> Case[SubscriptionAttributes]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscription_attributes_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionAttributes]:
    return Case.retry(failure, after_seconds)

setattr(get_subscription_attributes_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def get_subscription_attributes_found_attributes() -> Case[SubscriptionAttributes]:
    return Case.branch_result(FOUND, SubscriptionAttributes(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:11111111-1111-4111-8111-111111111111', attributes={'PendingConfirmation': 'false', 'RawMessageDelivery': 'false'}))

setattr(get_subscription_attributes_found_attributes, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_subscription_attribute_updated(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_subscription_attribute_updated, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_subscription_attribute_provider_rejected(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_subscription_attribute_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_subscription_attribute_defect(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_subscription_attribute_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_subscription_attribute_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionIdentity]:
    return Case.retry(failure, after_seconds)

setattr(set_subscription_attribute_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def set_subscription_attribute_updated_subscription() -> Case[SubscriptionIdentity]:
    return Case.branch_result(UPDATED, SubscriptionIdentity(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:11111111-1111-4111-8111-111111111111'))

setattr(set_subscription_attribute_updated_subscription, '__module__', "dex_connectors.amazon_sns.snsmock")

def unsubscribe_endpoint_unsubscribed(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(UNSUBSCRIBED, value, failure)

setattr(unsubscribe_endpoint_unsubscribed, '__module__', "dex_connectors.amazon_sns.snsmock")

def unsubscribe_endpoint_provider_rejected(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unsubscribe_endpoint_provider_rejected, '__module__', "dex_connectors.amazon_sns.snsmock")

def unsubscribe_endpoint_defect(value: SubscriptionIdentity, failure: Failure | None = None) -> Case[SubscriptionIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unsubscribe_endpoint_defect, '__module__', "dex_connectors.amazon_sns.snsmock")

def unsubscribe_endpoint_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionIdentity]:
    return Case.retry(failure, after_seconds)

setattr(unsubscribe_endpoint_retry, '__module__', "dex_connectors.amazon_sns.snsmock")

def unsubscribe_endpoint_unsubscribed_default() -> Case[SubscriptionIdentity]:
    return Case.branch_result(UNSUBSCRIBED, SubscriptionIdentity(subscription_arn='arn:aws:sns:us-east-1:123456789012:example-topic:11111111-1111-4111-8111-111111111111'))

setattr(unsubscribe_endpoint_unsubscribed_default, '__module__', "dex_connectors.amazon_sns.snsmock")


class Mock:

    def __init__(self, connection_name: str = "amazon-sns") -> None:
        self.create_topic_script: Mutation[CreateTopicInput, TopicIdentity] = Mutation(CREATE_TOPIC_DEFINITION)
        self.create_topic_script.default(create_topic_created_default())
        self.delete_topic_script: Mutation[TopicARNInput, TopicIdentity] = Mutation(DELETE_TOPIC_DEFINITION)
        self.delete_topic_script.default(delete_topic_deleted_default())
        self.set_topic_attribute_script: Mutation[SetTopicAttributeInput, TopicIdentity] = Mutation(SET_TOPIC_ATTRIBUTE_DEFINITION)
        self.set_topic_attribute_script.default(set_topic_attribute_updated_default())
        self.get_topic_attributes_script: Query[TopicARNInput, TopicAttributes] = Query(GET_TOPIC_ATTRIBUTES_DEFINITION)
        self.get_topic_attributes_script.default(get_topic_attributes_found_topic_attributes())
        self.publish_message_script: Mutation[PublishMessageInput, PublishedMessage] = Mutation(PUBLISH_MESSAGE_DEFINITION)
        self.publish_message_script.default(publish_message_published_default())
        self.list_topics_script: Query[ListTopicsInput, TopicPage] = Query(LIST_TOPICS_DEFINITION)
        self.list_topics_script.default(list_topics_page_default())
        self.subscribe_endpoint_script: Mutation[SubscribeEndpointInput, SubscriptionIdentity] = Mutation(SUBSCRIBE_ENDPOINT_DEFINITION)
        self.subscribe_endpoint_script.default(subscribe_endpoint_subscribed_default())
        self.list_subscriptions_by_topic_script: Query[ListSubscriptionsByTopicInput, SubscriptionPage] = Query(LIST_SUBSCRIPTIONS_BY_TOPIC_DEFINITION)
        self.list_subscriptions_by_topic_script.default(list_subscriptions_by_topic_topic_subscription_pages())
        self.list_subscriptions_script: Query[ListSubscriptionsInput, SubscriptionPage] = Query(LIST_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriptions_script.default(list_subscriptions_account_subscription_pages())
        self.get_subscription_attributes_script: Query[SubscriptionARNInput, SubscriptionAttributes] = Query(GET_SUBSCRIPTION_ATTRIBUTES_DEFINITION)
        self.get_subscription_attributes_script.default(get_subscription_attributes_found_attributes())
        self.set_subscription_attribute_script: Mutation[SetSubscriptionAttributeInput, SubscriptionIdentity] = Mutation(SET_SUBSCRIPTION_ATTRIBUTE_DEFINITION)
        self.set_subscription_attribute_script.default(set_subscription_attribute_updated_subscription())
        self.unsubscribe_endpoint_script: Mutation[SubscriptionARNInput, SubscriptionIdentity] = Mutation(UNSUBSCRIBE_ENDPOINT_DEFINITION)
        self.unsubscribe_endpoint_script.default(unsubscribe_endpoint_unsubscribed_default())
        self._connection = new_connection_with_operations(
            create_topic=self.create_topic_script,
            delete_topic=self.delete_topic_script,
            set_topic_attribute=self.set_topic_attribute_script,
            get_topic_attributes=self.get_topic_attributes_script,
            publish_message=self.publish_message_script,
            list_topics=self.list_topics_script,
            subscribe_endpoint=self.subscribe_endpoint_script,
            list_subscriptions_by_topic=self.list_subscriptions_by_topic_script,
            list_subscriptions=self.list_subscriptions_script,
            get_subscription_attributes=self.get_subscription_attributes_script,
            set_subscription_attribute=self.set_subscription_attribute_script,
            unsubscribe_endpoint=self.unsubscribe_endpoint_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_sns.snsmock")

__all__ = [
    "Mock",
    "create_topic_created",
    "create_topic_provider_rejected",
    "create_topic_defect",
    "create_topic_retry",
    "create_topic_created_default",
    "delete_topic_deleted",
    "delete_topic_provider_rejected",
    "delete_topic_defect",
    "delete_topic_retry",
    "delete_topic_deleted_default",
    "set_topic_attribute_updated",
    "set_topic_attribute_provider_rejected",
    "set_topic_attribute_defect",
    "set_topic_attribute_retry",
    "set_topic_attribute_updated_default",
    "get_topic_attributes_found",
    "get_topic_attributes_missing",
    "get_topic_attributes_provider_rejected",
    "get_topic_attributes_invalid_response",
    "get_topic_attributes_defect",
    "get_topic_attributes_retry",
    "get_topic_attributes_found_topic_attributes",
    "publish_message_published",
    "publish_message_provider_rejected",
    "publish_message_uncertain",
    "publish_message_defect",
    "publish_message_retry",
    "publish_message_published_default",
    "list_topics_page",
    "list_topics_provider_rejected",
    "list_topics_invalid_response",
    "list_topics_defect",
    "list_topics_retry",
    "list_topics_page_default",
    "subscribe_endpoint_subscribed",
    "subscribe_endpoint_provider_rejected",
    "subscribe_endpoint_uncertain",
    "subscribe_endpoint_defect",
    "subscribe_endpoint_retry",
    "subscribe_endpoint_subscribed_default",
    "list_subscriptions_by_topic_page",
    "list_subscriptions_by_topic_provider_rejected",
    "list_subscriptions_by_topic_invalid_response",
    "list_subscriptions_by_topic_defect",
    "list_subscriptions_by_topic_retry",
    "list_subscriptions_by_topic_topic_subscription_pages",
    "list_subscriptions_page",
    "list_subscriptions_provider_rejected",
    "list_subscriptions_invalid_response",
    "list_subscriptions_defect",
    "list_subscriptions_retry",
    "list_subscriptions_account_subscription_pages",
    "get_subscription_attributes_found",
    "get_subscription_attributes_missing",
    "get_subscription_attributes_provider_rejected",
    "get_subscription_attributes_invalid_response",
    "get_subscription_attributes_defect",
    "get_subscription_attributes_retry",
    "get_subscription_attributes_found_attributes",
    "set_subscription_attribute_updated",
    "set_subscription_attribute_provider_rejected",
    "set_subscription_attribute_defect",
    "set_subscription_attribute_retry",
    "set_subscription_attribute_updated_subscription",
    "unsubscribe_endpoint_unsubscribed",
    "unsubscribe_endpoint_provider_rejected",
    "unsubscribe_endpoint_defect",
    "unsubscribe_endpoint_retry",
    "unsubscribe_endpoint_unsubscribed_default",
]
