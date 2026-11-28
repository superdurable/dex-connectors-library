# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""ActiveCampaign connection and project credential binding."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated.connection import Connection as _ProjectBinding
from ._generated.connection import new_project_connection as _load_project_connection
from ._generated.definitions import (
    GET_ACCOUNT_DEFINITION,
    GET_CONTACT_DEFINITION,
    GET_DEAL_NOTE_DEFINITION,
    GET_LIST_DEFINITION,
    GET_TAG_DEFINITION,
    LIST_ACCOUNTS_DEFINITION,
    LIST_CONTACTS_DEFINITION,
    LIST_DEAL_NOTES_DEFINITION,
    LIST_LISTS_DEFINITION,
    LIST_TAGS_DEFINITION,
)
from .client import Client
from .models import (
    AccountMetadata,
    AccountsPage,
    ContactMetadata,
    ContactsPage,
    DealNoteMetadata,
    DealNotesPage,
    GetAccountInput,
    GetContactInput,
    GetDealNoteInput,
    GetListInput,
    GetTagInput,
    ListAccountsInput,
    ListContactsInput,
    ListDealNotesInput,
    ListListsInput,
    ListMetadata,
    ListsPage,
    ListTagsInput,
    TagMetadata,
    TagsPage,
)


class Connection:
    """Named ActiveCampaign binding. Scripted connections can bind only the queries they use."""

    __slots__ = (
        "reference",
        "_client",
        "_list_contacts",
        "_get_contact",
        "_list_accounts",
        "_get_account",
        "_list_tags",
        "_get_tag",
        "_list_lists",
        "_get_list",
        "_list_deal_notes",
        "_get_deal_note",
    )

    def __init__(
        self,
        reference: ConnectionRef,
        list_contacts: Query[ListContactsInput, ContactsPage],
        get_contact: Query[GetContactInput, ContactMetadata],
        client: Client | _ProjectBinding | None = None,
        *,
        list_accounts: Query[ListAccountsInput, AccountsPage] | None = None,
        get_account: Query[GetAccountInput, AccountMetadata] | None = None,
        list_tags: Query[ListTagsInput, TagsPage] | None = None,
        get_tag: Query[GetTagInput, TagMetadata] | None = None,
        list_lists: Query[ListListsInput, ListsPage] | None = None,
        get_list: Query[GetListInput, ListMetadata] | None = None,
        list_deal_notes: Query[ListDealNotesInput, DealNotesPage] | None = None,
        get_deal_note: Query[GetDealNoteInput, DealNoteMetadata] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != "activecampaign" or list_contacts is None or get_contact is None:
            raise ValueError("ActiveCampaign requires a contact listing and lookup")
        for operation, definition in (
            (list_contacts, LIST_CONTACTS_DEFINITION),
            (get_contact, GET_CONTACT_DEFINITION),
            (list_accounts, LIST_ACCOUNTS_DEFINITION),
            (get_account, GET_ACCOUNT_DEFINITION),
            (list_tags, LIST_TAGS_DEFINITION),
            (get_tag, GET_TAG_DEFINITION),
            (list_lists, LIST_LISTS_DEFINITION),
            (get_list, GET_LIST_DEFINITION),
            (list_deal_notes, LIST_DEAL_NOTES_DEFINITION),
            (get_deal_note, GET_DEAL_NOTE_DEFINITION),
        ):
            if operation is not None and operation.definition().operation != definition.operation:
                raise ValueError("ActiveCampaign operation identity differs")
        self.reference = reference
        self._client = client
        self._list_contacts = list_contacts
        self._get_contact = get_contact
        self._list_accounts = list_accounts
        self._get_account = get_account
        self._list_tags = list_tags
        self._get_tag = get_tag
        self._list_lists = list_lists
        self._get_list = get_list
        self._list_deal_notes = list_deal_notes
        self._get_deal_note = get_deal_note

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        """Return the bound listContacts Query."""
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        """Return the bound getContact Query."""
        return self._get_contact

    def list_accounts(self) -> Query[ListAccountsInput, AccountsPage]:
        """Return the bound listAccounts Query."""
        if self._list_accounts is None:
            raise ValueError("listAccounts is not bound to this ActiveCampaign connection")
        return self._list_accounts

    def get_account(self) -> Query[GetAccountInput, AccountMetadata]:
        """Return the bound getAccount Query."""
        if self._get_account is None:
            raise ValueError("getAccount is not bound to this ActiveCampaign connection")
        return self._get_account

    def list_tags(self) -> Query[ListTagsInput, TagsPage]:
        """Return the bound listTags Query."""
        if self._list_tags is None:
            raise ValueError("listTags is not bound to this ActiveCampaign connection")
        return self._list_tags

    def get_tag(self) -> Query[GetTagInput, TagMetadata]:
        """Return the bound getTag Query."""
        if self._get_tag is None:
            raise ValueError("getTag is not bound to this ActiveCampaign connection")
        return self._get_tag

    def list_lists(self) -> Query[ListListsInput, ListsPage]:
        """Return the bound listLists Query."""
        if self._list_lists is None:
            raise ValueError("listLists is not bound to this ActiveCampaign connection")
        return self._list_lists

    def get_list(self) -> Query[GetListInput, ListMetadata]:
        """Return the bound getList Query."""
        if self._get_list is None:
            raise ValueError("getList is not bound to this ActiveCampaign connection")
        return self._get_list

    def list_deal_notes(self) -> Query[ListDealNotesInput, DealNotesPage]:
        """Return the bound listDealNotes Query."""
        if self._list_deal_notes is None:
            raise ValueError("listDealNotes is not bound to this ActiveCampaign connection")
        return self._list_deal_notes

    def get_deal_note(self) -> Query[GetDealNoteInput, DealNoteMetadata]:
        """Return the bound getDealNote Query."""
        if self._get_deal_note is None:
            raise ValueError("getDealNote is not bound to this ActiveCampaign connection")
        return self._get_deal_note

    async def aclose(self) -> None:
        """Close the owned HTTP transport, if this binding has one."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "activecampaign.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("ActiveCampaign connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every provider Query to the named connection."""
    if client is None:
        raise ValueError("ActiveCampaign client is required")
    return Connection(
        reference,
        client.list_contacts(),
        client.get_contact(),
        client,
        list_accounts=client.list_accounts(),
        get_account=client.get_account(),
        list_tags=client.list_tags(),
        get_tag=client.get_tag(),
        list_lists=client.list_lists(),
        get_list=client.get_list(),
        list_deal_notes=client.list_deal_notes(),
        get_deal_note=client.get_deal_note(),
    )


def new_connection_with_operations(
    list_contacts: Query[ListContactsInput, ContactsPage],
    get_contact: Query[GetContactInput, ContactMetadata],
    reference: ConnectionRef,
    *,
    list_accounts: Query[ListAccountsInput, AccountsPage] | None = None,
    get_account: Query[GetAccountInput, AccountMetadata] | None = None,
    list_tags: Query[ListTagsInput, TagsPage] | None = None,
    get_tag: Query[GetTagInput, TagMetadata] | None = None,
    list_lists: Query[ListListsInput, ListsPage] | None = None,
    get_list: Query[GetListInput, ListMetadata] | None = None,
    list_deal_notes: Query[ListDealNotesInput, DealNotesPage] | None = None,
    get_deal_note: Query[GetDealNoteInput, DealNoteMetadata] | None = None,
) -> Connection:
    """Bind custom or scripted Queries. Omitted Queries raise when requested by a Step."""
    return Connection(
        reference,
        list_contacts,
        get_contact,
        list_accounts=list_accounts,
        get_account=get_account,
        list_tags=list_tags,
        get_tag=get_tag,
        list_lists=list_lists,
        get_list=get_list,
        list_deal_notes=list_deal_notes,
        get_deal_note=get_deal_note,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the configured connection and resolve its credential per request."""
    binding = _load_project_connection(project, connection_name, http_client)
    return Connection(
        binding.reference,
        binding.list_contacts(),
        binding.get_contact(),
        binding,
        list_accounts=binding.list_accounts(),
        get_account=binding.get_account(),
        list_tags=binding.list_tags(),
        get_tag=binding.get_tag(),
        list_lists=binding.list_lists(),
        get_list=binding.get_list(),
        list_deal_notes=binding.list_deal_notes(),
        get_deal_note=binding.get_deal_note(),
    )
