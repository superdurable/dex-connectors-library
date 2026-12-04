# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Record each verified SNS notification in a Dex Flow."""

import dex
from dex_connectors.sdk import (
    TriggerBindingDefinition,
    TriggerEvent,
)

from dex_connectors.amazon_sns import (
    Connection,
    SNSNotification,
    define_notification_received_trigger_binding,
)

CONNECTION_NAME = "amazon-sns"
BINDING_NAME = "sns-notification"
notification_attribute = dex.Attribute("sns-notification", SNSNotification)


def resolve_flow_id(event: TriggerEvent[SNSNotification]) -> str:
    """Route all redeliveries of an SNS MessageId to the same Flow."""
    return "sns-notification-" + event.id


def map_to_flow_input(event: TriggerEvent[SNSNotification]) -> SNSNotification:
    """Pass the verified publisher payload and its identifiers to the Flow."""
    return event.payload


# dex:group group-id:notification group-label:"Notification"
# dex:explanation text:"Record the verified SNS notification and complete the Flow."
class RecordNotification(dex.Step[SNSNotification]):
    """Persist one verified notification and return it to the application."""

    def get_step_type(self) -> str:
        return "RecordSNSNotification"

    def execute(self, context: dex.Context, input: SNSNotification) -> dex.StepDecision:
        notification_attribute.set(context, input)
        return dex.graceful_complete(input)


class NotificationFlow(dex.Flow[SNSNotification]):
    """Start one Flow for each provider message ID on the selected topic."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("SNS notification intake requires the amazon-sns connection")
        self.record = RecordNotification()

    def get_flow_type(self) -> str:
        return "AmazonSNSNotificationIntakePython"

    def get_steps(self) -> dex.StepList[SNSNotification]:
        return dex.StepList.start_step(self.record)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of(notification_attribute)

    def get_connector_trigger_bindings(self) -> list[TriggerBindingDefinition]:
        return [
            define_notification_received_trigger_binding(
                connection_name="amazon-sns",
                binding_name="sns-notification",
                configuration_ui={
                    "units": [
                        {
                            "id": "notificationTopic",
                            "unitId": "topicARNInput",
                            "label": "Notification topic",
                            "required": True,
                            "description": (
                                "Open https://console.aws.amazon.com/sns > Topics in the connection Region. "
                                "Select the topic whose notifications start this Flow. "
                                "Copy its non-secret ARN, such as "
                                "arn:aws:sns:us-east-1:123456789012:example-topic. "
                                "Blank cannot save the binding."
                            ),
                            "bindings": [{"port": "topicARN", "jsonPointer": "/topicARN"}],
                        }
                    ]
                },
            )
        ]
