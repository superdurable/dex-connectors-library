# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Register the runnable Python example with a mock connection."""

import dex

from dex_connectors.mixpanel.mixpanelmock import Mock
from examples.event_track.flow import FLOW_TYPE, EventTrackFlow


def test_example_registers_with_mock_connection() -> None:
    flow = EventTrackFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


def test_existing_event_only_connection_signatures() -> None:
    from dex_connectors.sdk import ConnectionRef

    from dex_connectors.mixpanel import Connection, new_connection_with_operations

    operations = Mock()
    reference = ConnectionRef("mixpanel", "mixpanel")
    for connection in (
        Connection(reference, operations.track_event_script, operations.export_events_script),
        new_connection_with_operations(
            operations.track_event_script, operations.export_events_script, reference
        ),
    ):
        assert connection.track_event() is operations.track_event_script
        assert connection.export_events() is operations.export_events_script
        dex.Registry([EventTrackFlow(connection)], allow_async_handlers=True)
