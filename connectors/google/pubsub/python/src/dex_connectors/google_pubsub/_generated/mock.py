# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AcknowledgeMessagesInput, AcknowledgedMessages, CreateSubscriptionInput, CreateTopicInput, DeleteSubscriptionInput, DeleteTopicInput, DeletedSubscription, DeletedTopic, GetSubscriptionInput, GetTopicInput, ListSubscriptionsInput, ListTopicsInput, PublishMessageInput, PublishedMessage, PullMessagesInput, PulledMessage, PulledMessages, ReceivedMessage, Subscription, SubscriptionsPage, Topic, TopicsPage, UpdateSubscriptionLabelsInput, UpdateTopicLabelsInput
from .definitions import CONNECTOR_ID, ACKNOWLEDGED, ACKNOWLEDGE_MESSAGES_DEFINITION, CREATED, CREATE_SUBSCRIPTION_DEFINITION, CREATE_TOPIC_DEFINITION, DEFECT, DELETED, DELETE_SUBSCRIPTION_DEFINITION, DELETE_TOPIC_DEFINITION, FOUND, GET_SUBSCRIPTION_DEFINITION, GET_TOPIC_DEFINITION, INVALID_RESPONSE, LISTED, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TOPICS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUBLISHED, PUBLISH_MESSAGE_DEFINITION, PULLED, PULL_MESSAGES_DEFINITION, UNCERTAIN, UPDATED, UPDATE_SUBSCRIPTION_LABELS_DEFINITION, UPDATE_TOPIC_LABELS_DEFINITION

def publish_message_published(value: PublishedMessage, failure: Failure | None = None) -> Case[PublishedMessage]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_message_published, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def publish_message_provider_rejected(value: PublishedMessage, failure: Failure | None = None) -> Case[PublishedMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_message_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def publish_message_uncertain(value: PublishedMessage, failure: Failure) -> Case[PublishedMessage]:
    return Case.uncertain(value, failure)

setattr(publish_message_uncertain, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def publish_message_defect(value: PublishedMessage, failure: Failure | None = None) -> Case[PublishedMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_message_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def publish_message_retry(failure: Failure, after_seconds: float = 0) -> Case[PublishedMessage]:
    return Case.retry(failure, after_seconds)

setattr(publish_message_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def publish_message_published_default() -> Case[PublishedMessage]:
    return Case.branch_result(PUBLISHED, PublishedMessage(message_id='1234567890'))

setattr(publish_message_published_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_pulled(value: PulledMessages, failure: Failure | None = None) -> Case[PulledMessages]:
    return Case.branch_result(PULLED, value, failure)

setattr(pull_messages_pulled, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_not_found(value: PulledMessages, failure: Failure | None = None) -> Case[PulledMessages]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(pull_messages_not_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_provider_rejected(value: PulledMessages, failure: Failure | None = None) -> Case[PulledMessages]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(pull_messages_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_invalid_response(value: PulledMessages, failure: Failure | None = None) -> Case[PulledMessages]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(pull_messages_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_defect(value: PulledMessages, failure: Failure | None = None) -> Case[PulledMessages]:
    return Case.branch_result(DEFECT, value, failure)

setattr(pull_messages_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[PulledMessages]:
    return Case.retry(failure, after_seconds)

setattr(pull_messages_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def pull_messages_pulled_default() -> Case[PulledMessages]:
    return Case.branch_result(PULLED, PulledMessages(received_messages=(ReceivedMessage(ack_id='sample-ack-id', message=PulledMessage(message_id='1234567890', data='ZXZlbnQ=')),)))

setattr(pull_messages_pulled_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def acknowledge_messages_acknowledged(value: AcknowledgedMessages, failure: Failure | None = None) -> Case[AcknowledgedMessages]:
    return Case.branch_result(ACKNOWLEDGED, value, failure)

setattr(acknowledge_messages_acknowledged, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def acknowledge_messages_not_found(value: AcknowledgedMessages, failure: Failure | None = None) -> Case[AcknowledgedMessages]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(acknowledge_messages_not_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def acknowledge_messages_provider_rejected(value: AcknowledgedMessages, failure: Failure | None = None) -> Case[AcknowledgedMessages]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(acknowledge_messages_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def acknowledge_messages_defect(value: AcknowledgedMessages, failure: Failure | None = None) -> Case[AcknowledgedMessages]:
    return Case.branch_result(DEFECT, value, failure)

setattr(acknowledge_messages_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def acknowledge_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[AcknowledgedMessages]:
    return Case.retry(failure, after_seconds)

setattr(acknowledge_messages_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def acknowledge_messages_acknowledged_default() -> Case[AcknowledgedMessages]:
    return Case.branch_result(ACKNOWLEDGED, AcknowledgedMessages(acknowledged_count=1))

setattr(acknowledge_messages_acknowledged_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_subscriptions_listed(value: SubscriptionsPage, failure: Failure | None = None) -> Case[SubscriptionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscriptions_listed, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_subscriptions_provider_rejected(value: SubscriptionsPage, failure: Failure | None = None) -> Case[SubscriptionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriptions_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_subscriptions_invalid_response(value: SubscriptionsPage, failure: Failure | None = None) -> Case[SubscriptionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriptions_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_subscriptions_defect(value: SubscriptionsPage, failure: Failure | None = None) -> Case[SubscriptionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriptions_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_subscriptions_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriptions_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_subscriptions_listed_default() -> Case[SubscriptionsPage]:
    return Case.branch_result(LISTED, SubscriptionsPage(subscriptions=(Subscription(name='projects/sample-project/subscriptions/events-reader', topic='projects/sample-project/topics/events', ack_deadline_seconds=10),), next_page_token=''))

setattr(list_subscriptions_listed_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_found(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscription_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_not_found(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscription_not_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_provider_rejected(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscription_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_invalid_response(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscription_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_defect(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscription_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[Subscription]:
    return Case.retry(failure, after_seconds)

setattr(get_subscription_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_subscription_found_default() -> Case[Subscription]:
    return Case.branch_result(FOUND, Subscription(name='projects/sample-project/subscriptions/events-reader', topic='projects/sample-project/topics/events', ack_deadline_seconds=10))

setattr(get_subscription_found_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_subscription_created(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_subscription_created, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_subscription_provider_rejected(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_subscription_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_subscription_invalid_response(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_subscription_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_subscription_defect(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_subscription_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[Subscription]:
    return Case.retry(failure, after_seconds)

setattr(create_subscription_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_subscription_created_default() -> Case[Subscription]:
    return Case.branch_result(CREATED, Subscription(name='projects/sample-project/subscriptions/events-reader', topic='projects/sample-project/topics/events', ack_deadline_seconds=10))

setattr(create_subscription_created_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_updated(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_subscription_labels_updated, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_not_found(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_subscription_labels_not_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_provider_rejected(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_subscription_labels_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_invalid_response(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_subscription_labels_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_defect(value: Subscription, failure: Failure | None = None) -> Case[Subscription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_subscription_labels_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[Subscription]:
    return Case.retry(failure, after_seconds)

setattr(update_subscription_labels_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_subscription_labels_updated_default() -> Case[Subscription]:
    return Case.branch_result(UPDATED, Subscription(name='projects/sample-project/subscriptions/events-reader', topic='projects/sample-project/topics/events', ack_deadline_seconds=10, labels={'team': 'operations'}))

setattr(update_subscription_labels_updated_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_subscription_deleted(value: DeletedSubscription, failure: Failure | None = None) -> Case[DeletedSubscription]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_subscription_deleted, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_subscription_provider_rejected(value: DeletedSubscription, failure: Failure | None = None) -> Case[DeletedSubscription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_subscription_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_subscription_defect(value: DeletedSubscription, failure: Failure | None = None) -> Case[DeletedSubscription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_subscription_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSubscription]:
    return Case.retry(failure, after_seconds)

setattr(delete_subscription_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_subscription_deleted_default() -> Case[DeletedSubscription]:
    return Case.branch_result(DELETED, DeletedSubscription(name='projects/sample-project/subscriptions/events-reader'))

setattr(delete_subscription_deleted_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_topic_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_not_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_topic_not_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_provider_rejected(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_topic_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_invalid_response(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_topic_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_defect(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_topic_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[Topic]:
    return Case.retry(failure, after_seconds)

setattr(get_topic_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def get_topic_found_default() -> Case[Topic]:
    return Case.branch_result(FOUND, Topic(name='projects/sample-project/topics/events', labels={'team': 'operations'}))

setattr(get_topic_found_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_topic_created(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_topic_created, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_topic_provider_rejected(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_topic_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_topic_invalid_response(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_topic_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_topic_defect(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_topic_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[Topic]:
    return Case.retry(failure, after_seconds)

setattr(create_topic_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def create_topic_created_default() -> Case[Topic]:
    return Case.branch_result(CREATED, Topic(name='projects/sample-project/topics/events', labels={'team': 'operations'}))

setattr(create_topic_created_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_updated(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_topic_labels_updated, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_not_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_topic_labels_not_found, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_provider_rejected(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_topic_labels_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_invalid_response(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_topic_labels_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_defect(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_topic_labels_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[Topic]:
    return Case.retry(failure, after_seconds)

setattr(update_topic_labels_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def update_topic_labels_updated_default() -> Case[Topic]:
    return Case.branch_result(UPDATED, Topic(name='projects/sample-project/topics/events', labels={'team': 'operations'}))

setattr(update_topic_labels_updated_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_topic_deleted(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_topic_deleted, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_topic_provider_rejected(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_topic_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_topic_defect(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_topic_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTopic]:
    return Case.retry(failure, after_seconds)

setattr(delete_topic_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def delete_topic_deleted_default() -> Case[DeletedTopic]:
    return Case.branch_result(DELETED, DeletedTopic(name='projects/sample-project/topics/events'))

setattr(delete_topic_deleted_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_topics_listed(value: TopicsPage, failure: Failure | None = None) -> Case[TopicsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_topics_listed, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_topics_provider_rejected(value: TopicsPage, failure: Failure | None = None) -> Case[TopicsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_topics_provider_rejected, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_topics_invalid_response(value: TopicsPage, failure: Failure | None = None) -> Case[TopicsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_topics_invalid_response, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_topics_defect(value: TopicsPage, failure: Failure | None = None) -> Case[TopicsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_topics_defect, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_topics_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_topics_retry, '__module__', "dex_connectors.google_pubsub.pubsubmock")

def list_topics_listed_default() -> Case[TopicsPage]:
    return Case.branch_result(LISTED, TopicsPage(topics=(Topic(name='projects/sample-project/topics/events'),), next_page_token=''))

setattr(list_topics_listed_default, '__module__', "dex_connectors.google_pubsub.pubsubmock")


class Mock:

    def __init__(self, connection_name: str = "google-pubsub") -> None:
        self.publish_message_script: Mutation[PublishMessageInput, PublishedMessage] = Mutation(PUBLISH_MESSAGE_DEFINITION)
        self.publish_message_script.default(publish_message_published_default())
        self.pull_messages_script: Query[PullMessagesInput, PulledMessages] = Query(PULL_MESSAGES_DEFINITION)
        self.pull_messages_script.default(pull_messages_pulled_default())
        self.acknowledge_messages_script: Mutation[AcknowledgeMessagesInput, AcknowledgedMessages] = Mutation(ACKNOWLEDGE_MESSAGES_DEFINITION)
        self.acknowledge_messages_script.default(acknowledge_messages_acknowledged_default())
        self.list_subscriptions_script: Query[ListSubscriptionsInput, SubscriptionsPage] = Query(LIST_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriptions_script.default(list_subscriptions_listed_default())
        self.get_subscription_script: Query[GetSubscriptionInput, Subscription] = Query(GET_SUBSCRIPTION_DEFINITION)
        self.get_subscription_script.default(get_subscription_found_default())
        self.create_subscription_script: Mutation[CreateSubscriptionInput, Subscription] = Mutation(CREATE_SUBSCRIPTION_DEFINITION)
        self.create_subscription_script.default(create_subscription_created_default())
        self.update_subscription_labels_script: Mutation[UpdateSubscriptionLabelsInput, Subscription] = Mutation(UPDATE_SUBSCRIPTION_LABELS_DEFINITION)
        self.update_subscription_labels_script.default(update_subscription_labels_updated_default())
        self.delete_subscription_script: Mutation[DeleteSubscriptionInput, DeletedSubscription] = Mutation(DELETE_SUBSCRIPTION_DEFINITION)
        self.delete_subscription_script.default(delete_subscription_deleted_default())
        self.get_topic_script: Query[GetTopicInput, Topic] = Query(GET_TOPIC_DEFINITION)
        self.get_topic_script.default(get_topic_found_default())
        self.create_topic_script: Mutation[CreateTopicInput, Topic] = Mutation(CREATE_TOPIC_DEFINITION)
        self.create_topic_script.default(create_topic_created_default())
        self.update_topic_labels_script: Mutation[UpdateTopicLabelsInput, Topic] = Mutation(UPDATE_TOPIC_LABELS_DEFINITION)
        self.update_topic_labels_script.default(update_topic_labels_updated_default())
        self.delete_topic_script: Mutation[DeleteTopicInput, DeletedTopic] = Mutation(DELETE_TOPIC_DEFINITION)
        self.delete_topic_script.default(delete_topic_deleted_default())
        self.list_topics_script: Query[ListTopicsInput, TopicsPage] = Query(LIST_TOPICS_DEFINITION)
        self.list_topics_script.default(list_topics_listed_default())
        self._connection = new_connection_with_operations(
            publish_message=self.publish_message_script,
            pull_messages=self.pull_messages_script,
            acknowledge_messages=self.acknowledge_messages_script,
            list_subscriptions=self.list_subscriptions_script,
            get_subscription=self.get_subscription_script,
            create_subscription=self.create_subscription_script,
            update_subscription_labels=self.update_subscription_labels_script,
            delete_subscription=self.delete_subscription_script,
            get_topic=self.get_topic_script,
            create_topic=self.create_topic_script,
            update_topic_labels=self.update_topic_labels_script,
            delete_topic=self.delete_topic_script,
            list_topics=self.list_topics_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_pubsub.pubsubmock")

__all__ = [
    "Mock",
    "publish_message_published",
    "publish_message_provider_rejected",
    "publish_message_uncertain",
    "publish_message_defect",
    "publish_message_retry",
    "publish_message_published_default",
    "pull_messages_pulled",
    "pull_messages_not_found",
    "pull_messages_provider_rejected",
    "pull_messages_invalid_response",
    "pull_messages_defect",
    "pull_messages_retry",
    "pull_messages_pulled_default",
    "acknowledge_messages_acknowledged",
    "acknowledge_messages_not_found",
    "acknowledge_messages_provider_rejected",
    "acknowledge_messages_defect",
    "acknowledge_messages_retry",
    "acknowledge_messages_acknowledged_default",
    "list_subscriptions_listed",
    "list_subscriptions_provider_rejected",
    "list_subscriptions_invalid_response",
    "list_subscriptions_defect",
    "list_subscriptions_retry",
    "list_subscriptions_listed_default",
    "get_subscription_found",
    "get_subscription_not_found",
    "get_subscription_provider_rejected",
    "get_subscription_invalid_response",
    "get_subscription_defect",
    "get_subscription_retry",
    "get_subscription_found_default",
    "create_subscription_created",
    "create_subscription_provider_rejected",
    "create_subscription_invalid_response",
    "create_subscription_defect",
    "create_subscription_retry",
    "create_subscription_created_default",
    "update_subscription_labels_updated",
    "update_subscription_labels_not_found",
    "update_subscription_labels_provider_rejected",
    "update_subscription_labels_invalid_response",
    "update_subscription_labels_defect",
    "update_subscription_labels_retry",
    "update_subscription_labels_updated_default",
    "delete_subscription_deleted",
    "delete_subscription_provider_rejected",
    "delete_subscription_defect",
    "delete_subscription_retry",
    "delete_subscription_deleted_default",
    "get_topic_found",
    "get_topic_not_found",
    "get_topic_provider_rejected",
    "get_topic_invalid_response",
    "get_topic_defect",
    "get_topic_retry",
    "get_topic_found_default",
    "create_topic_created",
    "create_topic_provider_rejected",
    "create_topic_invalid_response",
    "create_topic_defect",
    "create_topic_retry",
    "create_topic_created_default",
    "update_topic_labels_updated",
    "update_topic_labels_not_found",
    "update_topic_labels_provider_rejected",
    "update_topic_labels_invalid_response",
    "update_topic_labels_defect",
    "update_topic_labels_retry",
    "update_topic_labels_updated_default",
    "delete_topic_deleted",
    "delete_topic_provider_rejected",
    "delete_topic_defect",
    "delete_topic_retry",
    "delete_topic_deleted_default",
    "list_topics_listed",
    "list_topics_provider_rejected",
    "list_topics_invalid_response",
    "list_topics_defect",
    "list_topics_retry",
    "list_topics_listed_default",
]
