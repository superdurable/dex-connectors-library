# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List broadcast clicked links from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    BroadcastClickedLinkPage,
    Connection,
    ListBroadcastClickedLinksInput,
    new_list_broadcast_clicked_links_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-broadcast-clicked-links group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastClickedLinkPage."
class _CompleteListBroadcastClickedLinks(dex.Step[QueryResult[BroadcastClickedLinkPage]]):
    def get_step_type(self) -> str:
        return "ReturnListBroadcastClickedLinks"

    def execute(self, context: dex.Context, input: QueryResult[BroadcastClickedLinkPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBroadcastClickedLinksFlow(dex.Flow[ListBroadcastClickedLinksInput]):
    """List broadcast clicked links from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListBroadcastClickedLinks()
        self._read = new_list_broadcast_clicked_links_step(
            step_type="ListBroadcastClickedLinks",
            step_input_type=ListBroadcastClickedLinksInput,
            annotations={
                "groupId": "list-broadcast-clicked-links",
                "groupLabel": "Resend",
                "explanation": "List broadcast clicked links from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListBroadcastClickedLinks"

    def get_steps(self) -> dex.StepList[ListBroadcastClickedLinksInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
