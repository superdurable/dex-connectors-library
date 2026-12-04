# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Buffer idea and post Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.buffer import (
    ChannelsList,
    Connection,
    CreateIdeaInput,
    CreatePostInput,
    CreateScheduledPostInput,
    DeletePostInput,
    EditPostInput,
    GetPostInput,
    IdeaProfile,
    IdeasPage,
    ListChannelsInput,
    ListIdeasInput,
    ListOrganizationsInput,
    ListPostsInput,
    OrganizationsList,
    PostDeleteResult,
    PostProfile,
    PostsList,
    PublishPostNowInput,
    new_create_idea_step,
    new_create_post_step,
    new_create_scheduled_post_step,
    new_delete_post_step,
    new_edit_post_step,
    new_get_post_step,
    new_list_channels_step,
    new_list_ideas_step,
    new_list_organizations_step,
    new_list_posts_step,
    new_publish_post_now_step,
)

CONNECTION_NAME = "buffer"


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the created result."
class _CreateIdeaCompleted(dex.Step[MutationResult[IdeaProfile]]):
    def get_step_type(self) -> str:
        return "BufferCreateIdeaCompleted"

    def execute(self, context: dex.Context, input: MutationResult[IdeaProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateIdeaFlow(dex.Flow[CreateIdeaInput]):
    """Create a text idea in one organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateIdeaCompleted()
        self._operation = new_create_idea_step(
            step_type="BufferCreateIdea",
            step_input_type=CreateIdeaInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Create a text idea in one organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferCreateIdeaPython"

    def get_steps(self) -> dex.StepList[CreateIdeaInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the listed result."
class _ListIdeasCompleted(dex.Step[QueryResult[IdeasPage]]):
    def get_step_type(self) -> str:
        return "BufferListIdeasCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IdeasPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListIdeasFlow(dex.Flow[ListIdeasInput]):
    """List one page of idea IDs, titles, and text in an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListIdeasCompleted()
        self._operation = new_list_ideas_step(
            step_type="BufferListIdeas",
            step_input_type=ListIdeasInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "List one page of idea IDs, titles, and text in an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferListIdeasPython"

    def get_steps(self) -> dex.StepList[ListIdeasInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the listed result."
class _ListOrganizationsCompleted(dex.Step[QueryResult[OrganizationsList]]):
    def get_step_type(self) -> str:
        return "BufferListOrganizationsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrganizationsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrganizationsFlow(dex.Flow[ListOrganizationsInput]):
    """List organization IDs and names available to the API key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrganizationsCompleted()
        self._operation = new_list_organizations_step(
            step_type="BufferListOrganizations",
            step_input_type=ListOrganizationsInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "List organization IDs and names available to the API key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferListOrganizationsPython"

    def get_steps(self) -> dex.StepList[ListOrganizationsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the listed result."
class _ListChannelsCompleted(dex.Step[QueryResult[ChannelsList]]):
    def get_step_type(self) -> str:
        return "BufferListChannelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChannelsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListChannelsFlow(dex.Flow[ListChannelsInput]):
    """List channel IDs, names, and services for an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListChannelsCompleted()
        self._operation = new_list_channels_step(
            step_type="BufferListChannels",
            step_input_type=ListChannelsInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "List channel IDs, names, and services for an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferListChannelsPython"

    def get_steps(self) -> dex.StepList[ListChannelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the found result."
class _GetPostCompleted(dex.Step[QueryResult[PostProfile]]):
    def get_step_type(self) -> str:
        return "BufferGetPostCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PostProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPostFlow(dex.Flow[GetPostInput]):
    """Read one post's ID, text, and channel ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPostCompleted()
        self._operation = new_get_post_step(
            step_type="BufferGetPost",
            step_input_type=GetPostInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Read one post's ID, text, and channel ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferGetPostPython"

    def get_steps(self) -> dex.StepList[GetPostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the listed result."
class _ListPostsCompleted(dex.Step[QueryResult[PostsList]]):
    def get_step_type(self) -> str:
        return "BufferListPostsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PostsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPostsFlow(dex.Flow[ListPostsInput]):
    """List a page of post IDs and text for an organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPostsCompleted()
        self._operation = new_list_posts_step(
            step_type="BufferListPosts",
            step_input_type=ListPostsInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "List a page of post IDs and text for an organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferListPostsPython"

    def get_steps(self) -> dex.StepList[ListPostsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the created result."
class _CreatePostCompleted(dex.Step[MutationResult[PostProfile]]):
    def get_step_type(self) -> str:
        return "BufferCreatePostCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PostProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePostFlow(dex.Flow[CreatePostInput]):
    """Add a text post to one channel queue."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePostCompleted()
        self._operation = new_create_post_step(
            step_type="BufferCreatePost",
            step_input_type=CreatePostInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Add a text post to one channel queue.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferCreatePostPython"

    def get_steps(self) -> dex.StepList[CreatePostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the created result."
class _CreateScheduledPostCompleted(dex.Step[MutationResult[PostProfile]]):
    def get_step_type(self) -> str:
        return "BufferCreateScheduledPostCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PostProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateScheduledPostFlow(dex.Flow[CreateScheduledPostInput]):
    """Create a text post scheduled for a specific UTC time."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateScheduledPostCompleted()
        self._operation = new_create_scheduled_post_step(
            step_type="BufferCreateScheduledPost",
            step_input_type=CreateScheduledPostInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Create a text post scheduled for a specific UTC time.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferCreateScheduledPostPython"

    def get_steps(self) -> dex.StepList[CreateScheduledPostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the created result."
class _PublishPostNowCompleted(dex.Step[MutationResult[PostProfile]]):
    def get_step_type(self) -> str:
        return "BufferPublishPostNowCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PostProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishPostNowFlow(dex.Flow[PublishPostNowInput]):
    """Create a text post for immediate publishing."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PublishPostNowCompleted()
        self._operation = new_publish_post_now_step(
            step_type="BufferPublishPostNow",
            step_input_type=PublishPostNowInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Create a text post for immediate publishing.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferPublishPostNowPython"

    def get_steps(self) -> dex.StepList[PublishPostNowInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the updated result."
class _EditPostCompleted(dex.Step[MutationResult[PostProfile]]):
    def get_step_type(self) -> str:
        return "BufferEditPostCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PostProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EditPostFlow(dex.Flow[EditPostInput]):
    """Replace one queued post's text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _EditPostCompleted()
        self._operation = new_edit_post_step(
            step_type="BufferEditPost",
            step_input_type=EditPostInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Replace one queued post's text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferEditPostPython"

    def get_steps(self) -> dex.StepList[EditPostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:buffer group-label:"Buffer"
# dex:explanation text:"Return the deleted result."
class _DeletePostCompleted(dex.Step[MutationResult[PostDeleteResult]]):
    def get_step_type(self) -> str:
        return "BufferDeletePostCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PostDeleteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePostFlow(dex.Flow[DeletePostInput]):
    """Delete one Buffer post by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePostCompleted()
        self._operation = new_delete_post_step(
            step_type="BufferDeletePost",
            step_input_type=DeletePostInput,
            annotations={
                "groupId": "buffer",
                "groupLabel": "Buffer",
                "explanation": "Delete one Buffer post by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BufferDeletePostPython"

    def get_steps(self) -> dex.StepList[DeletePostInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
