# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable read-only Gmail mailbox Flows."""

import asyncio
import os
import tempfile

import dex
from dex_connectors.sdk import QueryResult
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.google_gmail import (
    Connection,
    GetLabelInput,
    GetThreadInput,
    Label,
    LabelsList,
    ListLabelsInput,
    ListMessagesInput,
    ListThreadsInput,
    MessagesPage,
    Thread,
    ThreadsPage,
    new_get_label_step,
    new_get_thread_step,
    new_list_labels_step,
    new_list_messages_step,
    new_list_threads_step,
    new_project_connection,
)

CONNECTION_NAME = "gmail-inbox"


# dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
# dex:explanation text:"Return matching message and thread IDs."
class _CompleteMailboxMessageSearch(dex.Step[QueryResult[MessagesPage]]):
    def execute(self, context: dex.Context, input: QueryResult[MessagesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MailboxMessageSearchFlow(dex.Flow[ListMessagesInput]):
    """Return matching message and thread IDs."""

    def __init__(self, connection: Connection) -> None:
        """Bind the query to the named Gmail connection."""
        self.complete = _CompleteMailboxMessageSearch()
        self.query = new_list_messages_step(
            step_type="GmailMailboxMessageSearchRequest",
            step_input_type=ListMessagesInput,
            annotations={
                "groupId": "gmail-mailbox",
                "groupLabel": "Gmail mailbox",
                "explanation": "Return matching message and thread IDs.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "GmailMailboxMessageSearch"

    def get_steps(self) -> dex.StepList[ListMessagesInput]:
        """Register the query and completion Steps."""
        return dex.StepList.start_step(self.query).other_steps(self.complete)


# dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
# dex:explanation text:"Return matching conversation IDs and snippets."
class _CompleteMailboxThreadSearch(dex.Step[QueryResult[ThreadsPage]]):
    def execute(self, context: dex.Context, input: QueryResult[ThreadsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MailboxThreadSearchFlow(dex.Flow[ListThreadsInput]):
    """Return matching conversation IDs and snippets."""

    def __init__(self, connection: Connection) -> None:
        """Bind the query to the named Gmail connection."""
        self.complete = _CompleteMailboxThreadSearch()
        self.query = new_list_threads_step(
            step_type="GmailMailboxThreadSearchRequest",
            step_input_type=ListThreadsInput,
            annotations={
                "groupId": "gmail-mailbox",
                "groupLabel": "Gmail mailbox",
                "explanation": "Return matching conversation IDs and snippets.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "GmailMailboxThreadSearch"

    def get_steps(self) -> dex.StepList[ListThreadsInput]:
        """Register the query and completion Steps."""
        return dex.StepList.start_step(self.query).other_steps(self.complete)


# dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
# dex:explanation text:"Decode the messages in one Gmail conversation."
class _CompleteMailboxThreadRead(dex.Step[QueryResult[Thread]]):
    def execute(self, context: dex.Context, input: QueryResult[Thread]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MailboxThreadReadFlow(dex.Flow[GetThreadInput]):
    """Decode the messages in one Gmail conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the query to the named Gmail connection."""
        self.complete = _CompleteMailboxThreadRead()
        self.query = new_get_thread_step(
            step_type="GmailMailboxThreadReadRequest",
            step_input_type=GetThreadInput,
            annotations={
                "groupId": "gmail-mailbox",
                "groupLabel": "Gmail mailbox",
                "explanation": "Decode the messages in one Gmail conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "GmailMailboxThreadRead"

    def get_steps(self) -> dex.StepList[GetThreadInput]:
        """Register the query and completion Steps."""
        return dex.StepList.start_step(self.query).other_steps(self.complete)


# dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
# dex:explanation text:"Return the labels visible in the mailbox."
class _CompleteMailboxLabelList(dex.Step[QueryResult[LabelsList]]):
    def execute(self, context: dex.Context, input: QueryResult[LabelsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MailboxLabelListFlow(dex.Flow[ListLabelsInput]):
    """Return the labels visible in the mailbox."""

    def __init__(self, connection: Connection) -> None:
        """Bind the query to the named Gmail connection."""
        self.complete = _CompleteMailboxLabelList()
        self.query = new_list_labels_step(
            step_type="GmailMailboxLabelListRequest",
            step_input_type=ListLabelsInput,
            annotations={
                "groupId": "gmail-mailbox",
                "groupLabel": "Gmail mailbox",
                "explanation": "Return the labels visible in the mailbox.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "GmailMailboxLabelList"

    def get_steps(self) -> dex.StepList[ListLabelsInput]:
        """Register the query and completion Steps."""
        return dex.StepList.start_step(self.query).other_steps(self.complete)


# dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
# dex:explanation text:"Return one label and its message and thread counts."
class _CompleteMailboxLabelRead(dex.Step[QueryResult[Label]]):
    def execute(self, context: dex.Context, input: QueryResult[Label]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class MailboxLabelReadFlow(dex.Flow[GetLabelInput]):
    """Return one label and its message and thread counts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the query to the named Gmail connection."""
        self.complete = _CompleteMailboxLabelRead()
        self.query = new_get_label_step(
            step_type="GmailMailboxLabelReadRequest",
            step_input_type=GetLabelInput,
            annotations={
                "groupId": "gmail-mailbox",
                "groupLabel": "Gmail mailbox",
                "explanation": "Return one label and its message and thread counts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "GmailMailboxLabelRead"

    def get_steps(self) -> dex.StepList[GetLabelInput]:
        """Register the query and completion Steps."""
        return dex.StepList.start_step(self.query).other_steps(self.complete)


async def run_worker() -> None:
    """Read project credentials and serve the five read-only mailbox Flows."""
    project = await load_from_environment()
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        try:
            registry = dex.Registry(
                [
                    MailboxMessageSearchFlow(connection),
                    MailboxThreadSearchFlow(connection),
                    MailboxThreadReadFlow(connection),
                    MailboxLabelListFlow(connection),
                    MailboxLabelReadFlow(connection),
                ],
                allow_async_handlers=True,
            )
            with tempfile.TemporaryDirectory(prefix="dex-gmail-mailbox-") as cache_dir:
                cache = dex.open_blob_cache(dex.BlobCacheConfig(cache_dir, 64 * 1024 * 1024))
                try:
                    address = os.environ.get("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801")
                    async with dex.AsyncWorker(
                        registry, cache, dex.WorkerOptions(server_address=address)
                    ) as worker:
                        await worker.start()
                finally:
                    cache.close()
        finally:
            await connection.aclose()
    finally:
        await project.close()


if __name__ == "__main__":
    asyncio.run(run_worker())
