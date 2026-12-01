# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update and remove a disposable Facebook Page post."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.meta_facebook_pages import (
    ChangedPost,
    Connection,
    DeletePostInput,
    UpdatePostInput,
    new_delete_post_step,
    new_update_post_step,
)

CONNECTION_NAME = "facebook-pages"


# dex:group group-id:page-post group-label:"Facebook Page Post"
# dex:explanation text:"Return the identity of the deleted post."
class _CompleteDeletion(dex.Step[MutationResult[ChangedPost]]):
    def execute(self, context: dex.Context, input: MutationResult[ChangedPost]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _delete_updated_post(result: MutationResult[ChangedPost]) -> DeletePostInput:
    return DeletePostInput(result.value.post_id)


class UpdateAndDeletePostFlow(dex.Flow[UpdatePostInput]):
    """Replace and then delete a post selected by the caller."""

    def __init__(self, connection: Connection) -> None:
        """Bind both operations to the static Page connection."""
        self.complete = _CompleteDeletion()
        self.delete = new_delete_post_step(
            step_type="DeleteFacebookExamplePost",
            step_input_type=MutationResult[ChangedPost],
            annotations={
                "groupId": "page-post",
                "groupLabel": "Facebook Page Post",
                "explanation": "Delete the disposable post updated by the Flow.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_delete_updated_post,
            deleted=self.complete,
        )
        self.update = new_update_post_step(
            step_type="UpdateFacebookExamplePost",
            step_input_type=UpdatePostInput,
            annotations={
                "groupId": "page-post",
                "groupLabel": "Facebook Page Post",
                "explanation": "Replace the disposable post's message.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self.delete,
        )

    def get_flow_type(self) -> str:
        """Return the stable post management Flow identity."""
        return "FacebookPagesUpdateAndDeletePython"

    def get_steps(self) -> dex.StepList[UpdatePostInput]:
        """Register the update and delete operations in order."""
        return dex.StepList.start_step(self.update).other_steps(self.delete, self.complete)
