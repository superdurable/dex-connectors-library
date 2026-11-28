# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable RabbitMQ message publication Flow using getPublishedMessage."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.rabbitmq import (
    Connection,
    PublishedMessage,
    PublishMessageInput,
    new_publish_message_step,
)

FLOW_TYPE = "RabbitMQPublishMessagePython"
CONNECTION_NAME = "rabbitmq"
_CALL_STEP_TYPE = "CallPublishMessage"
_RESULT = dex.Attribute("rabbitmq-published-message", PublishedMessage)


@dataclass(frozen=True)
class PublishRequest:
    """Route one UTF-8 payload in the selected virtual host."""

    virtual_host: str
    exchange: str
    routing_key: str
    payload: str


def map_to_operation_input(request: PublishRequest) -> PublishMessageInput:
    """Build the connector input for this publication."""
    return PublishMessageInput(request.virtual_host, request.exchange, request.routing_key, request.payload)


# dex:group group-id:rabbitmq group-label:"RabbitMQ"
# dex:explanation text:"Start the RabbitMQ request."
class _StartRequest(dex.Step[PublishRequest]):
    def get_step_type(self) -> str:
        return "StartRabbitMQPublish"

    def execute(self, context: dex.Context, input: PublishRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallPublishMessage"), input)


# dex:group group-id:rabbitmq group-label:"RabbitMQ"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[MutationResult[PublishedMessage]]):
    def get_step_type(self) -> str:
        return "CompleteRabbitMQPublish"

    def execute(self, context: dex.Context, input: MutationResult[PublishedMessage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class PublishMessageFlow(dex.Flow[PublishRequest]):
    """Publish one message through the static rabbitmq connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("message publication requires the static rabbitmq connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_publish_message_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=PublishRequest,
            annotations={
                "groupId": "rabbitmq",
                "groupLabel": "RabbitMQ",
                "explanation": "Publish one UTF-8 message to the exchange.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            max_sends_override=2,
            published=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "RabbitMQPublishMessagePython"

    def get_steps(self) -> dex.StepList[PublishRequest]:
        """Register the start, publish, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
