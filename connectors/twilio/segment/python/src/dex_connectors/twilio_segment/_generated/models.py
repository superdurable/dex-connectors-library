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


# CreateSourceInput creates a Source type whose metadata needs no secret settings.
@dataclass(frozen=True, slots=True)
class CreateSourceInput:
    # Slug is the unique Source slug in the Workspace.
    slug: str = ''
    # MetadataID identifies a Source type from Segment's Source catalog.
    metadata_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'metadataId'})
    # Enabled controls whether the new Source accepts events.
    enabled: bool = False


setattr(CreateSourceInput, '__module__', 'dex_connectors.twilio_segment.models')


# SourceProfile excludes write keys and Source settings.
@dataclass(frozen=True, slots=True)
class SourceProfile:
    # ID is the Segment Source ID.
    id: str = ''
    # Slug is the Source's human-readable identifier.
    slug: str = ''
    # Name is the optional display name, which may be blank.
    name: str = ''


setattr(SourceProfile, '__module__', 'dex_connectors.twilio_segment.models')


# DeleteSourceInput identifies one Source to delete.
@dataclass(frozen=True, slots=True)
class DeleteSourceInput:
    # SourceID is the opaque Segment Source ID.
    source_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceId'})


setattr(DeleteSourceInput, '__module__', 'dex_connectors.twilio_segment.models')


# DeletedSource identifies a Source that Segment deleted or found absent.
@dataclass(frozen=True, slots=True)
class DeletedSource:
    # SourceID is the opaque Segment Source ID.
    source_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceId'})


setattr(DeletedSource, '__module__', 'dex_connectors.twilio_segment.models')


# GetSourceInput selects a Source by its non-secret Segment ID.
@dataclass(frozen=True, slots=True)
class GetSourceInput:
    # SourceID is the opaque ID returned by the Segment Public API.
    source_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceId'})


setattr(GetSourceInput, '__module__', 'dex_connectors.twilio_segment.models')


# ListSourcesInput selects a page of Sources in the token's Workspace.
@dataclass(frozen=True, slots=True)
class ListSourcesInput:
    # Count limits the page size; zero uses the provider default.
    count: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Cursor is the opaque cursor returned by an earlier page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSourcesInput, '__module__', 'dex_connectors.twilio_segment.models')


# SourcePage contains public Source identities without write keys.
@dataclass(frozen=True, slots=True)
class SourcePage:
    # Sources contains one page of Source identities.
    sources: tuple[SourceProfile, ...] = ()
    # CurrentCursor identifies this page for a subsequent list request.
    current_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'currentCursor'})
    # TotalEntries is the total count reported by Segment.
    total_entries: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalEntries'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sources', _replace_nil_slices(self.sources, 1))


SourcePage.__annotations__['sources'] = tuple[SourceProfile, ...] | None
SourcePage.__dataclass_fields__['sources'].type = tuple[SourceProfile, ...] | None
setattr(SourcePage, '__module__', 'dex_connectors.twilio_segment.models')


# UpdateSourceInput replaces selected public Source fields.
@dataclass(frozen=True, slots=True)
class UpdateSourceInput:
    # SourceID identifies the Source to change.
    source_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceId'})
    # Name changes the display name when provided; an empty string clears it.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Enabled changes whether this Source accepts data when provided.
    enabled: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateSourceInput, '__module__', 'dex_connectors.twilio_segment.models')
