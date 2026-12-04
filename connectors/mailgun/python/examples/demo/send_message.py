# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Mailgun demo Flow using the sendMessage Mutation."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.mailgun import Connection, SendMessageInput, SentMessage, new_send_message_step

CONNECTION_NAME = "mailgun"
_OUTCOME = dex.Attribute("mailgun-sent-message", SentMessage)


@dataclass(frozen=True, slots=True)
class EmailRequest:
    """Send one plain-text email from the verified domain."""

    domain: str
    sender: str
    recipient: str
    subject: str
    text: str


def map_to_operation_input(input: EmailRequest) -> SendMessageInput:
    """Build the provider input from the example form."""
    return SendMessageInput(
        domain_name=input.domain,
        from_=input.sender,
        to=(input.recipient,),
        subject=input.subject,
        text=input.text,
    )


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Select the verified sending domain and email content."
class _StartRequest(dex.Step[EmailRequest]):
    def get_step_type(self) -> str:
        return "StartSendMessage"

    def execute(self, context: dex.Context, input: EmailRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallSendMessage"), input)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Record the confirmed message ID and complete the Flow."
class _CompleteResult(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "CompleteSendMessage"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class SendMessageFlow(dex.Flow[EmailRequest]):
    """Send one message through the static mailgun connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("send example requires the static mailgun connection")
        self._start = _StartRequest()
        self._complete = _CompleteResult()
        self._send = new_send_message_step(
            step_type="CallSendMessage",
            step_input_type=EmailRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Mailgun",
                "explanation": "Call the provider's sendMessage operation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            sent=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MailgunSendMessagePython"

    def get_steps(self) -> dex.StepList[EmailRequest]:
        """Register the start, provider send, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._send, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the confirmed message ID."""
        return dex.PersistenceSchema.of(_OUTCOME)
