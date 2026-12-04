# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List inbox labels from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, InboxLabelList, ListInboxLabelsInput, new_list_inbox_labels_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-inbox-labels group-label:"Resend"
# dex:explanation text:"Return the projected InboxLabelList."
class _CompleteListInboxLabels(dex.Step[QueryResult[InboxLabelList]]):
    def get_step_type(self) -> str:
        return "ReturnListInboxLabels"

    def execute(self, context: dex.Context, input: QueryResult[InboxLabelList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboxLabelsFlow(dex.Flow[ListInboxLabelsInput]):
    """List inbox labels from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListInboxLabels()
        self._read = new_list_inbox_labels_step(
            step_type="ListInboxLabels",
            step_input_type=ListInboxLabelsInput,
            annotations={
                "groupId": "list-inbox-labels",
                "groupLabel": "Resend",
                "explanation": "List inbox labels from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListInboxLabels"

    def get_steps(self) -> dex.StepList[ListInboxLabelsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
