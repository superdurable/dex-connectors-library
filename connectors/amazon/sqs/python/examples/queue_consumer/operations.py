# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable AmazonSQS read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amazon_sqs import (
    Connection,
    CreateQueueInput,
    ListQueuesInput,
    QueueAttributes,
    QueueIdentity,
    QueueNameInput,
    QueuePage,
    QueueURLInput,
    SendMessageInput,
    SentMessage,
    SetQueueAttributeInput,
    new_create_queue_step,
    new_delete_queue_step,
    new_get_queue_attributes_step,
    new_get_queue_url_step,
    new_list_queues_step,
    new_send_message_step,
    new_set_queue_attribute_step,
)

CONNECTION_NAME = "amazon-sqs-orders"


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the sent result."
class _SendMessageCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "AmazonSQSSendMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendMessageFlow(dex.Flow[SendMessageInput]):
    """Send one message to an Amazon SQS queue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendMessageCompleted()
        self._operation = new_send_message_step(
            step_type="AmazonSQSSendMessage",
            step_input_type=SendMessageInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "Send one message to an Amazon SQS queue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSSendMessagePython"

    def get_steps(self) -> dex.StepList[SendMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the page result."
class _ListQueuesCompleted(dex.Step[QueryResult[QueuePage]]):
    def get_step_type(self) -> str:
        return "AmazonSQSListQueuesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QueuePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListQueuesFlow(dex.Flow[ListQueuesInput]):
    """List one bounded page of Amazon SQS queues."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListQueuesCompleted()
        self._operation = new_list_queues_step(
            step_type="AmazonSQSListQueues",
            step_input_type=ListQueuesInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "List one bounded page of Amazon SQS queues.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            page=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSListQueuesPython"

    def get_steps(self) -> dex.StepList[ListQueuesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the created result."
class _CreateQueueCompleted(dex.Step[MutationResult[QueueIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSQSCreateQueueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[QueueIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateQueueFlow(dex.Flow[CreateQueueInput]):
    """Create an Amazon SQS queue with explicit settings."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateQueueCompleted()
        self._operation = new_create_queue_step(
            step_type="AmazonSQSCreateQueue",
            step_input_type=CreateQueueInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "Create an Amazon SQS queue with explicit settings.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSCreateQueuePython"

    def get_steps(self) -> dex.StepList[CreateQueueInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the found result."
class _GetQueueURLCompleted(dex.Step[QueryResult[QueueIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSQSGetQueueURLCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QueueIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetQueueURLFlow(dex.Flow[QueueNameInput]):
    """Resolve an Amazon SQS queue name to its URL."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetQueueURLCompleted()
        self._operation = new_get_queue_url_step(
            step_type="AmazonSQSGetQueueURL",
            step_input_type=QueueNameInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "Resolve an Amazon SQS queue name to its URL.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSGetQueueURLPython"

    def get_steps(self) -> dex.StepList[QueueNameInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the found result."
class _GetQueueAttributesCompleted(dex.Step[QueryResult[QueueAttributes]]):
    def get_step_type(self) -> str:
        return "AmazonSQSGetQueueAttributesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QueueAttributes]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetQueueAttributesFlow(dex.Flow[QueueURLInput]):
    """Read settings from an Amazon SQS queue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetQueueAttributesCompleted()
        self._operation = new_get_queue_attributes_step(
            step_type="AmazonSQSGetQueueAttributes",
            step_input_type=QueueURLInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "Read settings from an Amazon SQS queue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSGetQueueAttributesPython"

    def get_steps(self) -> dex.StepList[QueueURLInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the updated result."
class _SetQueueAttributeCompleted(dex.Step[MutationResult[QueueIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSQSSetQueueAttributeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[QueueIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetQueueAttributeFlow(dex.Flow[SetQueueAttributeInput]):
    """Replace one setting on an Amazon SQS queue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetQueueAttributeCompleted()
        self._operation = new_set_queue_attribute_step(
            step_type="AmazonSQSSetQueueAttribute",
            step_input_type=SetQueueAttributeInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "Replace one setting on an Amazon SQS queue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSSetQueueAttributePython"

    def get_steps(self) -> dex.StepList[SetQueueAttributeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sqs group-label:"Amazon SQS"
# dex:explanation text:"Return the deleted result."
class _DeleteQueueCompleted(dex.Step[MutationResult[QueueIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSQSDeleteQueueCompleted"

    def execute(self, context: dex.Context, input: MutationResult[QueueIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteQueueFlow(dex.Flow[QueueURLInput]):
    """Delete an Amazon SQS queue and its messages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteQueueCompleted()
        self._operation = new_delete_queue_step(
            step_type="AmazonSQSDeleteQueue",
            step_input_type=QueueURLInput,
            annotations={
                "groupId": "amazon-sqs",
                "groupLabel": "Amazon SQS",
                "explanation": "Delete an Amazon SQS queue and its messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSQSDeleteQueuePython"

    def get_steps(self) -> dex.StepList[QueueURLInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
