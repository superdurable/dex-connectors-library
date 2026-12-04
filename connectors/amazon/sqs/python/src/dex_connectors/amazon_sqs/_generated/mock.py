# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ChangeMessageVisibilityInput, ChangedMessageVisibility, CreateQueueInput, DeleteMessageInput, DeletedMessage, ListQueuesInput, Message, MessageAttributeValue, QueueAttributes, QueueIdentity, QueueNameInput, QueuePage, QueueURLInput, ReceiveMessagesInput, ReceivedMessages, SendMessageInput, SentMessage, SetQueueAttributeInput
from .definitions import CONNECTOR_ID, CHANGED, CHANGE_MESSAGE_VISIBILITY_DEFINITION, CREATED, CREATE_QUEUE_DEFINITION, DEFECT, DELETED, DELETE_MESSAGE_DEFINITION, DELETE_QUEUE_DEFINITION, EMPTY, FOUND, GET_QUEUE_ATTRIBUTES_DEFINITION, GET_QUEUE_URL_DEFINITION, INVALID_RESPONSE, LIST_QUEUES_DEFINITION, MISSING, PAGE, PROVIDER_REJECTED, RECEIPT_HANDLE_INVALID, RECEIVED, RECEIVE_MESSAGES_DEFINITION, SEND_MESSAGE_DEFINITION, SENT, SET_QUEUE_ATTRIBUTE_DEFINITION, UNCERTAIN, UPDATED

def receive_messages_received(value: ReceivedMessages, failure: Failure | None = None) -> Case[ReceivedMessages]:
    return Case.branch_result(RECEIVED, value, failure)

setattr(receive_messages_received, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_empty(value: ReceivedMessages, failure: Failure | None = None) -> Case[ReceivedMessages]:
    return Case.branch_result(EMPTY, value, failure)

setattr(receive_messages_empty, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_provider_rejected(value: ReceivedMessages, failure: Failure | None = None) -> Case[ReceivedMessages]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(receive_messages_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_invalid_response(value: ReceivedMessages, failure: Failure | None = None) -> Case[ReceivedMessages]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(receive_messages_invalid_response, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_defect(value: ReceivedMessages, failure: Failure | None = None) -> Case[ReceivedMessages]:
    return Case.branch_result(DEFECT, value, failure)

setattr(receive_messages_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[ReceivedMessages]:
    return Case.retry(failure, after_seconds)

setattr(receive_messages_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_paid_order() -> Case[ReceivedMessages]:
    return Case.branch_result(RECEIVED, ReceivedMessages(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders', messages=(Message(message_id='order-1042', receipt_handle='receipt-order-1042', body='{"orderId":"1042","event":"paid"}', md5_of_body='457ba27172a5858e4fed7600ec948c39', sent_at=datetime.fromisoformat("2026-10-25T09:00:00Z".replace('Z', '+00:00')), first_received_at=datetime.fromisoformat("2026-10-25T09:00:01Z".replace('Z', '+00:00')), receive_count=1),)))

setattr(receive_messages_paid_order, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_no_order() -> Case[ReceivedMessages]:
    return Case.branch_result(EMPTY, ReceivedMessages(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders', messages=()))

setattr(receive_messages_no_order, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def receive_messages_receive_denied() -> Case[ReceivedMessages]:
    return Case.branch_result(PROVIDER_REJECTED, ReceivedMessages(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "receiveMessages", "SQS denied the receive because the connection lacks permission."))

setattr(receive_messages_receive_denied, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_deleted(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_message_deleted, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_receipt_handle_invalid(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(RECEIPT_HANDLE_INVALID, value, failure)

setattr(delete_message_receipt_handle_invalid, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_provider_rejected(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_message_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_defect(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_message_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedMessage]:
    return Case.retry(failure, after_seconds)

setattr(delete_message_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_acknowledged_order() -> Case[DeletedMessage]:
    return Case.branch_result(DELETED, DeletedMessage(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders', message_id='order-1042'))

setattr(delete_message_acknowledged_order, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_expired_receipt() -> Case[DeletedMessage]:
    return Case.branch_result(RECEIPT_HANDLE_INVALID, DeletedMessage(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders.fifo', message_id='order-1042'), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "deleteMessage", "SQS no longer accepts the receipt handle."))

setattr(delete_message_expired_receipt, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_message_delete_denied() -> Case[DeletedMessage]:
    return Case.branch_result(PROVIDER_REJECTED, DeletedMessage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "deleteMessage", "SQS denied the deletion because the connection lacks permission."))

setattr(delete_message_delete_denied, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_changed(value: ChangedMessageVisibility, failure: Failure | None = None) -> Case[ChangedMessageVisibility]:
    return Case.branch_result(CHANGED, value, failure)

setattr(change_message_visibility_changed, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_receipt_handle_invalid(value: ChangedMessageVisibility, failure: Failure | None = None) -> Case[ChangedMessageVisibility]:
    return Case.branch_result(RECEIPT_HANDLE_INVALID, value, failure)

setattr(change_message_visibility_receipt_handle_invalid, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_provider_rejected(value: ChangedMessageVisibility, failure: Failure | None = None) -> Case[ChangedMessageVisibility]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(change_message_visibility_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_defect(value: ChangedMessageVisibility, failure: Failure | None = None) -> Case[ChangedMessageVisibility]:
    return Case.branch_result(DEFECT, value, failure)

setattr(change_message_visibility_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_retry(failure: Failure, after_seconds: float = 0) -> Case[ChangedMessageVisibility]:
    return Case.retry(failure, after_seconds)

setattr(change_message_visibility_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_released_order() -> Case[ChangedMessageVisibility]:
    return Case.branch_result(CHANGED, ChangedMessageVisibility(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders', message_id='order-1042', visibility_timeout_seconds=0, visible_after=datetime.fromisoformat("2026-10-25T09:00:02Z".replace('Z', '+00:00'))))

setattr(change_message_visibility_released_order, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_expired_visibility_receipt() -> Case[ChangedMessageVisibility]:
    return Case.branch_result(RECEIPT_HANDLE_INVALID, ChangedMessageVisibility(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "changeMessageVisibility", "SQS no longer accepts the receipt handle."))

setattr(change_message_visibility_expired_visibility_receipt, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def change_message_visibility_visibility_denied() -> Case[ChangedMessageVisibility]:
    return Case.branch_result(PROVIDER_REJECTED, ChangedMessageVisibility(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "changeMessageVisibility", "SQS denied the visibility change because the connection lacks permission."))

setattr(change_message_visibility_visibility_denied, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def send_message_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_message_sent, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def send_message_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_message_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def send_message_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_message_uncertain, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def send_message_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_message_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def send_message_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_message_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def send_message_sent_order() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders', message_id='order-1042', md5_of_body='457ba27172a5858e4fed7600ec948c39'))

setattr(send_message_sent_order, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def list_queues_page(value: QueuePage, failure: Failure | None = None) -> Case[QueuePage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_queues_page, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def list_queues_provider_rejected(value: QueuePage, failure: Failure | None = None) -> Case[QueuePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_queues_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def list_queues_invalid_response(value: QueuePage, failure: Failure | None = None) -> Case[QueuePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_queues_invalid_response, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def list_queues_defect(value: QueuePage, failure: Failure | None = None) -> Case[QueuePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_queues_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def list_queues_retry(failure: Failure, after_seconds: float = 0) -> Case[QueuePage]:
    return Case.retry(failure, after_seconds)

setattr(list_queues_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def list_queues_queues_default() -> Case[QueuePage]:
    return Case.branch_result(PAGE, QueuePage(queue_urls=('https://sqs.eu-west-1.amazonaws.com/123456789012/orders',), next_token=''))

setattr(list_queues_queues_default, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def create_queue_created(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_queue_created, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def create_queue_provider_rejected(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_queue_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def create_queue_invalid_response(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_queue_invalid_response, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def create_queue_defect(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_queue_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def create_queue_retry(failure: Failure, after_seconds: float = 0) -> Case[QueueIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_queue_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def create_queue_created_default() -> Case[QueueIdentity]:
    return Case.branch_result(CREATED, QueueIdentity(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders'))

setattr(create_queue_created_default, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_found(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_queue_url_found, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_missing(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_queue_url_missing, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_provider_rejected(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_queue_url_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_invalid_response(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_queue_url_invalid_response, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_defect(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_queue_url_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_retry(failure: Failure, after_seconds: float = 0) -> Case[QueueIdentity]:
    return Case.retry(failure, after_seconds)

setattr(get_queue_url_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_url_found_default() -> Case[QueueIdentity]:
    return Case.branch_result(FOUND, QueueIdentity(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders'))

setattr(get_queue_url_found_default, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_found(value: QueueAttributes, failure: Failure | None = None) -> Case[QueueAttributes]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_queue_attributes_found, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_missing(value: QueueAttributes, failure: Failure | None = None) -> Case[QueueAttributes]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_queue_attributes_missing, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_provider_rejected(value: QueueAttributes, failure: Failure | None = None) -> Case[QueueAttributes]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_queue_attributes_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_invalid_response(value: QueueAttributes, failure: Failure | None = None) -> Case[QueueAttributes]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_queue_attributes_invalid_response, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_defect(value: QueueAttributes, failure: Failure | None = None) -> Case[QueueAttributes]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_queue_attributes_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_retry(failure: Failure, after_seconds: float = 0) -> Case[QueueAttributes]:
    return Case.retry(failure, after_seconds)

setattr(get_queue_attributes_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def get_queue_attributes_attributes_default() -> Case[QueueAttributes]:
    return Case.branch_result(FOUND, QueueAttributes(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders', attributes={'VisibilityTimeout': '30'}))

setattr(get_queue_attributes_attributes_default, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def set_queue_attribute_updated(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_queue_attribute_updated, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def set_queue_attribute_provider_rejected(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_queue_attribute_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def set_queue_attribute_defect(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_queue_attribute_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def set_queue_attribute_retry(failure: Failure, after_seconds: float = 0) -> Case[QueueIdentity]:
    return Case.retry(failure, after_seconds)

setattr(set_queue_attribute_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def set_queue_attribute_updated_default() -> Case[QueueIdentity]:
    return Case.branch_result(UPDATED, QueueIdentity(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders'))

setattr(set_queue_attribute_updated_default, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_queue_deleted(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_queue_deleted, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_queue_provider_rejected(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_queue_provider_rejected, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_queue_defect(value: QueueIdentity, failure: Failure | None = None) -> Case[QueueIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_queue_defect, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_queue_retry(failure: Failure, after_seconds: float = 0) -> Case[QueueIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_queue_retry, '__module__', "dex_connectors.amazon_sqs.sqsmock")

def delete_queue_deleted_default() -> Case[QueueIdentity]:
    return Case.branch_result(DELETED, QueueIdentity(queue_url='https://sqs.eu-west-1.amazonaws.com/123456789012/orders'))

setattr(delete_queue_deleted_default, '__module__', "dex_connectors.amazon_sqs.sqsmock")


class Mock:

    def __init__(self, connection_name: str = "amazon-sqs") -> None:
        self.receive_messages_script: Mutation[ReceiveMessagesInput, ReceivedMessages] = Mutation(RECEIVE_MESSAGES_DEFINITION)
        self.receive_messages_script.default(receive_messages_paid_order())
        self.delete_message_script: Mutation[DeleteMessageInput, DeletedMessage] = Mutation(DELETE_MESSAGE_DEFINITION)
        self.delete_message_script.default(delete_message_acknowledged_order())
        self.change_message_visibility_script: Mutation[ChangeMessageVisibilityInput, ChangedMessageVisibility] = Mutation(CHANGE_MESSAGE_VISIBILITY_DEFINITION)
        self.change_message_visibility_script.default(change_message_visibility_released_order())
        self.send_message_script: Mutation[SendMessageInput, SentMessage] = Mutation(SEND_MESSAGE_DEFINITION)
        self.send_message_script.default(send_message_sent_order())
        self.list_queues_script: Query[ListQueuesInput, QueuePage] = Query(LIST_QUEUES_DEFINITION)
        self.list_queues_script.default(list_queues_queues_default())
        self.create_queue_script: Mutation[CreateQueueInput, QueueIdentity] = Mutation(CREATE_QUEUE_DEFINITION)
        self.create_queue_script.default(create_queue_created_default())
        self.get_queue_url_script: Query[QueueNameInput, QueueIdentity] = Query(GET_QUEUE_URL_DEFINITION)
        self.get_queue_url_script.default(get_queue_url_found_default())
        self.get_queue_attributes_script: Query[QueueURLInput, QueueAttributes] = Query(GET_QUEUE_ATTRIBUTES_DEFINITION)
        self.get_queue_attributes_script.default(get_queue_attributes_attributes_default())
        self.set_queue_attribute_script: Mutation[SetQueueAttributeInput, QueueIdentity] = Mutation(SET_QUEUE_ATTRIBUTE_DEFINITION)
        self.set_queue_attribute_script.default(set_queue_attribute_updated_default())
        self.delete_queue_script: Mutation[QueueURLInput, QueueIdentity] = Mutation(DELETE_QUEUE_DEFINITION)
        self.delete_queue_script.default(delete_queue_deleted_default())
        self._connection = new_connection_with_operations(
            receive_messages=self.receive_messages_script,
            delete_message=self.delete_message_script,
            change_message_visibility=self.change_message_visibility_script,
            send_message=self.send_message_script,
            list_queues=self.list_queues_script,
            create_queue=self.create_queue_script,
            get_queue_url=self.get_queue_url_script,
            get_queue_attributes=self.get_queue_attributes_script,
            set_queue_attribute=self.set_queue_attribute_script,
            delete_queue=self.delete_queue_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_sqs.sqsmock")

__all__ = [
    "Mock",
    "receive_messages_received",
    "receive_messages_empty",
    "receive_messages_provider_rejected",
    "receive_messages_invalid_response",
    "receive_messages_defect",
    "receive_messages_retry",
    "receive_messages_paid_order",
    "receive_messages_no_order",
    "receive_messages_receive_denied",
    "delete_message_deleted",
    "delete_message_receipt_handle_invalid",
    "delete_message_provider_rejected",
    "delete_message_defect",
    "delete_message_retry",
    "delete_message_acknowledged_order",
    "delete_message_expired_receipt",
    "delete_message_delete_denied",
    "change_message_visibility_changed",
    "change_message_visibility_receipt_handle_invalid",
    "change_message_visibility_provider_rejected",
    "change_message_visibility_defect",
    "change_message_visibility_retry",
    "change_message_visibility_released_order",
    "change_message_visibility_expired_visibility_receipt",
    "change_message_visibility_visibility_denied",
    "send_message_sent",
    "send_message_provider_rejected",
    "send_message_uncertain",
    "send_message_defect",
    "send_message_retry",
    "send_message_sent_order",
    "list_queues_page",
    "list_queues_provider_rejected",
    "list_queues_invalid_response",
    "list_queues_defect",
    "list_queues_retry",
    "list_queues_queues_default",
    "create_queue_created",
    "create_queue_provider_rejected",
    "create_queue_invalid_response",
    "create_queue_defect",
    "create_queue_retry",
    "create_queue_created_default",
    "get_queue_url_found",
    "get_queue_url_missing",
    "get_queue_url_provider_rejected",
    "get_queue_url_invalid_response",
    "get_queue_url_defect",
    "get_queue_url_retry",
    "get_queue_url_found_default",
    "get_queue_attributes_found",
    "get_queue_attributes_missing",
    "get_queue_attributes_provider_rejected",
    "get_queue_attributes_invalid_response",
    "get_queue_attributes_defect",
    "get_queue_attributes_retry",
    "get_queue_attributes_attributes_default",
    "set_queue_attribute_updated",
    "set_queue_attribute_provider_rejected",
    "set_queue_attribute_defect",
    "set_queue_attribute_retry",
    "set_queue_attribute_updated_default",
    "delete_queue_deleted",
    "delete_queue_provider_rejected",
    "delete_queue_defect",
    "delete_queue_retry",
    "delete_queue_deleted_default",
]
