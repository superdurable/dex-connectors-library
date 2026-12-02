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


# ListFeaturesInput selects a page by its opaque, non-secret cursor.
@dataclass(frozen=True, slots=True)
class ListFeaturesInput:
    # PageCursor is blank for the first page or a previous NextCursor value.
    page_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageCursor', 'dex_json_omit_default': True})


setattr(ListFeaturesInput, '__module__', 'dex_connectors.productboard.models')


# FeatureMetadata contains only the feature ID and name.
@dataclass(frozen=True, slots=True)
class FeatureMetadata:
    # ID is the Productboard entity ID.
    id: str = ''
    # Name is the feature name.
    name: str = ''


setattr(FeatureMetadata, '__module__', 'dex_connectors.productboard.models')


# FeaturesPage contains one page and the next opaque cursor, if any.
@dataclass(frozen=True, slots=True)
class FeaturesPage:
    # Features excludes descriptions and other provider fields.
    features: tuple[FeatureMetadata, ...] = ()
    # NextCursor is blank at the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'features', _replace_nil_slices(self.features, 1))


FeaturesPage.__annotations__['features'] = tuple[FeatureMetadata, ...] | None
FeaturesPage.__dataclass_fields__['features'].type = tuple[FeatureMetadata, ...] | None
setattr(FeaturesPage, '__module__', 'dex_connectors.productboard.models')


# GetFeatureInput identifies a Productboard feature.
@dataclass(frozen=True, slots=True)
class GetFeatureInput:
    # FeatureID is the UUID shown in Productboard's feature URL or API response.
    feature_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'featureId'})


setattr(GetFeatureInput, '__module__', 'dex_connectors.productboard.models')


# CreateFeatureInput supplies the name of a new Productboard feature.
@dataclass(frozen=True, slots=True)
class CreateFeatureInput:
    # Name is the nonempty feature name in the workspace.
    name: str = ''
    # ParentComponentID is the UUID of the component that will contain the feature.
    parent_component_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentComponentId'})


setattr(CreateFeatureInput, '__module__', 'dex_connectors.productboard.models')


# RenameFeatureInput replaces a feature name with a new absolute value.
@dataclass(frozen=True, slots=True)
class RenameFeatureInput:
    # FeatureID is the UUID shown in Productboard's feature URL or API response.
    feature_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'featureId'})
    # Name is the new nonempty feature name.
    name: str = ''


setattr(RenameFeatureInput, '__module__', 'dex_connectors.productboard.models')


# DeleteFeatureInput identifies a feature to remove permanently.
@dataclass(frozen=True, slots=True)
class DeleteFeatureInput:
    # FeatureID is the UUID shown in Productboard's feature URL or API response.
    feature_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'featureId'})


setattr(DeleteFeatureInput, '__module__', 'dex_connectors.productboard.models')


# DeletedFeature confirms which feature ID was deleted.
@dataclass(frozen=True, slots=True)
class DeletedFeature:
    # ID is the deleted Productboard entity ID.
    id: str = ''


setattr(DeletedFeature, '__module__', 'dex_connectors.productboard.models')


# ListNotesInput selects a page through an opaque Productboard cursor.
@dataclass(frozen=True, slots=True)
class ListNotesInput:
    # PageCursor is blank for the first page or a previous NextCursor.
    page_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageCursor', 'dex_json_omit_default': True})


setattr(ListNotesInput, '__module__', 'dex_connectors.productboard.models')


# NoteMetadata contains a note's identity without feedback content or owner details.
@dataclass(frozen=True, slots=True)
class NoteMetadata:
    # ID is the Productboard note UUID.
    id: str = ''
    # Type is textNote, conversationNote, or opportunityNote.
    type: str = ''
    # Name is the note title.
    name: str = ''


setattr(NoteMetadata, '__module__', 'dex_connectors.productboard.models')


# NotesPage contains one page of note metadata and a cursor for the next page.
@dataclass(frozen=True, slots=True)
class NotesPage:
    # Notes excludes feedback content and people fields.
    notes: tuple[NoteMetadata, ...] = ()
    # NextCursor is blank on the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


NotesPage.__annotations__['notes'] = tuple[NoteMetadata, ...] | None
NotesPage.__dataclass_fields__['notes'].type = tuple[NoteMetadata, ...] | None
setattr(NotesPage, '__module__', 'dex_connectors.productboard.models')


# GetNoteInput identifies one note by UUID.
@dataclass(frozen=True, slots=True)
class GetNoteInput:
    # NoteID is the UUID from a Productboard note URL or API response.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(GetNoteInput, '__module__', 'dex_connectors.productboard.models')


# CreateTextNoteInput supplies a text note title and rich-text body.
@dataclass(frozen=True, slots=True)
class CreateTextNoteInput:
    # Name is the nonempty note title.
    name: str = ''
    # Content is Productboard-supported rich text and is never returned in the Result.
    content: str = ''


setattr(CreateTextNoteInput, '__module__', 'dex_connectors.productboard.models')


# RenameNoteInput replaces one note's name.
@dataclass(frozen=True, slots=True)
class RenameNoteInput:
    # NoteID is the UUID of the note to rename.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # Name is the new nonempty title.
    name: str = ''


setattr(RenameNoteInput, '__module__', 'dex_connectors.productboard.models')


# RenamedNote confirms the ID and requested absolute name.
@dataclass(frozen=True, slots=True)
class RenamedNote:
    # ID is the Productboard note UUID.
    id: str = ''
    # Name is the new note title.
    name: str = ''


setattr(RenamedNote, '__module__', 'dex_connectors.productboard.models')


# ArchiveNoteInput identifies the note to archive.
@dataclass(frozen=True, slots=True)
class ArchiveNoteInput:
    # NoteID is the UUID of the note to archive.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(ArchiveNoteInput, '__module__', 'dex_connectors.productboard.models')


# ArchivedNote confirms the archived note ID.
@dataclass(frozen=True, slots=True)
class ArchivedNote:
    # ID is the Productboard note UUID.
    id: str = ''


setattr(ArchivedNote, '__module__', 'dex_connectors.productboard.models')


# DeleteNoteInput identifies the note to delete permanently.
@dataclass(frozen=True, slots=True)
class DeleteNoteInput:
    # NoteID is the UUID of the note to delete.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeleteNoteInput, '__module__', 'dex_connectors.productboard.models')


# DeletedNote confirms the deleted note ID.
@dataclass(frozen=True, slots=True)
class DeletedNote:
    # ID is the Productboard note UUID.
    id: str = ''


setattr(DeletedNote, '__module__', 'dex_connectors.productboard.models')
