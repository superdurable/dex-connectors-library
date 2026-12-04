# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the SetIssueState Mutation on one GitHub issue."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.github import Connection, SetIssueStateInput, UpdatedIssueState, new_set_issue_state_step

CONNECTION_NAME = "github-issue-updates"


# dex:group group-id:issue-state group-label:"GitHub issue state"
# dex:explanation text:"Return the issue state that GitHub confirmed."
class ReturnUpdatedIssueState(dex.Step[MutationResult[UpdatedIssueState]]):
    """Complete with GitHub's confirmed update."""

    def execute(self, context: dex.Context, input: MutationResult[UpdatedIssueState]) -> dex.StepDecision:
        """Return the typed result of the mutation."""
        return dex.graceful_complete(input.value)


class SetIssueStateFlow(dex.Flow[SetIssueStateInput]):
    """Set an issue's state and optional reason."""

    def __init__(self, connection: Connection) -> None:
        """Bind the operation to the static repository connection."""
        self.complete = ReturnUpdatedIssueState()
        self.update = new_set_issue_state_step(
            step_type="SetIssueState",
            step_input_type=SetIssueStateInput,
            annotations={
                "groupId": "issue-state",
                "groupLabel": "GitHub issue state",
                "explanation": "Set an issue's state and optional reason.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "GitHubSetIssueStatePython"

    def get_steps(self) -> dex.StepList[SetIssueStateInput]:
        """Complete after GitHub confirms the update."""
        return dex.StepList.start_step(self.update).other_steps(self.complete)
