# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable WordPress read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.wordpress import (
    Connection,
    CreatedPost,
    CreatePageInput,
    DeletePageInput,
    DeletePostInput,
    GetPageInput,
    GetUserInput,
    ListPagesInput,
    ListUsersInput,
    Page,
    PagePage,
    UpdatePageInput,
    UpdatePostInput,
    UpdateUserInput,
    User,
    UserPage,
    new_create_page_step,
    new_delete_page_step,
    new_delete_post_step,
    new_get_page_step,
    new_get_user_step,
    new_list_pages_step,
    new_list_users_step,
    new_update_page_step,
    new_update_post_step,
    new_update_user_step,
)

CONNECTION_NAME = "wordpress"


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the updated result."
class _UpdatePostCompleted(dex.Step[MutationResult[CreatedPost]]):
    def get_step_type(self) -> str:
        return "WordPressUpdatePostCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedPost]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePostFlow(dex.Flow[UpdatePostInput]):
    """Replace the editorial fields of a WordPress post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePostCompleted()
        self._operation = new_update_post_step(
            step_type="WordPressUpdatePost",
            step_input_type=UpdatePostInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Replace the editorial fields of a WordPress post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressUpdatePostPython"

    def get_steps(self) -> dex.StepList[UpdatePostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the deleted result."
class _DeletePostCompleted(dex.Step[MutationResult[CreatedPost]]):
    def get_step_type(self) -> str:
        return "WordPressDeletePostCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedPost]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePostFlow(dex.Flow[DeletePostInput]):
    """Move a WordPress post to Trash."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePostCompleted()
        self._operation = new_delete_post_step(
            step_type="WordPressDeletePost",
            step_input_type=DeletePostInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Move a WordPress post to Trash.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressDeletePostPython"

    def get_steps(self) -> dex.StepList[DeletePostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the created result."
class _CreatePageCompleted(dex.Step[MutationResult[Page]]):
    def get_step_type(self) -> str:
        return "WordPressCreatePageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Page]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePageFlow(dex.Flow[CreatePageInput]):
    """Create a WordPress page."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePageCompleted()
        self._operation = new_create_page_step(
            step_type="WordPressCreatePage",
            step_input_type=CreatePageInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Create a WordPress page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressCreatePagePython"

    def get_steps(self) -> dex.StepList[CreatePageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the found result."
class _GetPageCompleted(dex.Step[QueryResult[Page]]):
    def get_step_type(self) -> str:
        return "WordPressGetPageCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Page]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPageFlow(dex.Flow[GetPageInput]):
    """Read one WordPress page by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPageCompleted()
        self._operation = new_get_page_step(
            step_type="WordPressGetPage",
            step_input_type=GetPageInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Read one WordPress page by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressGetPagePython"

    def get_steps(self) -> dex.StepList[GetPageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the listed result."
class _ListPagesCompleted(dex.Step[QueryResult[PagePage]]):
    def get_step_type(self) -> str:
        return "WordPressListPagesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PagePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPagesFlow(dex.Flow[ListPagesInput]):
    """List one WordPress page of pages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPagesCompleted()
        self._operation = new_list_pages_step(
            step_type="WordPressListPages",
            step_input_type=ListPagesInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "List one WordPress page of pages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressListPagesPython"

    def get_steps(self) -> dex.StepList[ListPagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the updated result."
class _UpdatePageCompleted(dex.Step[MutationResult[Page]]):
    def get_step_type(self) -> str:
        return "WordPressUpdatePageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Page]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePageFlow(dex.Flow[UpdatePageInput]):
    """Replace the editorial fields of a WordPress page."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePageCompleted()
        self._operation = new_update_page_step(
            step_type="WordPressUpdatePage",
            step_input_type=UpdatePageInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Replace the editorial fields of a WordPress page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressUpdatePagePython"

    def get_steps(self) -> dex.StepList[UpdatePageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the deleted result."
class _DeletePageCompleted(dex.Step[MutationResult[Page]]):
    def get_step_type(self) -> str:
        return "WordPressDeletePageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Page]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePageFlow(dex.Flow[DeletePageInput]):
    """Move a WordPress page to Trash."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePageCompleted()
        self._operation = new_delete_page_step(
            step_type="WordPressDeletePage",
            step_input_type=DeletePageInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Move a WordPress page to Trash.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressDeletePagePython"

    def get_steps(self) -> dex.StepList[DeletePageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the found result."
class _GetUserCompleted(dex.Step[QueryResult[User]]):
    def get_step_type(self) -> str:
        return "WordPressGetUserCompleted"

    def execute(self, context: dex.Context, input: QueryResult[User]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserFlow(dex.Flow[GetUserInput]):
    """Read a WordPress user summary."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserCompleted()
        self._operation = new_get_user_step(
            step_type="WordPressGetUser",
            step_input_type=GetUserInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Read a WordPress user summary.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressGetUserPython"

    def get_steps(self) -> dex.StepList[GetUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the listed result."
class _ListUsersCompleted(dex.Step[QueryResult[UserPage]]):
    def get_step_type(self) -> str:
        return "WordPressListUsersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUsersFlow(dex.Flow[ListUsersInput]):
    """List one page of WordPress user summaries."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUsersCompleted()
        self._operation = new_list_users_step(
            step_type="WordPressListUsers",
            step_input_type=ListUsersInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "List one page of WordPress user summaries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressListUsersPython"

    def get_steps(self) -> dex.StepList[ListUsersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wordpress group-label:"WordPress"
# dex:explanation text:"Return the updated result."
class _UpdateUserCompleted(dex.Step[MutationResult[User]]):
    def get_step_type(self) -> str:
        return "WordPressUpdateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[User]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateUserFlow(dex.Flow[UpdateUserInput]):
    """Replace the display name of a WordPress user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateUserCompleted()
        self._operation = new_update_user_step(
            step_type="WordPressUpdateUser",
            step_input_type=UpdateUserInput,
            annotations={
                "groupId": "wordpress",
                "groupLabel": "WordPress",
                "explanation": "Replace the display name of a WordPress user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WordPressUpdateUserPython"

    def get_steps(self) -> dex.StepList[UpdateUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
