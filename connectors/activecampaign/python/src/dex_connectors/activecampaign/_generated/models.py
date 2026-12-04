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


# ListAccountContactsInput selects one page of account-contact links.
@dataclass(frozen=True, slots=True)
class ListAccountContactsInput:
    # AccountID optionally filters by numeric CRM account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId', 'dex_json_omit_default': True})
    # ContactID optionally filters by numeric contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId', 'dex_json_omit_default': True})
    # Offset is the zero-based number of links to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum link count; zero uses 20 and 100 is the maximum.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAccountContactsInput, '__module__', 'dex_connectors.activecampaign.models')


# AccountContactAssociation identifies a contact's CRM account link.
@dataclass(frozen=True, slots=True)
class AccountContactAssociation:
    # ID is the numeric provider link ID.
    id: str = ''
    # AccountID is the linked CRM account.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ContactID is the linked contact.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # JobTitle is the contact's optional role at the account.
    job_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobTitle'})


setattr(AccountContactAssociation, '__module__', 'dex_connectors.activecampaign.models')


# AccountContactsPage contains one offset-based page of account-contact links.
@dataclass(frozen=True, slots=True)
class AccountContactsPage:
    # Associations contains the selected links.
    associations: tuple[AccountContactAssociation, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching link count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'associations', _replace_nil_slices(self.associations, 1))


AccountContactsPage.__annotations__['associations'] = tuple[AccountContactAssociation, ...] | None
AccountContactsPage.__dataclass_fields__['associations'].type = tuple[AccountContactAssociation, ...] | None
setattr(AccountContactsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetAccountContactInput selects one link by numeric provider ID.
@dataclass(frozen=True, slots=True)
class GetAccountContactInput:
    # AssociationID is the numeric account-contact link ID.
    association_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'associationId'})


setattr(GetAccountContactInput, '__module__', 'dex_connectors.activecampaign.models')


# ListContactListMembershipsInput selects one page of a contact's list memberships.
@dataclass(frozen=True, slots=True)
class ListContactListMembershipsInput:
    # ContactID is the numeric provider contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Offset is the zero-based number of memberships to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum membership count; zero uses 20 and 100 is the maximum.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContactListMembershipsInput, '__module__', 'dex_connectors.activecampaign.models')


# ContactListMembership contains one contact's subscription status on a list.
@dataclass(frozen=True, slots=True)
class ContactListMembership:
    # ID is the provider membership ID; empty when an absent membership already satisfies unsubscribe.
    id: str = ''
    # ContactID is the owning contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # ListID is the subscribed list ID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Status is 1 for active and 2 for unsubscribed; reads may also return 0 unconfirmed or 3 bounced.
    status: int = 0


setattr(ContactListMembership, '__module__', 'dex_connectors.activecampaign.models')


# ContactListMembershipsPage is one page of a contact's list memberships.
@dataclass(frozen=True, slots=True)
class ContactListMembershipsPage:
    # Memberships contains the selected membership records.
    memberships: tuple[ContactListMembership, ...] = ()
    # ContactID is the selected contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0
    # Total is the provider's matching membership count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'memberships', _replace_nil_slices(self.memberships, 1))


ContactListMembershipsPage.__annotations__['memberships'] = tuple[ContactListMembership, ...] | None
ContactListMembershipsPage.__dataclass_fields__['memberships'].type = tuple[ContactListMembership, ...] | None
setattr(ContactListMembershipsPage, '__module__', 'dex_connectors.activecampaign.models')


# ListContactTagsInput selects one contact's tag associations.
@dataclass(frozen=True, slots=True)
class ListContactTagsInput:
    # ContactID is the numeric provider contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(ListContactTagsInput, '__module__', 'dex_connectors.activecampaign.models')


# ContactTagAssociation identifies one contact-to-tag relationship.
@dataclass(frozen=True, slots=True)
class ContactTagAssociation:
    # AssociationID is the provider relationship ID.
    association_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'associationId'})
    # ContactID is the owning contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # TagID is the applied tag definition ID.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(ContactTagAssociation, '__module__', 'dex_connectors.activecampaign.models')


# ContactTagAssociations lists one contact's applied tag identities.
@dataclass(frozen=True, slots=True)
class ContactTagAssociations:
    # ContactID is the selected contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Tags contains the tag associations visible on the contact.
    tags: tuple[ContactTagAssociation, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tags', _replace_nil_slices(self.tags, 1))


ContactTagAssociations.__annotations__['tags'] = tuple[ContactTagAssociation, ...] | None
ContactTagAssociations.__dataclass_fields__['tags'].type = tuple[ContactTagAssociation, ...] | None
setattr(ContactTagAssociations, '__module__', 'dex_connectors.activecampaign.models')


# ListConnectionsInput filters Deep Data ecommerce integrations.
@dataclass(frozen=True, slots=True)
class ListConnectionsInput:
    # Service optionally filters by the integration's service name.
    service: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ExternalID optionally filters by the store identifier in that service.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Offset skips this many connections.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps the returned connections; zero uses the provider default, at most 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListConnectionsInput, '__module__', 'dex_connectors.activecampaign.models')


# ConnectionMetadata identifies one ecommerce integration without provider links.
@dataclass(frozen=True, slots=True)
class ConnectionMetadata:
    # ID is the numeric provider connection ID.
    id: str = ''
    # Service is the external commerce service name.
    service: str = ''
    # ExternalID is the store identifier in that service.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # Name is the integration's display name.
    name: str = ''
    # ListID is the optional list that receives ecommerce contacts.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(ConnectionMetadata, '__module__', 'dex_connectors.activecampaign.models')


# ConnectionsPage contains connections matching the requested filters.
@dataclass(frozen=True, slots=True)
class ConnectionsPage:
    # Connections contains the matching connection metadata.
    connections: tuple[ConnectionMetadata, ...] = ()
    # Total is the provider's matching connection count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'connections', _replace_nil_slices(self.connections, 1))


ConnectionsPage.__annotations__['connections'] = tuple[ConnectionMetadata, ...] | None
ConnectionsPage.__dataclass_fields__['connections'].type = tuple[ConnectionMetadata, ...] | None
setattr(ConnectionsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetConnectionInput selects one ecommerce connection by numeric ID.
@dataclass(frozen=True, slots=True)
class GetConnectionInput:
    # ConnectionID is the numeric provider connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})


setattr(GetConnectionInput, '__module__', 'dex_connectors.activecampaign.models')


# ListDealsInput selects one offset-based page of deals.
@dataclass(frozen=True, slots=True)
class ListDealsInput:
    # Offset is the zero-based number of deals to skip.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the requested page size; zero uses the provider's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListDealsInput, '__module__', 'dex_connectors.activecampaign.models')


# DealMetadata contains selected deal fields without embedded contacts or links.
@dataclass(frozen=True, slots=True)
class DealMetadata:
    # ID is the stable provider deal ID.
    id: str = ''
    # Title is the deal's display title.
    title: str = ''
    # ContactID is the primary contact's numeric ID, when visible.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # StageID is the deal stage's numeric ID, when visible.
    stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'stageId'})
    # ValueMinor is the deal value in the currency's minor unit, when visible.
    value_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'valueMinor'})
    # Currency is the ISO currency code, when visible.
    currency: str = ''
    # Status is 0 for open, 1 for won, and 2 for lost.
    status: int = 0


setattr(DealMetadata, '__module__', 'dex_connectors.activecampaign.models')


# DealsPage is one offset-based page of deal metadata.
@dataclass(frozen=True, slots=True)
class DealsPage:
    # Deals contains the selected deal records.
    deals: tuple[DealMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested page size.
    limit: int = 0
    # Total is the provider's matching deal count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'deals', _replace_nil_slices(self.deals, 1))


DealsPage.__annotations__['deals'] = tuple[DealMetadata, ...] | None
DealsPage.__dataclass_fields__['deals'].type = tuple[DealMetadata, ...] | None
setattr(DealsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetDealInput selects one numeric ActiveCampaign deal ID.
@dataclass(frozen=True, slots=True)
class GetDealInput:
    # DealID is the provider ID from a Deals page or API.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})


setattr(GetDealInput, '__module__', 'dex_connectors.activecampaign.models')


# ListEcommerceCustomersInput filters Deep Data customers.
@dataclass(frozen=True, slots=True)
class ListEcommerceCustomersInput:
    # ConnectionID optionally filters by numeric ecommerce connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId', 'dex_json_omit_default': True})
    # ExternalID optionally filters by store customer ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Email optionally filters by customer email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Offset skips this many customers.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps the returned customers; zero uses the provider default, at most 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListEcommerceCustomersInput, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceCustomerMetadata identifies one store customer without aggregate or provider links.
@dataclass(frozen=True, slots=True)
class EcommerceCustomerMetadata:
    # ID is the numeric provider customer ID.
    id: str = ''
    # ConnectionID is the owning ecommerce connection.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # ExternalID is the store's customer identifier.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # Email is the customer's email address.
    email: str = ''


setattr(EcommerceCustomerMetadata, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceCustomersPage contains customers matching the requested filters.
@dataclass(frozen=True, slots=True)
class EcommerceCustomersPage:
    # Customers contains the matching customer identities.
    customers: tuple[EcommerceCustomerMetadata, ...] = ()
    # Total is the provider's matching customer count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'customers', _replace_nil_slices(self.customers, 1))


EcommerceCustomersPage.__annotations__['customers'] = tuple[EcommerceCustomerMetadata, ...] | None
EcommerceCustomersPage.__dataclass_fields__['customers'].type = tuple[EcommerceCustomerMetadata, ...] | None
setattr(EcommerceCustomersPage, '__module__', 'dex_connectors.activecampaign.models')


# GetEcommerceCustomerInput selects one customer by numeric provider ID.
@dataclass(frozen=True, slots=True)
class GetEcommerceCustomerInput:
    # CustomerID is the numeric Deep Data customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(GetEcommerceCustomerInput, '__module__', 'dex_connectors.activecampaign.models')


# ListEcommerceOrdersInput filters Deep Data orders.
@dataclass(frozen=True, slots=True)
class ListEcommerceOrdersInput:
    # ConnectionID optionally filters by numeric ecommerce connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId', 'dex_json_omit_default': True})
    # ExternalID optionally filters by store order ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Email optionally filters by buyer email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Offset skips this many orders.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps the returned orders; zero uses the provider default, at most 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListEcommerceOrdersInput, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceOrderMetadata contains a bounded order summary without addresses or links.
@dataclass(frozen=True, slots=True)
class EcommerceOrderMetadata:
    # ID is the numeric provider order ID.
    id: str = ''
    # ConnectionID is the owning ecommerce integration.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # ExternalID is the store order ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # CustomerID is the associated Deep Data customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # Email is the buyer email address.
    email: str = ''
    # Currency is the three-letter ISO currency code.
    currency: str = ''
    # TotalMinor is the order total in minor currency units.
    total_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalMinor'})
    # State is the provider order state code.
    state: int = 0


setattr(EcommerceOrderMetadata, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceOrdersPage contains orders matching the requested filters.
@dataclass(frozen=True, slots=True)
class EcommerceOrdersPage:
    # Orders contains the selected order summaries.
    orders: tuple[EcommerceOrderMetadata, ...] = ()
    # Total is the provider's matching order count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


EcommerceOrdersPage.__annotations__['orders'] = tuple[EcommerceOrderMetadata, ...] | None
EcommerceOrdersPage.__dataclass_fields__['orders'].type = tuple[EcommerceOrderMetadata, ...] | None
setattr(EcommerceOrdersPage, '__module__', 'dex_connectors.activecampaign.models')


# GetEcommerceOrderInput selects one order by numeric provider ID.
@dataclass(frozen=True, slots=True)
class GetEcommerceOrderInput:
    # OrderID is the numeric Deep Data order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})


setattr(GetEcommerceOrderInput, '__module__', 'dex_connectors.activecampaign.models')


# ListEcommerceOrderProductsInput selects one page of Deep Data order products.
@dataclass(frozen=True, slots=True)
class ListEcommerceOrderProductsInput:
    # Offset skips this many order products.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps the returned products; zero uses the provider default, at most 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListEcommerceOrderProductsInput, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceOrderProductMetadata summarizes one order line item without provider links.
@dataclass(frozen=True, slots=True)
class EcommerceOrderProductMetadata:
    # ID is the numeric order-product ID.
    id: str = ''
    # OrderID is the associated Deep Data order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})
    # ExternalID is the store product identifier.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # Name is the product display name.
    name: str = ''
    # PriceMinor is this line's price in minor currency units.
    price_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'priceMinor'})
    # Quantity is the number of units on this line.
    quantity: int = 0


setattr(EcommerceOrderProductMetadata, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceOrderProductsPage contains one order-product collection.
@dataclass(frozen=True, slots=True)
class EcommerceOrderProductsPage:
    # Products contains the selected line items.
    products: tuple[EcommerceOrderProductMetadata, ...] = ()
    # Total is the provider's matching item count, or the returned count if absent.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'products', _replace_nil_slices(self.products, 1))


EcommerceOrderProductsPage.__annotations__['products'] = tuple[EcommerceOrderProductMetadata, ...] | None
EcommerceOrderProductsPage.__dataclass_fields__['products'].type = tuple[EcommerceOrderProductMetadata, ...] | None
setattr(EcommerceOrderProductsPage, '__module__', 'dex_connectors.activecampaign.models')


# GetEcommerceOrderProductInput selects one line item by numeric provider ID.
@dataclass(frozen=True, slots=True)
class GetEcommerceOrderProductInput:
    # ProductID is the numeric Deep Data order-product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})


setattr(GetEcommerceOrderProductInput, '__module__', 'dex_connectors.activecampaign.models')


# ListProductsForEcommerceOrderInput selects one order's line items.
@dataclass(frozen=True, slots=True)
class ListProductsForEcommerceOrderInput:
    # OrderID is the numeric Deep Data order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})
    # Offset skips this many products for the selected order.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps the returned products; zero uses the provider default, at most 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListProductsForEcommerceOrderInput, '__module__', 'dex_connectors.activecampaign.models')


# DeleteAccountInput selects one CRM account for deletion.
@dataclass(frozen=True, slots=True)
class DeleteAccountInput:
    # AccountID is the numeric CRM account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(DeleteAccountInput, '__module__', 'dex_connectors.activecampaign.models')


# AccountDeletion confirms the selected account is absent.
@dataclass(frozen=True, slots=True)
class AccountDeletion:
    # AccountID is the account removed or already absent.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Deleted is true when the account is absent.
    deleted: bool = False


setattr(AccountDeletion, '__module__', 'dex_connectors.activecampaign.models')


# DeleteAccountContactInput selects one link for removal.
@dataclass(frozen=True, slots=True)
class DeleteAccountContactInput:
    # AssociationID is the numeric link ID.
    association_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'associationId'})


setattr(DeleteAccountContactInput, '__module__', 'dex_connectors.activecampaign.models')


# AccountContactDeletion confirms that a link is absent.
@dataclass(frozen=True, slots=True)
class AccountContactDeletion:
    # AssociationID is the link removed or already absent.
    association_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'associationId'})
    # Deleted is true when the link is absent.
    deleted: bool = False


setattr(AccountContactDeletion, '__module__', 'dex_connectors.activecampaign.models')


# DeleteConnectionInput selects one ecommerce connection for removal.
@dataclass(frozen=True, slots=True)
class DeleteConnectionInput:
    # ConnectionID is the numeric provider connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})


setattr(DeleteConnectionInput, '__module__', 'dex_connectors.activecampaign.models')


# ConnectionDeletion confirms the selected connection is absent.
@dataclass(frozen=True, slots=True)
class ConnectionDeletion:
    # ConnectionID is the connection removed or already absent.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # Deleted is true when the connection is absent.
    deleted: bool = False


setattr(ConnectionDeletion, '__module__', 'dex_connectors.activecampaign.models')


# DeleteDealInput selects one deal for removal.
@dataclass(frozen=True, slots=True)
class DeleteDealInput:
    # DealID is the numeric provider deal ID.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})


setattr(DeleteDealInput, '__module__', 'dex_connectors.activecampaign.models')


# DealDeletion confirms the selected deal is absent.
@dataclass(frozen=True, slots=True)
class DealDeletion:
    # DealID is the deal removed or already absent.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    # Deleted is true when the deal is absent after the call.
    deleted: bool = False


setattr(DealDeletion, '__module__', 'dex_connectors.activecampaign.models')


# DeleteEcommerceCustomerInput selects one store customer for removal.
@dataclass(frozen=True, slots=True)
class DeleteEcommerceCustomerInput:
    # CustomerID is the numeric provider customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(DeleteEcommerceCustomerInput, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceCustomerDeletion confirms a Deep Data customer is absent.
@dataclass(frozen=True, slots=True)
class EcommerceCustomerDeletion:
    # CustomerID is the customer removed or already absent.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # Deleted is true when the customer is absent.
    deleted: bool = False


setattr(EcommerceCustomerDeletion, '__module__', 'dex_connectors.activecampaign.models')


# DeleteTagInput selects a tag definition for removal from the account and all contacts.
@dataclass(frozen=True, slots=True)
class DeleteTagInput:
    # TagID is the numeric provider tag ID.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(DeleteTagInput, '__module__', 'dex_connectors.activecampaign.models')


# TagDeletion confirms the target tag is absent; deletion affects all tagged contacts.
@dataclass(frozen=True, slots=True)
class TagDeletion:
    # TagID is the tag removed or already absent.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})
    # Deleted is true when the tag is absent after the call.
    deleted: bool = False


setattr(TagDeletion, '__module__', 'dex_connectors.activecampaign.models')


# UpdateAccountInput replaces selected account fields by numeric ID.
@dataclass(frozen=True, slots=True)
class UpdateAccountInput:
    # AccountID is the numeric CRM account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name replaces the name when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # AccountURL replaces the website when supplied; blank clears it.
    account_url: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'accountUrl', 'dex_json_omit_default': True})


setattr(UpdateAccountInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateAccountContactInput replaces a link's job title or account assignment.
@dataclass(frozen=True, slots=True)
class UpdateAccountContactInput:
    # AssociationID is the numeric link ID.
    association_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'associationId'})
    # AccountID moves the contact to this numeric account when supplied.
    account_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'accountId', 'dex_json_omit_default': True})
    # JobTitle replaces the contact's role; blank clears it.
    job_title: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'jobTitle', 'dex_json_omit_default': True})


setattr(UpdateAccountContactInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateConnectionInput replaces selected ecommerce connection fields.
@dataclass(frozen=True, slots=True)
class UpdateConnectionInput:
    # ConnectionID is the numeric provider connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # Service replaces the integration service name when supplied.
    service: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ExternalID replaces the store identifier when supplied.
    external_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Name replaces the display name when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ListID replaces the assigned contact list when supplied.
    list_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'listId', 'dex_json_omit_default': True})


setattr(UpdateConnectionInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateContactInput replaces selected contact fields by provider ID.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ContactID is the numeric ID shown by ActiveCampaign's Contacts page.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Email replaces the email when supplied; nil leaves it unchanged.
    email: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # FirstName replaces the given name when supplied; nil leaves it unchanged.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the family name when supplied; nil leaves it unchanged.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(UpdateContactInput, '__module__', 'dex_connectors.activecampaign.models')


# SyncContactInput creates or updates a contact identified by its email address.
@dataclass(frozen=True, slots=True)
class SyncContactInput:
    # Email is the contact's email address and the upsert identity.
    email: str = ''
    # FirstName replaces the given name when supplied; nil leaves it unchanged.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the family name when supplied; nil leaves it unchanged.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(SyncContactInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateDealInput replaces selected absolute fields on one deal.
@dataclass(frozen=True, slots=True)
class UpdateDealInput:
    # DealID is the numeric provider deal ID.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    # Title replaces the deal title when supplied.
    title: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # StageID moves the deal to this numeric stage when supplied.
    stage_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'stageId', 'dex_json_omit_default': True})
    # ValueMinor replaces the deal value in minor currency units when supplied.
    value_minor: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'valueMinor', 'dex_json_omit_default': True})
    # Currency replaces the three-letter ISO currency code when supplied.
    currency: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status replaces the status: 0 open, 1 won, or 2 lost.
    status: int | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateDealInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateDealNoteInput replaces an existing deal note's text.
@dataclass(frozen=True, slots=True)
class UpdateDealNoteInput:
    # DealID is the numeric provider deal ID.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    # NoteID is the numeric provider note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # Text is the complete replacement note body.
    text: str = ''


setattr(UpdateDealNoteInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateEcommerceCustomerInput replaces a store customer's identity fields.
@dataclass(frozen=True, slots=True)
class UpdateEcommerceCustomerInput:
    # CustomerID is the numeric provider customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # ExternalID replaces the store customer ID when supplied.
    external_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Email replaces the customer email when supplied.
    email: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateEcommerceCustomerInput, '__module__', 'dex_connectors.activecampaign.models')


# UpdateTagInput replaces a contact tag's name and description by ID.
@dataclass(frozen=True, slots=True)
class UpdateTagInput:
    # TagID is the numeric provider tag ID.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})
    # Name is the complete replacement tag name.
    name: str = ''
    # Description is the complete replacement description; blank clears it.
    description: str = ''


setattr(UpdateTagInput, '__module__', 'dex_connectors.activecampaign.models')


# ApplyTagToContactInput applies an existing tag to one contact.
@dataclass(frozen=True, slots=True)
class ApplyTagToContactInput:
    # ContactID is the numeric provider contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # TagID is the numeric ID of an existing tag definition.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(ApplyTagToContactInput, '__module__', 'dex_connectors.activecampaign.models')


# RemoveTagFromContactInput removes one tag from one contact.
@dataclass(frozen=True, slots=True)
class RemoveTagFromContactInput:
    # ContactID is the numeric provider contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # TagID is the numeric provider tag ID.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(RemoveTagFromContactInput, '__module__', 'dex_connectors.activecampaign.models')


# ContactTagRemoval confirms that a tag is absent from one contact.
@dataclass(frozen=True, slots=True)
class ContactTagRemoval:
    # ContactID is the selected contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # TagID is the selected tag definition ID.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})
    # Removed is true when the relationship is absent after the call.
    removed: bool = False


setattr(ContactTagRemoval, '__module__', 'dex_connectors.activecampaign.models')


# SetContactListMembershipInput selects a contact and email list.
@dataclass(frozen=True, slots=True)
class SetContactListMembershipInput:
    # ContactID is the numeric provider contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # ListID is the numeric provider email list ID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(SetContactListMembershipInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateAccountInput creates a CRM account by its name and optional website.
@dataclass(frozen=True, slots=True)
class CreateAccountInput:
    # Name is the account's 1–250-character display name.
    name: str = ''
    # AccountURL is the optional public company website.
    account_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountUrl', 'dex_json_omit_default': True})


setattr(CreateAccountInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateAccountContactInput links one contact to one CRM account.
@dataclass(frozen=True, slots=True)
class CreateAccountContactInput:
    # AccountID is the numeric target account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ContactID is the numeric contact ID; ActiveCampaign allows one account per contact.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # JobTitle is the contact's optional role at that account.
    job_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobTitle', 'dex_json_omit_default': True})


setattr(CreateAccountContactInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateConnectionInput creates one Deep Data ecommerce integration.
@dataclass(frozen=True, slots=True)
class CreateConnectionInput:
    # Service is the external commerce service name.
    service: str = ''
    # ExternalID is the store identifier within that service.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # Name is the connection's display name.
    name: str = ''
    # ListID is the optional numeric contact list ID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId', 'dex_json_omit_default': True})


setattr(CreateConnectionInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateDealInput creates a deal for one primary contact in a pipeline stage.
@dataclass(frozen=True, slots=True)
class CreateDealInput:
    # Title is the deal title.
    title: str = ''
    # ContactID is the numeric primary contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # PipelineID is the numeric deal pipeline ID.
    pipeline_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'pipelineId'})
    # StageID is the numeric stage ID in the pipeline.
    stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'stageId'})
    # ValueMinor is the deal value in the currency's minor unit.
    value_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'valueMinor'})
    # Currency is a three-letter ISO currency code.
    currency: str = ''


setattr(CreateDealInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateDealNoteInput adds text to one deal.
@dataclass(frozen=True, slots=True)
class CreateDealNoteInput:
    # DealID is the numeric provider deal ID.
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    # Text is the non-empty note body.
    text: str = ''


setattr(CreateDealNoteInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateEcommerceCustomerInput creates one Deep Data store customer.
@dataclass(frozen=True, slots=True)
class CreateEcommerceCustomerInput:
    # ConnectionID is the numeric ecommerce connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # ExternalID is the customer's ID in the external store.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # Email is the customer's email address.
    email: str = ''


setattr(CreateEcommerceCustomerInput, '__module__', 'dex_connectors.activecampaign.models')


# CreateTagInput creates a contact tag definition identified by its name.
@dataclass(frozen=True, slots=True)
class CreateTagInput:
    # Name is a 1–250-character contact tag name without commas, line breaks, markup, or emoji.
    name: str = ''
    # Description is optional text shown with the tag.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTagInput, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceOrderLineItemInput describes one store product line in major currency units.
@dataclass(frozen=True, slots=True)
class EcommerceOrderLineItemInput:
    # StoreLineItemID is the stable external line ID.
    store_line_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storeLineItemId'})
    # ProductStorePrimaryID identifies the purchased store product or variant.
    product_store_primary_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productStorePrimaryId'})
    # Name is the purchased product's display name.
    name: str = ''
    # Quantity is a positive count of purchased units.
    quantity: int = 0
    # PriceAmount is the non-negative unit price in major currency units.
    price_amount: str = _dataclass_field(default='', metadata={'dex_json_name': 'priceAmount'})


setattr(EcommerceOrderLineItemInput, '__module__', 'dex_connectors.activecampaign.models')


# UpsertEcommerceOrderInput identifies a store order and its absolute commercial state.
@dataclass(frozen=True, slots=True)
class UpsertEcommerceOrderInput:
    # ConnectionID is the numeric Deep Data connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # StoreOrderID is the stable order ID in the external store.
    store_order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storeOrderId'})
    # StoreCustomerID is the stable customer ID in the external store.
    store_customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storeCustomerId'})
    # Email is the purchasing contact's email address.
    email: str = ''
    # CreatedAt is the store creation timestamp in RFC3339 format.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # Currency is the three-letter ISO currency code.
    currency: str = ''
    # FinalAmount is the non-negative total in major currency units, with up to four decimal places.
    final_amount: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalAmount'})
    # CreationSource is REAL_TIME or HISTORICAL; REAL_TIME can start order automations.
    creation_source: str = _dataclass_field(default='', metadata={'dex_json_name': 'creationSource'})
    # Status is the provider's normalized order status.
    status: str = ''
    # LineItems optionally replaces the order's product lines; nil lets the provider retain its default behavior.
    line_items: tuple[EcommerceOrderLineItemInput, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lineItems', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.line_items is not None:
            object.__setattr__(self, 'line_items', _replace_nil_slices(self.line_items, 1))


UpsertEcommerceOrderInput.__annotations__['line_items'] = tuple[EcommerceOrderLineItemInput, ...] | None
UpsertEcommerceOrderInput.__dataclass_fields__['line_items'].type = tuple[EcommerceOrderLineItemInput, ...] | None
setattr(UpsertEcommerceOrderInput, '__module__', 'dex_connectors.activecampaign.models')


# EcommerceOrderUpsertMetadata confirms the provider's keyed order identity.
@dataclass(frozen=True, slots=True)
class EcommerceOrderUpsertMetadata:
    # ConnectionID is the provider's ecommerce connection ID.
    connection_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'connectionId'})
    # StoreOrderID is the stable external order ID.
    store_order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'storeOrderId'})
    # Email is the contact email returned for this order.
    email: str = ''


setattr(EcommerceOrderUpsertMetadata, '__module__', 'dex_connectors.activecampaign.models')
