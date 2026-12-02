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


# GetSegmentInput identifies a segment by its positive numeric ID.
@dataclass(frozen=True, slots=True)
class GetSegmentInput:
    segment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'segmentId'})


setattr(GetSegmentInput, '__module__', 'dex_connectors.constantcontact.models')


# SegmentMetadata holds one segment's identity and selection criteria when available.
@dataclass(frozen=True, slots=True)
class SegmentMetadata:
    # SegmentID is Constant Contact's positive numeric segment identity.
    segment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'segmentId'})
    # Name is unique within the account.
    name: str = ''
    # SegmentCriteria is a JSON object encoded as one string, absent on list results.
    segment_criteria: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentCriteria', 'dex_json_omit_default': True})


setattr(SegmentMetadata, '__module__', 'dex_connectors.constantcontact.models')


# ListSegmentsInput requests one page of segments.
@dataclass(frozen=True, slots=True)
class ListSegmentsInput:
    # Limit is 1 through 1000; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # SortBy is date or name; blank uses descending edit date.
    sort_by: str = _dataclass_field(default='', metadata={'dex_json_name': 'sortBy', 'dex_json_omit_default': True})
    # Cursor is an opaque next token from the preceding page; blank starts again.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSegmentsInput, '__module__', 'dex_connectors.constantcontact.models')


# SegmentsPage contains one page and a next token when the provider has more.
@dataclass(frozen=True, slots=True)
class SegmentsPage:
    # Segments contains the returned segment summaries.
    segments: tuple[SegmentMetadata, ...] = ()
    # NextCursor is blank after the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'segments', _replace_nil_slices(self.segments, 1))


SegmentsPage.__annotations__['segments'] = tuple[SegmentMetadata, ...] | None
SegmentsPage.__dataclass_fields__['segments'].type = tuple[SegmentMetadata, ...] | None
setattr(SegmentsPage, '__module__', 'dex_connectors.constantcontact.models')


# CreateSegmentInput supplies a unique name and full criteria JSON string.
@dataclass(frozen=True, slots=True)
class CreateSegmentInput:
    # Name is the account-unique segment name.
    name: str = ''
    # SegmentCriteria is the provider's criteria object encoded as JSON text.
    segment_criteria: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentCriteria'})


setattr(CreateSegmentInput, '__module__', 'dex_connectors.constantcontact.models')


# UpdateSegmentInput replaces the name and full criteria of one segment.
@dataclass(frozen=True, slots=True)
class UpdateSegmentInput:
    # SegmentID is the positive numeric identity.
    segment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'segmentId'})
    # Name is the account-unique replacement name.
    name: str = ''
    # SegmentCriteria is the complete replacement criteria JSON text.
    segment_criteria: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentCriteria'})


setattr(UpdateSegmentInput, '__module__', 'dex_connectors.constantcontact.models')


# DeleteSegmentInput identifies the active segment to delete.
@dataclass(frozen=True, slots=True)
class DeleteSegmentInput:
    segment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'segmentId'})


setattr(DeleteSegmentInput, '__module__', 'dex_connectors.constantcontact.models')


# DeleteSegmentOutput identifies the segment removed from the active collection.
@dataclass(frozen=True, slots=True)
class DeleteSegmentOutput:
    segment_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'segmentId'})


setattr(DeleteSegmentOutput, '__module__', 'dex_connectors.constantcontact.models')


# GetActivityInput identifies a recent bulk activity by its provider UUID.
@dataclass(frozen=True, slots=True)
class GetActivityInput:
    # ActivityID is returned by a bulk operation and expires after ten days.
    activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityId'})


setattr(GetActivityInput, '__module__', 'dex_connectors.constantcontact.models')


# ActivityMetadata holds public progress fields without provider error text.
@dataclass(frozen=True, slots=True)
class ActivityMetadata:
    # ActivityID is the provider UUID.
    activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityId'})
    # State is the provider's current job state.
    state: str = ''
    # PercentDone is the provider-reported completion percentage.
    percent_done: int = _dataclass_field(default=0, metadata={'dex_json_name': 'percentDone'})
    # ItemsTotalCount is the number of requested items when known.
    items_total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'itemsTotalCount', 'dex_json_omit_default': True})
    # ItemsCompletedCount is the number of completed items when known.
    items_completed_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'itemsCompletedCount', 'dex_json_omit_default': True})


setattr(ActivityMetadata, '__module__', 'dex_connectors.constantcontact.models')


# ListActivitiesInput bounds the retained activity summaries returned to Dex.
@dataclass(frozen=True, slots=True)
class ListActivitiesInput:
    # MaxItems limits returned summaries to 1 through 1000; zero uses 1000.
    max_items: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxItems', 'dex_json_omit_default': True})


setattr(ListActivitiesInput, '__module__', 'dex_connectors.constantcontact.models')


# ActivitiesPage contains recent bulk activity summaries.
@dataclass(frozen=True, slots=True)
class ActivitiesPage:
    # Activities is the provider's returned collection.
    activities: tuple[ActivityMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'activities', _replace_nil_slices(self.activities, 1))


ActivitiesPage.__annotations__['activities'] = tuple[ActivityMetadata, ...] | None
ActivitiesPage.__dataclass_fields__['activities'].type = tuple[ActivityMetadata, ...] | None
setattr(ActivitiesPage, '__module__', 'dex_connectors.constantcontact.models')


# CreateContactInput records email consent and who supplied a new contact.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # EmailAddress is the unique email address, without a display name.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # FirstName is the optional given name, up to 50 characters.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the optional family name, up to 50 characters.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # EmailPermission is explicit, implicit, or not_set; use only the permission actually obtained.
    email_permission: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailPermission'})
    # CreateSource is Account or Contact, according to who added the contact.
    create_source: str = _dataclass_field(default='', metadata={'dex_json_name': 'createSource'})


setattr(CreateContactInput, '__module__', 'dex_connectors.constantcontact.models')


# ContactMetadata contains one contact's identity and optional email permission state.
@dataclass(frozen=True, slots=True)
class ContactMetadata:
    # ContactID is the V3 contact UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # EmailAddress is absent for a contact with no email channel.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # FirstName is the contact's optional given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the contact's optional family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # EmailPermission is Constant Contact's permission_to_send state when an email channel exists.
    email_permission: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailPermission', 'dex_json_omit_default': True})


setattr(ContactMetadata, '__module__', 'dex_connectors.constantcontact.models')


# ListContactsInput selects one page of contacts, optionally by exact email.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # EmailAddress matches an exact email address; blank returns all active contacts.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # Limit bounds one page to 1 through 500 contacts; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Cursor is the opaque cursor returned by the preceding page; blank starts a search.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.constantcontact.models')


# ContactsPage contains selected contact fields and the next page cursor.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    # Contacts holds one page of contact summaries.
    contacts: tuple[ContactMetadata, ...] = ()
    # NextCursor is blank when there are no more contacts.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[ContactMetadata, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[ContactMetadata, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.constantcontact.models')


# UpdateContactInput changes selected core fields without changing email consent.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ContactID is the existing V3 contact UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # UpdateSource is Account or Contact, identifying who supplied this update.
    update_source: str = _dataclass_field(default='', metadata={'dex_json_name': 'updateSource'})
    # FirstName changes the given name when non-nil; an empty value clears it.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName changes the family name when non-nil; an empty value clears it.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # JobTitle changes the job title when non-nil; an empty value clears it.
    job_title: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'jobTitle', 'dex_json_omit_default': True})
    # CompanyName changes the company name when non-nil; an empty value clears it.
    company_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'companyName', 'dex_json_omit_default': True})


setattr(UpdateContactInput, '__module__', 'dex_connectors.constantcontact.models')


# DeleteContactInput selects a contact to remove from all lists.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # ContactID is the non-secret V3 contact UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeleteContactInput, '__module__', 'dex_connectors.constantcontact.models')


# DeleteContactOutput identifies the removed contact.
@dataclass(frozen=True, slots=True)
class DeleteContactOutput:
    # ContactID is the requested V3 contact UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeleteContactOutput, '__module__', 'dex_connectors.constantcontact.models')


# GetContactInput selects a contact by the UUID in its V3 API resource.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is a non-secret V3 contact UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.constantcontact.models')


# GetContactListInput identifies one contact list.
@dataclass(frozen=True, slots=True)
class GetContactListInput:
    # ListID is the V3 list UUID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(GetContactListInput, '__module__', 'dex_connectors.constantcontact.models')


# ContactListMetadata contains the public settings of one contact list.
@dataclass(frozen=True, slots=True)
class ContactListMetadata:
    # ListID is the V3 list UUID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Name is the unique list name.
    name: str = ''
    # Description is the optional list description.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Favorite controls whether the provider highlights this list.
    favorite: bool = False


setattr(ContactListMetadata, '__module__', 'dex_connectors.constantcontact.models')


# ListContactListsInput selects a bounded collection of contact lists.
@dataclass(frozen=True, slots=True)
class ListContactListsInput:
    # Limit is 1 through 1000; zero uses Constant Contact's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Name optionally matches the full list name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContactListsInput, '__module__', 'dex_connectors.constantcontact.models')


# ContactListsPage contains the returned contact lists.
@dataclass(frozen=True, slots=True)
class ContactListsPage:
    # Lists are the returned contact lists.
    lists: tuple[ContactListMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'lists', _replace_nil_slices(self.lists, 1))


ContactListsPage.__annotations__['lists'] = tuple[ContactListMetadata, ...] | None
ContactListsPage.__dataclass_fields__['lists'].type = tuple[ContactListMetadata, ...] | None
setattr(ContactListsPage, '__module__', 'dex_connectors.constantcontact.models')


# CreateContactListInput gives the complete settings for a new list.
@dataclass(frozen=True, slots=True)
class CreateContactListInput:
    # Name is a unique non-empty list name.
    name: str = ''
    # Description is optional and at most 255 characters.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Favorite highlights the list in Constant Contact.
    favorite: bool = False


setattr(CreateContactListInput, '__module__', 'dex_connectors.constantcontact.models')


# UpdateContactListInput replaces the settings of an existing list.
@dataclass(frozen=True, slots=True)
class UpdateContactListInput:
    # ListID is the V3 list UUID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Name is the new unique list name.
    name: str = ''
    # Description replaces the existing description; blank clears it.
    description: str = ''
    # Favorite replaces the current favorite state.
    favorite: bool = False


setattr(UpdateContactListInput, '__module__', 'dex_connectors.constantcontact.models')


# DeleteContactListInput identifies one contact list to remove.
@dataclass(frozen=True, slots=True)
class DeleteContactListInput:
    # ListID is the V3 list UUID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(DeleteContactListInput, '__module__', 'dex_connectors.constantcontact.models')


# DeleteContactListOutput identifies the accepted asynchronous deletion.
@dataclass(frozen=True, slots=True)
class DeleteContactListOutput:
    # ListID is the requested list UUID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # ActivityID identifies the provider activity to inspect for completion.
    activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityId'})


setattr(DeleteContactListOutput, '__module__', 'dex_connectors.constantcontact.models')
