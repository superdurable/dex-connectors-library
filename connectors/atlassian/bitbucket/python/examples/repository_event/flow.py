# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Record each verified Bitbucket repository webhook in a Dex Flow."""

import hashlib
from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import (
    TriggerBindingDefinition,
    TriggerEvent,
)

from dex_connectors.atlassian_bitbucket import (
    Connection,
    RepositoryEvent,
    define_repository_event_received_trigger_binding,
)

CONNECTION_NAME = "bitbucket"
BINDING_NAME = "repository-events"
FLOW_ID_PREFIX = "bitbucket-event-"


@dataclass(frozen=True, slots=True)
class RepositoryEventInput:
    """The verified Bitbucket event delivered to one Flow."""

    trigger_event_id: str = field(metadata={"dex_json_name": "triggerEventId"})
    received: RepositoryEvent


repository_event_attribute = dex.Attribute("bitbucket-repository-event", RepositoryEventInput)


def resolve_flow_id(event: TriggerEvent[RepositoryEvent]) -> str:
    """Use the request UUID and event key so Bitbucket redelivery finds the existing Flow."""
    return FLOW_ID_PREFIX + hashlib.sha256(event.id.encode()).hexdigest()


def map_to_flow_input(event: TriggerEvent[RepositoryEvent]) -> RepositoryEventInput:
    """Retain the delivery ID beside the event payload."""
    return RepositoryEventInput(event.id, event.payload)


# dex:group group-id:repository-event group-label:"Repository event"
# dex:explanation text:"Record the verified repository event and complete its Flow."
class RecordRepositoryEvent(dex.Step[RepositoryEventInput]):
    """Persist the delivered repository event and complete the Flow."""

    def get_step_type(self) -> str:
        """Keep the Step identity stable."""
        return "RecordRepositoryEvent"

    def execute(self, context: dex.Context, input: RepositoryEventInput) -> dex.StepDecision:
        """Fail incomplete input; otherwise store the event and finish."""
        if not input.trigger_event_id or not input.received.event_key:
            return dex.force_fail("triggerEventId and received.eventKey are required")
        repository_event_attribute.set(context, input)
        return dex.graceful_complete(input)


class RepositoryEventFlow(dex.Flow[RepositoryEventInput]):
    """One Flow per verified Bitbucket repository event."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Bitbucket connection."""
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("repository event Flow requires the static Bitbucket connection")
        self.record = RecordRepositoryEvent()

    def get_flow_type(self) -> str:
        """Keep the Flow identity stable."""
        return "BitbucketRepositoryEventPython"

    def get_steps(self) -> dex.StepList[RepositoryEventInput]:
        """Record the event in one Step."""
        return dex.StepList.start_step(self.record)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the repository event Attribute."""
        return dex.PersistenceSchema.of(repository_event_attribute)

    def get_connector_trigger_bindings(self) -> list[TriggerBindingDefinition]:
        return [
            define_repository_event_received_trigger_binding(
                connection_name="bitbucket",
                binding_name="repository-events",
            )
        ]
