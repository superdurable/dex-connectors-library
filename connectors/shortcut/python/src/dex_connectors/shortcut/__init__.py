# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Shortcut Story Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    CreateStoryOperation,
    Credentials,
    DeleteStoryOperation,
    GetStoryOperation,
    SearchStoriesOperation,
    UpdateStoryOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    CreateStoryInput,
    DeleteStoryInput,
    DeleteStoryOutput,
    GetStoryInput,
    SearchStoriesInput,
    SearchStoriesOutput,
    StoryMetadata,
    UpdateStoryInput,
)
from .steps import (
    new_create_story_step,
    new_delete_story_step,
    new_get_story_step,
    new_search_stories_step,
    new_update_story_step,
)

__all__ = [
    "CreateStoryOperation",
    "DeleteStoryOperation",
    "SearchStoriesOperation",
    "UpdateStoryOperation",
    "CreateStoryInput",
    "DeleteStoryInput",
    "DeleteStoryOutput",
    "SearchStoriesInput",
    "SearchStoriesOutput",
    "UpdateStoryInput",
    "new_create_story_step",
    "new_delete_story_step",
    "new_search_stories_step",
    "new_update_story_step",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetStoryInput",
    "GetStoryOperation",
    "StoryMetadata",
    "new_connection",
    "new_connection_with_operations",
    "new_get_story_step",
    "new_project_connection",
]
