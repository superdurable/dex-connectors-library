# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetStoryInput selects a Story by its positive decimal public ID.
@dataclass(frozen=True, slots=True)
class GetStoryInput:
    # StoryID is the non-secret decimal ID from a Shortcut Story URL.
    story_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyId'})


setattr(GetStoryInput, '__module__', 'dex_connectors.shortcut.models')


# StoryMetadata excludes descriptions, comments, owners, and other private fields.
@dataclass(frozen=True, slots=True)
class StoryMetadata:
    # StoryID is the public decimal Story ID.
    story_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyId'})
    # Name is the Story title.
    name: str = ''
    # StoryType is Shortcut's feature, bug, or chore classification.
    story_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyType'})
    # WorkflowStateID is the decimal ID of the current workflow state.
    workflow_state_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'workflowStateId'})
    # Archived reports whether the Story is archived.
    archived: bool = False


setattr(StoryMetadata, '__module__', 'dex_connectors.shortcut.models')


# SearchStoriesInput selects one bounded page from Shortcut's story search.
@dataclass(frozen=True, slots=True)
class SearchStoriesInput:
    # Query is Shortcut search text; it must not be blank.
    query: str = ''
    # Next is the opaque page token returned by a previous search; blank starts at page one.
    next: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is the number of stories, from 1 to 250; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(SearchStoriesInput, '__module__', 'dex_connectors.shortcut.models')


# SearchStoriesOutput contains one page of small story records.
@dataclass(frozen=True, slots=True)
class SearchStoriesOutput:
    # Stories are the matching story summaries.
    stories: tuple[StoryMetadata, ...] = ()
    # Next is the opaque token for the next page, or blank at the end.
    next: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Total is Shortcut's reported matching count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'stories', _replace_nil_slices(self.stories, 1))


SearchStoriesOutput.__annotations__['stories'] = tuple[StoryMetadata, ...] | None
SearchStoriesOutput.__dataclass_fields__['stories'].type = tuple[StoryMetadata, ...] | None
setattr(SearchStoriesOutput, '__module__', 'dex_connectors.shortcut.models')


# CreateStoryInput supplies the minimum fields for a new Shortcut story.
@dataclass(frozen=True, slots=True)
class CreateStoryInput:
    # Name is the story title, 1 to 512 characters.
    name: str = ''
    # StoryType is feature, bug, or chore.
    story_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyType'})
    # WorkflowStateID is the positive decimal ID selected in Shortcut's workflow settings.
    workflow_state_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'workflowStateId'})


setattr(CreateStoryInput, '__module__', 'dex_connectors.shortcut.models')


# UpdateStoryInput sets absolute fields on one existing story.
@dataclass(frozen=True, slots=True)
class UpdateStoryInput:
    # StoryID is the positive decimal public story ID.
    story_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyId'})
    # Name replaces the title when supplied; blank leaves it unchanged.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # WorkflowStateID replaces the state when supplied; blank leaves it unchanged.
    workflow_state_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'workflowStateId', 'dex_json_omit_default': True})
    # Archived replaces the archived flag when supplied; nil leaves it unchanged.
    archived: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateStoryInput, '__module__', 'dex_connectors.shortcut.models')


# DeleteStoryInput identifies a story to delete.
@dataclass(frozen=True, slots=True)
class DeleteStoryInput:
    # StoryID is the positive decimal public story ID.
    story_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyId'})


setattr(DeleteStoryInput, '__module__', 'dex_connectors.shortcut.models')


# DeleteStoryOutput confirms the deleted public story ID.
@dataclass(frozen=True, slots=True)
class DeleteStoryOutput:
    # StoryID is the deleted story ID.
    story_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storyId'})


setattr(DeleteStoryOutput, '__module__', 'dex_connectors.shortcut.models')
