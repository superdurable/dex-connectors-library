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


# ListContactsInput selects an offset-based page of at most 100 contacts.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # Offset is the zero-based number of contacts to skip; zero starts at the first contact.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum contact count; zero defaults to 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.activecampaign.models')


# ContactMetadata contains contact identity and name without embedded relationships.
@dataclass(frozen=True, slots=True)
class ContactMetadata:
    # ID is the stable provider contact ID.
    id: str = ''
    # Email is the contact email address, if present.
    email: str = ''
    # FirstName is the contact given name, if present.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the contact family name, if present.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})


setattr(ContactMetadata, '__module__', 'dex_connectors.activecampaign.models')


# ContactsPage is one offset-based contact page.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    # Contacts contains the selected contact records.
    contacts: tuple[ContactMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching contact count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[ContactMetadata, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[ContactMetadata, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetContactInput selects one numeric ActiveCampaign contact ID.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the numeric ID from the Contacts page or API.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.activecampaign.models')


# ListAccountsInput selects one page of CRM accounts.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    # Offset is the zero-based number of accounts to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum account count; zero uses 20 and 100 is the maximum.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAccountsInput, '__module__', 'dex_connectors.activecampaign.models')


# AccountMetadata contains the public CRM account identity and website.
@dataclass(frozen=True, slots=True)
class AccountMetadata:
    # ID is the numeric provider account ID.
    id: str = ''
    # Name is the account's display name.
    name: str = ''
    # AccountURL is the optional company website URL.
    account_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountUrl'})


setattr(AccountMetadata, '__module__', 'dex_connectors.activecampaign.models')


# AccountsPage contains one offset-based page of CRM accounts.
@dataclass(frozen=True, slots=True)
class AccountsPage:
    # Accounts contains the selected account metadata.
    accounts: tuple[AccountMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching account count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AccountsPage.__annotations__['accounts'] = tuple[AccountMetadata, ...] | None
AccountsPage.__dataclass_fields__['accounts'].type = tuple[AccountMetadata, ...] | None
setattr(AccountsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetAccountInput selects one account by numeric provider ID.
@dataclass(frozen=True, slots=True)
class GetAccountInput:
    # AccountID is the numeric CRM account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(GetAccountInput, '__module__', 'dex_connectors.activecampaign.models')


# ListTagsInput selects one page of contact tag definitions.
@dataclass(frozen=True, slots=True)
class ListTagsInput:
    # Offset is the zero-based number of tags to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum tag count; zero uses 20 and 100 is the maximum.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListTagsInput, '__module__', 'dex_connectors.activecampaign.models')


# TagMetadata contains a tag definition without links or contact relationships.
@dataclass(frozen=True, slots=True)
class TagMetadata:
    # ID is the stable provider tag ID.
    id: str = ''
    # Name is the tag's display name.
    name: str = ''
    # Description is the tag's optional human-readable description.
    description: str = ''
    # TagType is always contact for these operations.
    tag_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagType'})


setattr(TagMetadata, '__module__', 'dex_connectors.activecampaign.models')


# TagsPage is one offset-based page of contact tag definitions.
@dataclass(frozen=True, slots=True)
class TagsPage:
    # Tags contains the selected tag definitions.
    tags: tuple[TagMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching tag count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tags', _replace_nil_slices(self.tags, 1))


TagsPage.__annotations__['tags'] = tuple[TagMetadata, ...] | None
TagsPage.__dataclass_fields__['tags'].type = tuple[TagMetadata, ...] | None
setattr(TagsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetTagInput selects a tag by its numeric ActiveCampaign ID.
@dataclass(frozen=True, slots=True)
class GetTagInput:
    # TagID is the numeric ID from the Tags page or API.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(GetTagInput, '__module__', 'dex_connectors.activecampaign.models')


# ListListsInput selects one offset-based page of email lists.
@dataclass(frozen=True, slots=True)
class ListListsInput:
    # Offset is the zero-based number of lists to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum list count; zero uses 20 and 100 is the maximum.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListListsInput, '__module__', 'dex_connectors.activecampaign.models')


# ListMetadata contains an email list's identity and subscriber counts.
@dataclass(frozen=True, slots=True)
class ListMetadata:
    # ID is the stable provider list ID.
    id: str = ''
    # Name is the list's display name.
    name: str = ''
    # ActiveSubscribers counts contacts with active subscriptions; zero for getList, which omits this counter.
    active_subscribers: int = _dataclass_field(default=0, metadata={'dex_json_name': 'activeSubscribers'})
    # NonDeletedSubscribers counts subscriptions in all non-deleted states; zero for getList, which omits this counter.
    non_deleted_subscribers: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nonDeletedSubscribers'})


setattr(ListMetadata, '__module__', 'dex_connectors.activecampaign.models')


# ListsPage is one offset-based page of email lists.
@dataclass(frozen=True, slots=True)
class ListsPage:
    # Lists contains the selected email lists.
    lists: tuple[ListMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching list count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'lists', _replace_nil_slices(self.lists, 1))


ListsPage.__annotations__['lists'] = tuple[ListMetadata, ...] | None
ListsPage.__dataclass_fields__['lists'].type = tuple[ListMetadata, ...] | None
setattr(ListsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetListInput selects a list by its numeric ActiveCampaign ID.
@dataclass(frozen=True, slots=True)
class GetListInput:
    # ListID is the numeric ID from the Lists page or API.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(GetListInput, '__module__', 'dex_connectors.activecampaign.models')


# ListDealNotesInput selects one page of notes attached to a deal.
@dataclass(frozen=True, slots=True)
class ListDealNotesInput:
    # DealID is the numeric provider deal ID.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    # Offset is the zero-based number of notes to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum note count; zero uses 20 and 100 is the maximum.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListDealNotesInput, '__module__', 'dex_connectors.activecampaign.models')


# DealNoteMetadata contains one deal note without author or relationship links.
@dataclass(frozen=True, slots=True)
class DealNoteMetadata:
    # ID is the stable provider note ID.
    id: str = ''
    # DealID is the deal owning the note.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    # Text is the note body.
    text: str = ''


setattr(DealNoteMetadata, '__module__', 'dex_connectors.activecampaign.models')


# DealNotesPage is one offset-based page of deal notes.
@dataclass(frozen=True, slots=True)
class DealNotesPage:
    # Notes contains the selected notes.
    notes: tuple[DealNoteMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching note count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


DealNotesPage.__annotations__['notes'] = tuple[DealNoteMetadata, ...] | None
DealNotesPage.__dataclass_fields__['notes'].type = tuple[DealNoteMetadata, ...] | None
setattr(DealNotesPage, '__module__', 'dex_connectors.activecampaign.models')


# GetDealNoteInput selects one deal note by its numeric note ID.
@dataclass(frozen=True, slots=True)
class GetDealNoteInput:
    # NoteID is the provider note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(GetDealNoteInput, '__module__', 'dex_connectors.activecampaign.models')
