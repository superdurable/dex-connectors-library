# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateStoryInput, DeleteStoryInput, DeleteStoryOutput, GetStoryInput, SearchStoriesInput, SearchStoriesOutput, StoryMetadata, UpdateStoryInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_STORY_DEFINITION, DEFECT, DELETED, DELETE_STORY_DEFINITION, FOUND, GET_STORY_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SEARCH_STORIES_DEFINITION, UNCERTAIN, UPDATED, UPDATE_STORY_DEFINITION

def get_story_found(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_story_found, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_not_found(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_story_not_found, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_provider_rejected(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_story_provider_rejected, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_invalid_response(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_story_invalid_response, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_defect(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_story_defect, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_retry(failure: Failure, after_seconds: float = 0) -> Case[StoryMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_story_retry, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_found_default() -> Case[StoryMetadata]:
    return Case.branch_result(FOUND, StoryMetadata(story_id='12345', name='Example story', story_type='feature', workflow_state_id='678', archived=False))

setattr(get_story_found_default, '__module__', "dex_connectors.shortcut.shortcutmock")

def get_story_story_missing() -> Case[StoryMetadata]:
    return Case.branch_result(NOT_FOUND, StoryMetadata(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getStory", "Shortcut did not find the story."))

setattr(get_story_story_missing, '__module__', "dex_connectors.shortcut.shortcutmock")

def search_stories_found(value: SearchStoriesOutput, failure: Failure | None = None) -> Case[SearchStoriesOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_stories_found, '__module__', "dex_connectors.shortcut.shortcutmock")

def search_stories_provider_rejected(value: SearchStoriesOutput, failure: Failure | None = None) -> Case[SearchStoriesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_stories_provider_rejected, '__module__', "dex_connectors.shortcut.shortcutmock")

def search_stories_invalid_response(value: SearchStoriesOutput, failure: Failure | None = None) -> Case[SearchStoriesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_stories_invalid_response, '__module__', "dex_connectors.shortcut.shortcutmock")

def search_stories_defect(value: SearchStoriesOutput, failure: Failure | None = None) -> Case[SearchStoriesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_stories_defect, '__module__', "dex_connectors.shortcut.shortcutmock")

def search_stories_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchStoriesOutput]:
    return Case.retry(failure, after_seconds)

setattr(search_stories_retry, '__module__', "dex_connectors.shortcut.shortcutmock")

def search_stories_found_default() -> Case[SearchStoriesOutput]:
    return Case.branch_result(FOUND, SearchStoriesOutput(stories=(StoryMetadata(story_id='12345', name='Example story', story_type='feature', workflow_state_id='678', archived=False),), total=1))

setattr(search_stories_found_default, '__module__', "dex_connectors.shortcut.shortcutmock")

def create_story_created(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_story_created, '__module__', "dex_connectors.shortcut.shortcutmock")

def create_story_provider_rejected(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_story_provider_rejected, '__module__', "dex_connectors.shortcut.shortcutmock")

def create_story_uncertain(value: StoryMetadata, failure: Failure) -> Case[StoryMetadata]:
    return Case.uncertain(value, failure)

setattr(create_story_uncertain, '__module__', "dex_connectors.shortcut.shortcutmock")

def create_story_defect(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_story_defect, '__module__', "dex_connectors.shortcut.shortcutmock")

def create_story_retry(failure: Failure, after_seconds: float = 0) -> Case[StoryMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_story_retry, '__module__', "dex_connectors.shortcut.shortcutmock")

def create_story_created_default() -> Case[StoryMetadata]:
    return Case.branch_result(CREATED, StoryMetadata(story_id='12345', name='Example story', story_type='feature', workflow_state_id='678', archived=False))

setattr(create_story_created_default, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_updated(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_story_updated, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_not_found(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_story_not_found, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_provider_rejected(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_story_provider_rejected, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_invalid_response(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_story_invalid_response, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_defect(value: StoryMetadata, failure: Failure | None = None) -> Case[StoryMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_story_defect, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_retry(failure: Failure, after_seconds: float = 0) -> Case[StoryMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_story_retry, '__module__', "dex_connectors.shortcut.shortcutmock")

def update_story_updated_default() -> Case[StoryMetadata]:
    return Case.branch_result(UPDATED, StoryMetadata(story_id='12345', name='Example story', story_type='feature', workflow_state_id='678', archived=False))

setattr(update_story_updated_default, '__module__', "dex_connectors.shortcut.shortcutmock")

def delete_story_deleted(value: DeleteStoryOutput, failure: Failure | None = None) -> Case[DeleteStoryOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_story_deleted, '__module__', "dex_connectors.shortcut.shortcutmock")

def delete_story_not_found(value: DeleteStoryOutput, failure: Failure | None = None) -> Case[DeleteStoryOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_story_not_found, '__module__', "dex_connectors.shortcut.shortcutmock")

def delete_story_provider_rejected(value: DeleteStoryOutput, failure: Failure | None = None) -> Case[DeleteStoryOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_story_provider_rejected, '__module__', "dex_connectors.shortcut.shortcutmock")

def delete_story_defect(value: DeleteStoryOutput, failure: Failure | None = None) -> Case[DeleteStoryOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_story_defect, '__module__', "dex_connectors.shortcut.shortcutmock")

def delete_story_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteStoryOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_story_retry, '__module__', "dex_connectors.shortcut.shortcutmock")

def delete_story_deleted_default() -> Case[DeleteStoryOutput]:
    return Case.branch_result(DELETED, DeleteStoryOutput(story_id='12345'))

setattr(delete_story_deleted_default, '__module__', "dex_connectors.shortcut.shortcutmock")


class Mock:

    def __init__(self, connection_name: str = "shortcut") -> None:
        self.get_story_script: Query[GetStoryInput, StoryMetadata] = Query(GET_STORY_DEFINITION)
        self.get_story_script.default(get_story_found_default())
        self.search_stories_script: Query[SearchStoriesInput, SearchStoriesOutput] = Query(SEARCH_STORIES_DEFINITION)
        self.search_stories_script.default(search_stories_found_default())
        self.create_story_script: Mutation[CreateStoryInput, StoryMetadata] = Mutation(CREATE_STORY_DEFINITION)
        self.create_story_script.default(create_story_created_default())
        self.update_story_script: Mutation[UpdateStoryInput, StoryMetadata] = Mutation(UPDATE_STORY_DEFINITION)
        self.update_story_script.default(update_story_updated_default())
        self.delete_story_script: Mutation[DeleteStoryInput, DeleteStoryOutput] = Mutation(DELETE_STORY_DEFINITION)
        self.delete_story_script.default(delete_story_deleted_default())
        self._connection = new_connection_with_operations(
            get_story=self.get_story_script,
            search_stories=self.search_stories_script,
            create_story=self.create_story_script,
            update_story=self.update_story_script,
            delete_story=self.delete_story_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.shortcut.shortcutmock")

__all__ = [
    "Mock",
    "get_story_found",
    "get_story_not_found",
    "get_story_provider_rejected",
    "get_story_invalid_response",
    "get_story_defect",
    "get_story_retry",
    "get_story_found_default",
    "get_story_story_missing",
    "search_stories_found",
    "search_stories_provider_rejected",
    "search_stories_invalid_response",
    "search_stories_defect",
    "search_stories_retry",
    "search_stories_found_default",
    "create_story_created",
    "create_story_provider_rejected",
    "create_story_uncertain",
    "create_story_defect",
    "create_story_retry",
    "create_story_created_default",
    "update_story_updated",
    "update_story_not_found",
    "update_story_provider_rejected",
    "update_story_invalid_response",
    "update_story_defect",
    "update_story_retry",
    "update_story_updated_default",
    "delete_story_deleted",
    "delete_story_not_found",
    "delete_story_provider_rejected",
    "delete_story_defect",
    "delete_story_retry",
    "delete_story_deleted_default",
]
