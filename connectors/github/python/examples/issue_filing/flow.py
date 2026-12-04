# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""File a GitHub issue and add an acknowledgment to that specific issue."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.github import (
    Connection,
    CreatedIssue,
    CreatedIssueComment,
    CreateIssueCommentInput,
    CreateIssueInput,
    new_create_issue_comment_step,
    new_create_issue_step,
)

CONNECTION_NAME = "github-issue-filing"


# dex:group group-id:issue-filing group-label:"GitHub issue filing"
# dex:explanation text:"Use the issue number confirmed by GitHub to address the acknowledgment."
class PrepareAcknowledgment(dex.Step[MutationResult[CreatedIssue]]):
    """Address the acknowledgment to the confirmed repository issue."""

    def execute(self, context: dex.Context, input: MutationResult[CreatedIssue]) -> dex.StepDecision:
        """Build the comment input from the issue creation result."""
        issue = input.value
        return dex.go_to(
            dex.StepRef("CommentOnIssue"),
            CreateIssueCommentInput(
                owner=issue.owner,
                repository=issue.repository,
                issue_number=issue.number,
                body="Filed for triage.",
            ),
        )


# dex:group group-id:issue-filing group-label:"GitHub issue filing"
# dex:explanation text:"Complete with the issue number and the ID and URL of its acknowledgment."
class ReturnAcknowledgment(dex.Step[MutationResult[CreatedIssueComment]]):
    """Return the issue and comment identities."""

    def execute(self, context: dex.Context, input: MutationResult[CreatedIssueComment]) -> dex.StepDecision:
        """Persist the comment confirmation as the Flow result."""
        return dex.graceful_complete(input.value)


class IssueFilingFlow(dex.Flow[CreateIssueInput]):
    """Open the reported issue and leave a triage comment."""

    def __init__(self, connection: Connection, *, issue_send_limit: int | None = None) -> None:
        """Bind both Steps, optionally overriding the issue creation send cap."""
        self.prepare = PrepareAcknowledgment()
        self.complete = ReturnAcknowledgment()
        self.create = new_create_issue_step(
            step_type="CreateIssue",
            step_input_type=CreateIssueInput,
            annotations={
                "groupId": "issue-filing",
                "groupLabel": "GitHub issue filing",
                "explanation": "Open the reported repository issue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self.prepare,
            max_sends_override=issue_send_limit,
        )
        self.comment = new_create_issue_comment_step(
            step_type="CommentOnIssue",
            step_input_type=CreateIssueCommentInput,
            annotations={
                "groupId": "issue-filing",
                "groupLabel": "GitHub issue filing",
                "explanation": "Acknowledge the issue on GitHub.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Worker registration name."""
        return "GitHubIssueFilingPython"

    def get_steps(self) -> dex.StepList[CreateIssueInput]:
        """Start with issue creation and finish when the comment is confirmed."""
        return dex.StepList.start_step(self.create).other_steps(self.prepare, self.comment, self.complete)
