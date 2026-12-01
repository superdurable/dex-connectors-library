# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Search public story summaries or create, rename, and remove a test Story."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.shortcut import (
    Connection,
    CreateStoryInput,
    DeleteStoryInput,
    DeleteStoryOutput,
    SearchStoriesInput,
    SearchStoriesOutput,
    StoryMetadata,
    UpdateStoryInput,
    new_create_story_step,
    new_delete_story_step,
    new_search_stories_step,
    new_update_story_step,
)

CONNECTION_NAME = "shortcut"


@dataclass(frozen=True, slots=True)
class StoryLifecycleRequest:
    """A test workflow state, initial title, and replacement title."""

    workflow_state_id: str = field(metadata={"dex_json_name": "workflowStateId"})
    title: str
    updated_title: str = field(metadata={"dex_json_name": "updatedTitle"})


_REQUEST = dex.Attribute("shortcut-test-story-request", StoryLifecycleRequest)


# dex:group group-id:shortcut-story group-label:"Shortcut Story"
# dex:explanation text:"Return the story summaries from this page."
class _Listed(dex.Step[QueryResult[SearchStoriesOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[SearchStoriesOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:shortcut-story group-label:"Shortcut Story"
# dex:explanation text:"Persist the title and begin creating a disposable test story."
class _StartLifecycle(dex.Step[StoryLifecycleRequest]):
    def execute(self, context: dex.Context, input: StoryLifecycleRequest) -> dex.StepDecision:
        _REQUEST.set(context, input)
        return dex.go_to(dex.StepRef("CreateShortcutTestStory"), input)


# dex:group group-id:shortcut-story group-label:"Shortcut Story"
# dex:explanation text:"Rename the newly created Story by its provider ID."
class _Created(dex.Step[MutationResult[StoryMetadata]]):
    def execute(self, context: dex.Context, input: MutationResult[StoryMetadata]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("UpdateShortcutTestStory"),
            UpdateStoryInput(input.value.story_id, request.updated_title),
        )


# dex:group group-id:shortcut-story group-label:"Shortcut Story"
# dex:explanation text:"Remove the same test Story after its title is changed."
class _Updated(dex.Step[MutationResult[StoryMetadata]]):
    def execute(self, context: dex.Context, input: MutationResult[StoryMetadata]) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("DeleteShortcutTestStory"), DeleteStoryInput(input.value.story_id))


# dex:group group-id:shortcut-story group-label:"Shortcut Story"
# dex:explanation text:"Return the ID of the test Story that was removed."
class _Deleted(dex.Step[MutationResult[DeleteStoryOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[DeleteStoryOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _create_input(request: StoryLifecycleRequest) -> CreateStoryInput:
    return CreateStoryInput(request.title, "chore", request.workflow_state_id)


class StorySearchFlow(dex.Flow[SearchStoriesInput]):
    """Search stories through the static Shortcut connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind a page lookup to this connection."""
        self.complete = _Listed()
        self.search_stories = new_search_stories_step(
            step_type="SearchShortcutStories",
            step_input_type=SearchStoriesInput,
            annotations={
                "groupId": "shortcut-story",
                "groupLabel": "Shortcut Story",
                "explanation": "Search one page of compact story summaries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable search Flow identity."""
        return "ShortcutStorySearchPython"

    def get_steps(self) -> dex.StepList[SearchStoriesInput]:
        """Register the search and its completion Step."""
        return dex.StepList.start_step(self.search_stories).other_steps(self.complete)


class StoryLifecycleFlow(dex.Flow[StoryLifecycleRequest]):
    """Create, rename, and remove a disposable Story."""

    def __init__(self, connection: Connection) -> None:
        """Bind the three Story mutations to the static connection."""
        self.start = _StartLifecycle()
        self.created = _Created()
        self.updated = _Updated()
        self.deleted = _Deleted()
        self.create = new_create_story_step(
            step_type="CreateShortcutTestStory",
            step_input_type=StoryLifecycleRequest,
            annotations={
                "groupId": "shortcut-story",
                "groupLabel": "Shortcut Story",
                "explanation": "Create a disposable story in the supplied test workflow state.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_create_input,
            created=self.created,
        )
        self.update = new_update_story_step(
            step_type="UpdateShortcutTestStory",
            step_input_type=UpdateStoryInput,
            annotations={
                "groupId": "shortcut-story",
                "groupLabel": "Shortcut Story",
                "explanation": "Set the title on the newly created Story.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.updated,
        )
        self.delete = new_delete_story_step(
            step_type="DeleteShortcutTestStory",
            step_input_type=DeleteStoryInput,
            annotations={
                "groupId": "shortcut-story",
                "groupLabel": "Shortcut Story",
                "explanation": "Delete the disposable Story by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self.deleted,
        )

    def get_flow_type(self) -> str:
        """Return the stable lifecycle Flow identity."""
        return "ShortcutTestStoryLifecyclePython"

    def get_steps(self) -> dex.StepList[StoryLifecycleRequest]:
        """Register the create, update, and delete Steps."""
        return dex.StepList.start_step(self.start).other_steps(
            self.create, self.created, self.update, self.updated, self.delete, self.deleted
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the request used to rename the Story after creation."""
        return dex.PersistenceSchema.of(_REQUEST)
