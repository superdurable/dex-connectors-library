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


# ListContactIDsInput selects one Nimble contact ID page.
@dataclass(frozen=True, slots=True)
class ListContactIDsInput:
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the bounded page size, from 1 through 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})


setattr(ListContactIDsInput, '__module__', 'dex_connectors.nimble.models')


# ContactIDsPage contains one page of stable contact IDs and pagination metadata.
@dataclass(frozen=True, slots=True)
class ContactIDsPage:
    # IDs are the contact identifiers returned by Nimble.
    ids: tuple[str, ...] = ()
    # Page is the returned one-based page number.
    page: int = 0
    # Pages is the total number of available pages.
    pages: int = 0
    # PerPage is the provider's page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # Total is the total number of matching contacts.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ids', _replace_nil_slices(self.ids, 1))


ContactIDsPage.__annotations__['ids'] = tuple[str, ...] | None
ContactIDsPage.__dataclass_fields__['ids'].type = tuple[str, ...] | None
setattr(ContactIDsPage, '__module__', 'dex_connectors.nimble.models')


# GetContactInput selects one Nimble contact by its BSON identifier.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the 24-character hexadecimal ID returned by Nimble.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.nimble.models')


# ContactMetadata contains selected contact identity without custom fields or links.
@dataclass(frozen=True, slots=True)
class ContactMetadata:
    # ID is the stable Nimble contact identifier.
    id: str = ''
    # FirstName is the first name when present.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the last name when present.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # EmailAddress is the first email value when present.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(ContactMetadata, '__module__', 'dex_connectors.nimble.models')


# SearchContactIDsInput searches contact IDs by a provider keyword.
@dataclass(frozen=True, slots=True)
class SearchContactIDsInput:
    # Keyword is the text Nimble searches across contact fields.
    keyword: str = ''
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the page size from 1 through 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})


setattr(SearchContactIDsInput, '__module__', 'dex_connectors.nimble.models')


# CreateContactInput creates one person with a name and optional email.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # FirstName is the person's given name; either name field must be set.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the person's family name; either name field must be set.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # EmailAddress is the contact email; blank omits it.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})


setattr(CreateContactInput, '__module__', 'dex_connectors.nimble.models')


# ContactFieldValue is one value in Nimble's contact field collection.
@dataclass(frozen=True, slots=True)
class ContactFieldValue:
    # Value is the field text, such as a name or email address.
    value: str = ''
    # Modifier is the provider's field modifier; blank uses no modifier.
    modifier: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ContactFieldValue, '__module__', 'dex_connectors.nimble.models')


# UpdateContactInput replaces all Nimble contact fields with the supplied field collection.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ContactID is the 24-character Nimble contact identifier.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Fields is the complete replacement field collection; omitted fields are removed.
    fields: dict[str, tuple[ContactFieldValue, ...]] | None = None


setattr(UpdateContactInput, '__module__', 'dex_connectors.nimble.models')


# DeleteContactInput identifies one Nimble contact for regular deletion.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # ContactID is the 24-character Nimble contact identifier.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeleteContactInput, '__module__', 'dex_connectors.nimble.models')


# DeletedContact identifies the removed contact.
@dataclass(frozen=True, slots=True)
class DeletedContact:
    # ContactID is the 24-character Nimble contact identifier.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeletedContact, '__module__', 'dex_connectors.nimble.models')


# ListContactNotesInput selects a note page for one contact.
@dataclass(frozen=True, slots=True)
class ListContactNotesInput:
    # ContactID is the 24-character Nimble contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the page size from 1 through 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})


setattr(ListContactNotesInput, '__module__', 'dex_connectors.nimble.models')


# ContactNote is a Nimble note attached to one or more contacts.
@dataclass(frozen=True, slots=True)
class ContactNote:
    # ID is the provider's note identifier.
    id: str = ''
    # Note is the complete note text.
    note: str = ''
    # NotePreview is the provider's short preview text.
    note_preview: str = _dataclass_field(default='', metadata={'dex_json_name': 'notePreview'})


setattr(ContactNote, '__module__', 'dex_connectors.nimble.models')


# ContactNotesPage contains one page of notes and provider pagination metadata.
@dataclass(frozen=True, slots=True)
class ContactNotesPage:
    # Notes contains the returned notes, possibly empty.
    notes: tuple[ContactNote, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # Pages is the provider's total page count.
    pages: int = 0
    # PerPage is the returned page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # Total is the count of matching notes.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


ContactNotesPage.__annotations__['notes'] = tuple[ContactNote, ...] | None
ContactNotesPage.__dataclass_fields__['notes'].type = tuple[ContactNote, ...] | None
setattr(ContactNotesPage, '__module__', 'dex_connectors.nimble.models')


# GetContactNoteInput identifies one provider note.
@dataclass(frozen=True, slots=True)
class GetContactNoteInput:
    # NoteID is the 24-character Nimble note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(GetContactNoteInput, '__module__', 'dex_connectors.nimble.models')


# CreateContactNoteInput supplies one new contact note.
@dataclass(frozen=True, slots=True)
class CreateContactNoteInput:
    # ContactIDs lists one to ten 24-character contact IDs.
    contact_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'contactIds'})
    # Note is the complete non-empty note text.
    note: str = ''
    # NotePreview is the non-empty short preview.
    note_preview: str = _dataclass_field(default='', metadata={'dex_json_name': 'notePreview'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contact_ids', _replace_nil_slices(self.contact_ids, 1))


CreateContactNoteInput.__annotations__['contact_ids'] = tuple[str, ...] | None
CreateContactNoteInput.__dataclass_fields__['contact_ids'].type = tuple[str, ...] | None
setattr(CreateContactNoteInput, '__module__', 'dex_connectors.nimble.models')


# UpdateContactNoteInput identifies and replaces a note.
@dataclass(frozen=True, slots=True)
class UpdateContactNoteInput:
    # NoteID is the 24-character note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # ContactIDs lists one to ten 24-character contact IDs.
    contact_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'contactIds'})
    # Note is the complete non-empty note text.
    note: str = ''
    # NotePreview is the non-empty short preview.
    note_preview: str = _dataclass_field(default='', metadata={'dex_json_name': 'notePreview'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contact_ids', _replace_nil_slices(self.contact_ids, 1))


UpdateContactNoteInput.__annotations__['contact_ids'] = tuple[str, ...] | None
UpdateContactNoteInput.__dataclass_fields__['contact_ids'].type = tuple[str, ...] | None
setattr(UpdateContactNoteInput, '__module__', 'dex_connectors.nimble.models')


# DeleteContactNoteInput identifies one note for deletion.
@dataclass(frozen=True, slots=True)
class DeleteContactNoteInput:
    # NoteID is the 24-character Nimble note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeleteContactNoteInput, '__module__', 'dex_connectors.nimble.models')


# DeletedContactNote identifies the removed note.
@dataclass(frozen=True, slots=True)
class DeletedContactNote:
    # NoteID is the 24-character Nimble note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeletedContactNote, '__module__', 'dex_connectors.nimble.models')
