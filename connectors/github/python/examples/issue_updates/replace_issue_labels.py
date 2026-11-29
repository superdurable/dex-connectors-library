# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the ReplaceIssueLabels Mutation on one GitHub issue."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.github import (
    Connection,
    ReplacedIssueLabels,
    ReplaceIssueLabelsInput,
    new_replace_issue_labels_step,
)

CONNECTION_NAME = "github-issue-updates"


# dex:group group-id:issue-labels group-label:"GitHub issue labels"
# dex:explanation text:"Return the issue labels that GitHub confirmed."
class ReturnReplacedIssueLabels(dex.Step[MutationResult[ReplacedIssueLabels]]):
    """Complete with GitHub's confirmed update."""

    def execute(self, context: dex.Context, input: MutationResult[ReplacedIssueLabels]) -> dex.StepDecision:
        """Return the typed result of the mutation."""
        return dex.graceful_complete(input.value)


class ReplaceIssueLabelsFlow(dex.Flow[ReplaceIssueLabelsInput]):
    """Replace all labels on the selected issue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the operation to the static repository connection."""
        self.complete = ReturnReplacedIssueLabels()
        self.update = new_replace_issue_labels_step(
            step_type="ReplaceIssueLabels",
            step_input_type=ReplaceIssueLabelsInput,
            annotations={
                "groupId": "issue-labels",
                "groupLabel": "GitHub issue labels",
                "explanation": "Replace all labels on the selected issue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            replaced=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "GitHubReplaceIssueLabelsPython"

    def get_steps(self) -> dex.StepList[ReplaceIssueLabelsInput]:
        """Complete after GitHub confirms the update."""
        return dex.StepList.start_step(self.update).other_steps(self.complete)
