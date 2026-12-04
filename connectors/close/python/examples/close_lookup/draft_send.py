# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Send one email or SMS draft using the close connection."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.close import (
    Connection,
    SendEmailDraftInput,
    SendSMSDraftInput,
    new_send_email_draft_step,
    new_send_sms_draft_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class DraftSendSelection:
    """Supply the typed input of exactly one Close operation."""

    send_email_draft: SendEmailDraftInput | None = field(
        default=None, metadata={"dex_json_name": "sendEmailDraft", "dex_json_omit_default": True}
    )
    send_sms_draft: SendSMSDraftInput | None = field(
        default=None, metadata={"dex_json_name": "sendSMSDraft", "dex_json_omit_default": True}
    )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Select the one Close operation requested by the caller."
class _SelectDraftSend(dex.Step[DraftSendSelection]):
    def get_step_type(self) -> str:
        return "SelectDraftSend"

    def execute(self, context: dex.Context, input: DraftSendSelection) -> dex.StepDecision:
        if sum(value is not None for value in (input.send_email_draft, input.send_sms_draft)) != 1:
            return dex.force_fail("Select exactly one Close operation")
        if input.send_email_draft is not None:
            return dex.go_to(dex.StepRef("SendEmailDraft"), input.send_email_draft)
        if input.send_sms_draft is not None:
            return dex.go_to(dex.StepRef("SendSMSDraft"), input.send_sms_draft)
        return dex.force_fail("Missing Close operation")


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Return the confirmed Close operation output to the caller."
class _ReturnDraftSend(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnDraftSend"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DraftSendFlow(dex.Flow[DraftSendSelection]):
    """Send one email or SMS draft and return the provider result."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectDraftSend()
        self.complete = _ReturnDraftSend()
        self.send_email_draft = new_send_email_draft_step(
            step_type="SendEmailDraft",
            step_input_type=SendEmailDraftInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            sent=dex.StepRef("ReturnDraftSend"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Move the selected email draft to the outbox.",
            },
        )
        self.send_sms_draft = new_send_sms_draft_step(
            step_type="SendSMSDraft",
            step_input_type=SendSMSDraftInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            sent=dex.StepRef("ReturnDraftSend"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Move the selected sms draft to the outbox.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseDraftSendPython"

    def get_steps(self) -> dex.StepList[DraftSendSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.send_email_draft, self.send_sms_draft, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
