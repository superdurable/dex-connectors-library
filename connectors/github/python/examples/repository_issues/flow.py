# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one page of GitHub issues using either GitHub OAuth method."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.github import Connection, IssuePage, ListIssuesInput, new_list_issues_step

CONNECTION_NAME = "github-repository-issues"


# dex:group group-id:repository-issues group-label:"GitHub repository issues"
# dex:explanation text:"Complete with the issue summaries and next page number."
class ReturnIssuePage(dex.Step[QueryResult[IssuePage]]):
    """Return the issue page to the caller."""

    def execute(self, context: dex.Context, input: QueryResult[IssuePage]) -> dex.StepDecision:
        """Persist the page as the Flow result."""
        return dex.graceful_complete(input.value)


class RepositoryIssuesFlow(dex.Flow[ListIssuesInput]):
    """Read a page of issues with caller-supplied filters."""

    def __init__(self, connection: Connection) -> None:
        """Register the query and the completion step."""
        self.complete = ReturnIssuePage()
        self.issues = new_list_issues_step(
            step_type="ListIssues",
            step_input_type=ListIssuesInput,
            annotations={
                "groupId": "repository-issues",
                "groupLabel": "GitHub repository issues",
                "explanation": "Read matching issues, keeping their bounded Markdown bodies.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable identity under which the Worker registers this Flow."""
        return "GitHubRepositoryIssuesPython"

    def get_steps(self) -> dex.StepList[ListIssuesInput]:
        """Complete when GitHub returns a valid page."""
        return dex.StepList.start_step(self.issues).other_steps(self.complete)
