# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Look up an X profile and search its recent public Posts."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.x_twitter import (
    Connection,
    GetUserInput,
    PostPage,
    SearchRecentPostsInput,
    UserMetadata,
    new_get_user_step,
    new_search_recent_posts_step,
)

CONNECTION_NAME = "x-twitter"


@dataclass(frozen=True, slots=True)
class AuthorSelection:
    """Public X handle, without the leading @."""

    username: str


# dex:group group-id:x group-label:"X"
# dex:explanation text:"Search the last seven days using the handle returned by X."
class _SearchAuthor(dex.Step[QueryResult[UserMetadata]]):
    def get_step_type(self) -> str:
        return "SearchVerifiedAuthor"

    def execute(self, context: dex.Context, input: QueryResult[UserMetadata]) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ReadRecentAuthorPosts"),
            SearchRecentPostsInput(query="from:" + input.value.username, max_results=10),
        )


# dex:group group-id:x group-label:"X"
# dex:explanation text:"Return the matching Posts and continuation token."
class _ReturnPage(dex.Step[QueryResult[PostPage]]):
    def get_step_type(self) -> str:
        return "ReturnRecentAuthorPosts"

    def execute(self, context: dex.Context, input: QueryResult[PostPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AuthorPostsFlow(dex.Flow[AuthorSelection]):
    """Verify a handle and return its first page of recent public Posts."""

    def __init__(self, connection: Connection) -> None:
        self.search_author = _SearchAuthor()
        self.complete = _ReturnPage()
        self.profile = new_get_user_step(
            step_type="ReadAuthorProfile",
            step_input_type=AuthorSelection,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: GetUserInput(request.username),
            annotations={
                "groupId": "x",
                "groupLabel": "X",
                "explanation": "Verify the public author profile.",
            },
            found=self.search_author,
        )
        self.search = new_search_recent_posts_step(
            step_type="ReadRecentAuthorPosts",
            step_input_type=SearchRecentPostsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={
                "groupId": "x",
                "groupLabel": "X",
                "explanation": "Read the first page of recent Posts by the author.",
            },
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "XRecentAuthorPostsPython"

    def get_steps(self) -> dex.StepList[AuthorSelection]:
        """Register the lookups and their result handlers."""
        return dex.StepList.start_step(self.profile).other_steps(
            self.search_author, self.search, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Only the final page is returned."""
        return dex.PersistenceSchema.of()
