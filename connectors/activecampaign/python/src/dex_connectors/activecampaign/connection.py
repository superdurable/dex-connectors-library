# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""ActiveCampaign connection and project credential binding."""

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated.connection import Connection as _ProjectBinding
from ._generated.connection import new_project_connection as _load_project_connection
from ._generated.definitions import (
    APPLY_TAG_TO_CONTACT_DEFINITION,
    CREATE_ACCOUNT_CONTACT_DEFINITION,
    CREATE_ACCOUNT_DEFINITION,
    CREATE_CONNECTION_DEFINITION,
    CREATE_DEAL_DEFINITION,
    CREATE_DEAL_NOTE_DEFINITION,
    CREATE_ECOMMERCE_CUSTOMER_DEFINITION,
    CREATE_TAG_DEFINITION,
    DELETE_ACCOUNT_CONTACT_DEFINITION,
    DELETE_ACCOUNT_DEFINITION,
    DELETE_CONNECTION_DEFINITION,
    DELETE_DEAL_DEFINITION,
    DELETE_ECOMMERCE_CUSTOMER_DEFINITION,
    DELETE_TAG_DEFINITION,
    GET_ACCOUNT_CONTACT_DEFINITION,
    GET_ACCOUNT_DEFINITION,
    GET_CONNECTION_DEFINITION,
    GET_CONTACT_DEFINITION,
    GET_DEAL_DEFINITION,
    GET_DEAL_NOTE_DEFINITION,
    GET_ECOMMERCE_CUSTOMER_DEFINITION,
    GET_ECOMMERCE_ORDER_DEFINITION,
    GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION,
    GET_LIST_DEFINITION,
    GET_TAG_DEFINITION,
    LIST_ACCOUNT_CONTACTS_DEFINITION,
    LIST_ACCOUNTS_DEFINITION,
    LIST_CONNECTIONS_DEFINITION,
    LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION,
    LIST_CONTACT_TAGS_DEFINITION,
    LIST_CONTACTS_DEFINITION,
    LIST_DEAL_NOTES_DEFINITION,
    LIST_DEALS_DEFINITION,
    LIST_ECOMMERCE_CUSTOMERS_DEFINITION,
    LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION,
    LIST_ECOMMERCE_ORDERS_DEFINITION,
    LIST_LISTS_DEFINITION,
    LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION,
    LIST_TAGS_DEFINITION,
    REMOVE_TAG_FROM_CONTACT_DEFINITION,
    SUBSCRIBE_CONTACT_TO_LIST_DEFINITION,
    SYNC_CONTACT_DEFINITION,
    UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION,
    UPDATE_ACCOUNT_CONTACT_DEFINITION,
    UPDATE_ACCOUNT_DEFINITION,
    UPDATE_CONNECTION_DEFINITION,
    UPDATE_CONTACT_DEFINITION,
    UPDATE_DEAL_DEFINITION,
    UPDATE_DEAL_NOTE_DEFINITION,
    UPDATE_ECOMMERCE_CUSTOMER_DEFINITION,
    UPDATE_TAG_DEFINITION,
    UPSERT_ECOMMERCE_ORDER_DEFINITION,
)
from .client import Client
from .models import (
    AccountContactAssociation,
    AccountContactDeletion,
    AccountContactsPage,
    AccountDeletion,
    AccountMetadata,
    AccountsPage,
    ApplyTagToContactInput,
    ConnectionDeletion,
    ConnectionMetadata,
    ConnectionsPage,
    ContactListMembership,
    ContactListMembershipsPage,
    ContactMetadata,
    ContactsPage,
    ContactTagAssociation,
    ContactTagAssociations,
    ContactTagRemoval,
    CreateAccountContactInput,
    CreateAccountInput,
    CreateConnectionInput,
    CreateDealInput,
    CreateDealNoteInput,
    CreateEcommerceCustomerInput,
    CreateTagInput,
    DealDeletion,
    DealMetadata,
    DealNoteMetadata,
    DealNotesPage,
    DealsPage,
    DeleteAccountContactInput,
    DeleteAccountInput,
    DeleteConnectionInput,
    DeleteDealInput,
    DeleteEcommerceCustomerInput,
    DeleteTagInput,
    EcommerceCustomerDeletion,
    EcommerceCustomerMetadata,
    EcommerceCustomersPage,
    EcommerceOrderMetadata,
    EcommerceOrderProductMetadata,
    EcommerceOrderProductsPage,
    EcommerceOrdersPage,
    EcommerceOrderUpsertMetadata,
    GetAccountContactInput,
    GetAccountInput,
    GetConnectionInput,
    GetContactInput,
    GetDealInput,
    GetDealNoteInput,
    GetEcommerceCustomerInput,
    GetEcommerceOrderInput,
    GetEcommerceOrderProductInput,
    GetListInput,
    GetTagInput,
    ListAccountContactsInput,
    ListAccountsInput,
    ListConnectionsInput,
    ListContactListMembershipsInput,
    ListContactsInput,
    ListContactTagsInput,
    ListDealNotesInput,
    ListDealsInput,
    ListEcommerceCustomersInput,
    ListEcommerceOrderProductsInput,
    ListEcommerceOrdersInput,
    ListListsInput,
    ListMetadata,
    ListProductsForEcommerceOrderInput,
    ListsPage,
    ListTagsInput,
    RemoveTagFromContactInput,
    SetContactListMembershipInput,
    SyncContactInput,
    TagDeletion,
    TagMetadata,
    TagsPage,
    UpdateAccountContactInput,
    UpdateAccountInput,
    UpdateConnectionInput,
    UpdateContactInput,
    UpdateDealInput,
    UpdateDealNoteInput,
    UpdateEcommerceCustomerInput,
    UpdateTagInput,
    UpsertEcommerceOrderInput,
)


class Connection:
    """Named ActiveCampaign binding. Scripted connections can bind the operations they use."""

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
        "_update_account",
        "_update_account_contact",
        "_update_connection",
        "_update_contact",
        "_sync_contact",
        "_update_deal",
        "_update_deal_note",
        "_update_ecommerce_customer",
        "_update_tag",
        "_create_account",
        "_create_account_contact",
        "_create_connection",
        "_create_deal",
        "_create_deal_note",
        "_create_ecommerce_customer",
        "_create_tag",
        "_upsert_ecommerce_order",
        "_apply_tag_to_contact",
        "_remove_tag_from_contact",
        "_subscribe_contact_to_list",
        "_unsubscribe_contact_from_list",
        "_delete_account",
        "_delete_account_contact",
        "_delete_connection",
        "_delete_deal",
        "_delete_ecommerce_customer",
        "_delete_tag",
        "_list_deals",
        "_get_deal",
        "_list_ecommerce_customers",
        "_get_ecommerce_customer",
        "_list_ecommerce_orders",
        "_get_ecommerce_order",
        "_list_ecommerce_order_products",
        "_get_ecommerce_order_product",
        "_list_products_for_ecommerce_order",
        "_list_account_contacts",
        "_get_account_contact",
        "_list_contact_list_memberships",
        "_list_contact_tags",
        "_list_connections",
        "_get_connection",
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
        update_account: Mutation[UpdateAccountInput, AccountMetadata] | None = None,
        update_account_contact: Mutation[UpdateAccountContactInput, AccountContactAssociation] | None = None,
        update_connection: Mutation[UpdateConnectionInput, ConnectionMetadata] | None = None,
        update_contact: Mutation[UpdateContactInput, ContactMetadata] | None = None,
        sync_contact: Mutation[SyncContactInput, ContactMetadata] | None = None,
        update_deal: Mutation[UpdateDealInput, DealMetadata] | None = None,
        update_deal_note: Mutation[UpdateDealNoteInput, DealNoteMetadata] | None = None,
        update_ecommerce_customer: Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata]
        | None = None,
        update_tag: Mutation[UpdateTagInput, TagMetadata] | None = None,
        create_account: Mutation[CreateAccountInput, AccountMetadata] | None = None,
        create_account_contact: Mutation[CreateAccountContactInput, AccountContactAssociation] | None = None,
        create_connection: Mutation[CreateConnectionInput, ConnectionMetadata] | None = None,
        create_deal: Mutation[CreateDealInput, DealMetadata] | None = None,
        create_deal_note: Mutation[CreateDealNoteInput, DealNoteMetadata] | None = None,
        create_ecommerce_customer: Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata]
        | None = None,
        create_tag: Mutation[CreateTagInput, TagMetadata] | None = None,
        upsert_ecommerce_order: Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata]
        | None = None,
        apply_tag_to_contact: Mutation[ApplyTagToContactInput, ContactTagAssociation] | None = None,
        remove_tag_from_contact: Mutation[RemoveTagFromContactInput, ContactTagRemoval] | None = None,
        subscribe_contact_to_list: Mutation[SetContactListMembershipInput, ContactListMembership]
        | None = None,
        unsubscribe_contact_from_list: Mutation[SetContactListMembershipInput, ContactListMembership]
        | None = None,
        delete_account: Mutation[DeleteAccountInput, AccountDeletion] | None = None,
        delete_account_contact: Mutation[DeleteAccountContactInput, AccountContactDeletion] | None = None,
        delete_connection: Mutation[DeleteConnectionInput, ConnectionDeletion] | None = None,
        delete_deal: Mutation[DeleteDealInput, DealDeletion] | None = None,
        delete_ecommerce_customer: Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion]
        | None = None,
        delete_tag: Mutation[DeleteTagInput, TagDeletion] | None = None,
        list_deals: Query[ListDealsInput, DealsPage] | None = None,
        get_deal: Query[GetDealInput, DealMetadata] | None = None,
        list_ecommerce_customers: Query[ListEcommerceCustomersInput, EcommerceCustomersPage] | None = None,
        get_ecommerce_customer: Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata] | None = None,
        list_ecommerce_orders: Query[ListEcommerceOrdersInput, EcommerceOrdersPage] | None = None,
        get_ecommerce_order: Query[GetEcommerceOrderInput, EcommerceOrderMetadata] | None = None,
        list_ecommerce_order_products: Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage]
        | None = None,
        get_ecommerce_order_product: Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata]
        | None = None,
        list_products_for_ecommerce_order: Query[
            ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage
        ]
        | None = None,
        list_account_contacts: Query[ListAccountContactsInput, AccountContactsPage] | None = None,
        get_account_contact: Query[GetAccountContactInput, AccountContactAssociation] | None = None,
        list_contact_list_memberships: Query[ListContactListMembershipsInput, ContactListMembershipsPage]
        | None = None,
        list_contact_tags: Query[ListContactTagsInput, ContactTagAssociations] | None = None,
        list_connections: Query[ListConnectionsInput, ConnectionsPage] | None = None,
        get_connection: Query[GetConnectionInput, ConnectionMetadata] | None = None,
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
            (update_account, UPDATE_ACCOUNT_DEFINITION),
            (update_account_contact, UPDATE_ACCOUNT_CONTACT_DEFINITION),
            (update_connection, UPDATE_CONNECTION_DEFINITION),
            (update_contact, UPDATE_CONTACT_DEFINITION),
            (sync_contact, SYNC_CONTACT_DEFINITION),
            (update_deal, UPDATE_DEAL_DEFINITION),
            (update_deal_note, UPDATE_DEAL_NOTE_DEFINITION),
            (update_ecommerce_customer, UPDATE_ECOMMERCE_CUSTOMER_DEFINITION),
            (update_tag, UPDATE_TAG_DEFINITION),
            (create_account, CREATE_ACCOUNT_DEFINITION),
            (create_account_contact, CREATE_ACCOUNT_CONTACT_DEFINITION),
            (create_connection, CREATE_CONNECTION_DEFINITION),
            (create_deal, CREATE_DEAL_DEFINITION),
            (create_deal_note, CREATE_DEAL_NOTE_DEFINITION),
            (create_ecommerce_customer, CREATE_ECOMMERCE_CUSTOMER_DEFINITION),
            (create_tag, CREATE_TAG_DEFINITION),
            (upsert_ecommerce_order, UPSERT_ECOMMERCE_ORDER_DEFINITION),
            (apply_tag_to_contact, APPLY_TAG_TO_CONTACT_DEFINITION),
            (remove_tag_from_contact, REMOVE_TAG_FROM_CONTACT_DEFINITION),
            (subscribe_contact_to_list, SUBSCRIBE_CONTACT_TO_LIST_DEFINITION),
            (unsubscribe_contact_from_list, UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION),
            (delete_account, DELETE_ACCOUNT_DEFINITION),
            (delete_account_contact, DELETE_ACCOUNT_CONTACT_DEFINITION),
            (delete_connection, DELETE_CONNECTION_DEFINITION),
            (delete_deal, DELETE_DEAL_DEFINITION),
            (delete_ecommerce_customer, DELETE_ECOMMERCE_CUSTOMER_DEFINITION),
            (delete_tag, DELETE_TAG_DEFINITION),
            (list_deals, LIST_DEALS_DEFINITION),
            (get_deal, GET_DEAL_DEFINITION),
            (list_ecommerce_customers, LIST_ECOMMERCE_CUSTOMERS_DEFINITION),
            (get_ecommerce_customer, GET_ECOMMERCE_CUSTOMER_DEFINITION),
            (list_ecommerce_orders, LIST_ECOMMERCE_ORDERS_DEFINITION),
            (get_ecommerce_order, GET_ECOMMERCE_ORDER_DEFINITION),
            (list_ecommerce_order_products, LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION),
            (get_ecommerce_order_product, GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION),
            (list_products_for_ecommerce_order, LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION),
            (list_account_contacts, LIST_ACCOUNT_CONTACTS_DEFINITION),
            (get_account_contact, GET_ACCOUNT_CONTACT_DEFINITION),
            (list_contact_list_memberships, LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION),
            (list_contact_tags, LIST_CONTACT_TAGS_DEFINITION),
            (list_connections, LIST_CONNECTIONS_DEFINITION),
            (get_connection, GET_CONNECTION_DEFINITION),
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
        self._update_account = update_account
        self._update_account_contact = update_account_contact
        self._update_connection = update_connection
        self._update_contact = update_contact
        self._sync_contact = sync_contact
        self._update_deal = update_deal
        self._update_deal_note = update_deal_note
        self._update_ecommerce_customer = update_ecommerce_customer
        self._update_tag = update_tag
        self._create_account = create_account
        self._create_account_contact = create_account_contact
        self._create_connection = create_connection
        self._create_deal = create_deal
        self._create_deal_note = create_deal_note
        self._create_ecommerce_customer = create_ecommerce_customer
        self._create_tag = create_tag
        self._upsert_ecommerce_order = upsert_ecommerce_order
        self._apply_tag_to_contact = apply_tag_to_contact
        self._remove_tag_from_contact = remove_tag_from_contact
        self._subscribe_contact_to_list = subscribe_contact_to_list
        self._unsubscribe_contact_from_list = unsubscribe_contact_from_list
        self._delete_account = delete_account
        self._delete_account_contact = delete_account_contact
        self._delete_connection = delete_connection
        self._delete_deal = delete_deal
        self._delete_ecommerce_customer = delete_ecommerce_customer
        self._delete_tag = delete_tag
        self._list_deals = list_deals
        self._get_deal = get_deal
        self._list_ecommerce_customers = list_ecommerce_customers
        self._get_ecommerce_customer = get_ecommerce_customer
        self._list_ecommerce_orders = list_ecommerce_orders
        self._get_ecommerce_order = get_ecommerce_order
        self._list_ecommerce_order_products = list_ecommerce_order_products
        self._get_ecommerce_order_product = get_ecommerce_order_product
        self._list_products_for_ecommerce_order = list_products_for_ecommerce_order
        self._list_account_contacts = list_account_contacts
        self._get_account_contact = get_account_contact
        self._list_contact_list_memberships = list_contact_list_memberships
        self._list_contact_tags = list_contact_tags
        self._list_connections = list_connections
        self._get_connection = get_connection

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

    def list_account_contacts(self) -> Query[ListAccountContactsInput, AccountContactsPage]:
        """Return the listAccountContacts Query bound to this connection."""
        if self._list_account_contacts is None:
            raise ValueError("listAccountContacts is not bound to this ActiveCampaign connection")
        return self._list_account_contacts

    def get_account_contact(self) -> Query[GetAccountContactInput, AccountContactAssociation]:
        """Return the getAccountContact Query bound to this connection."""
        if self._get_account_contact is None:
            raise ValueError("getAccountContact is not bound to this ActiveCampaign connection")
        return self._get_account_contact

    def list_contact_list_memberships(
        self,
    ) -> Query[ListContactListMembershipsInput, ContactListMembershipsPage]:
        """Return the listContactListMemberships Query bound to this connection."""
        if self._list_contact_list_memberships is None:
            raise ValueError("listContactListMemberships is not bound to this ActiveCampaign connection")
        return self._list_contact_list_memberships

    def list_contact_tags(self) -> Query[ListContactTagsInput, ContactTagAssociations]:
        """Return the listContactTags Query bound to this connection."""
        if self._list_contact_tags is None:
            raise ValueError("listContactTags is not bound to this ActiveCampaign connection")
        return self._list_contact_tags

    def list_connections(self) -> Query[ListConnectionsInput, ConnectionsPage]:
        """Return the listConnections Query bound to this connection."""
        if self._list_connections is None:
            raise ValueError("listConnections is not bound to this ActiveCampaign connection")
        return self._list_connections

    def get_connection(self) -> Query[GetConnectionInput, ConnectionMetadata]:
        """Return the getConnection Query bound to this connection."""
        if self._get_connection is None:
            raise ValueError("getConnection is not bound to this ActiveCampaign connection")
        return self._get_connection

    def list_deals(self) -> Query[ListDealsInput, DealsPage]:
        """Return the listDeals Query bound to this connection."""
        if self._list_deals is None:
            raise ValueError("listDeals is not bound to this ActiveCampaign connection")
        return self._list_deals

    def get_deal(self) -> Query[GetDealInput, DealMetadata]:
        """Return the getDeal Query bound to this connection."""
        if self._get_deal is None:
            raise ValueError("getDeal is not bound to this ActiveCampaign connection")
        return self._get_deal

    def list_ecommerce_customers(self) -> Query[ListEcommerceCustomersInput, EcommerceCustomersPage]:
        """Return the listEcommerceCustomers Query bound to this connection."""
        if self._list_ecommerce_customers is None:
            raise ValueError("listEcommerceCustomers is not bound to this ActiveCampaign connection")
        return self._list_ecommerce_customers

    def get_ecommerce_customer(self) -> Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata]:
        """Return the getEcommerceCustomer Query bound to this connection."""
        if self._get_ecommerce_customer is None:
            raise ValueError("getEcommerceCustomer is not bound to this ActiveCampaign connection")
        return self._get_ecommerce_customer

    def list_ecommerce_orders(self) -> Query[ListEcommerceOrdersInput, EcommerceOrdersPage]:
        """Return the listEcommerceOrders Query bound to this connection."""
        if self._list_ecommerce_orders is None:
            raise ValueError("listEcommerceOrders is not bound to this ActiveCampaign connection")
        return self._list_ecommerce_orders

    def get_ecommerce_order(self) -> Query[GetEcommerceOrderInput, EcommerceOrderMetadata]:
        """Return the getEcommerceOrder Query bound to this connection."""
        if self._get_ecommerce_order is None:
            raise ValueError("getEcommerceOrder is not bound to this ActiveCampaign connection")
        return self._get_ecommerce_order

    def list_ecommerce_order_products(
        self,
    ) -> Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage]:
        """Return the listEcommerceOrderProducts Query bound to this connection."""
        if self._list_ecommerce_order_products is None:
            raise ValueError("listEcommerceOrderProducts is not bound to this ActiveCampaign connection")
        return self._list_ecommerce_order_products

    def get_ecommerce_order_product(
        self,
    ) -> Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata]:
        """Return the getEcommerceOrderProduct Query bound to this connection."""
        if self._get_ecommerce_order_product is None:
            raise ValueError("getEcommerceOrderProduct is not bound to this ActiveCampaign connection")
        return self._get_ecommerce_order_product

    def list_products_for_ecommerce_order(
        self,
    ) -> Query[ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage]:
        """Return the listProductsForEcommerceOrder Query bound to this connection."""
        if self._list_products_for_ecommerce_order is None:
            raise ValueError("listProductsForEcommerceOrder is not bound to this ActiveCampaign connection")
        return self._list_products_for_ecommerce_order

    def delete_account(self) -> Mutation[DeleteAccountInput, AccountDeletion]:
        """Return the deleteAccount Mutation bound to this connection."""
        if self._delete_account is None:
            raise ValueError("deleteAccount is not bound to this ActiveCampaign connection")
        return self._delete_account

    def delete_account_contact(self) -> Mutation[DeleteAccountContactInput, AccountContactDeletion]:
        """Return the deleteAccountContact Mutation bound to this connection."""
        if self._delete_account_contact is None:
            raise ValueError("deleteAccountContact is not bound to this ActiveCampaign connection")
        return self._delete_account_contact

    def delete_connection(self) -> Mutation[DeleteConnectionInput, ConnectionDeletion]:
        """Return the deleteConnection Mutation bound to this connection."""
        if self._delete_connection is None:
            raise ValueError("deleteConnection is not bound to this ActiveCampaign connection")
        return self._delete_connection

    def delete_deal(self) -> Mutation[DeleteDealInput, DealDeletion]:
        """Return the deleteDeal Mutation bound to this connection."""
        if self._delete_deal is None:
            raise ValueError("deleteDeal is not bound to this ActiveCampaign connection")
        return self._delete_deal

    def delete_ecommerce_customer(self) -> Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion]:
        """Return the deleteEcommerceCustomer Mutation bound to this connection."""
        if self._delete_ecommerce_customer is None:
            raise ValueError("deleteEcommerceCustomer is not bound to this ActiveCampaign connection")
        return self._delete_ecommerce_customer

    def delete_tag(self) -> Mutation[DeleteTagInput, TagDeletion]:
        """Return the deleteTag Mutation bound to this connection."""
        if self._delete_tag is None:
            raise ValueError("deleteTag is not bound to this ActiveCampaign connection")
        return self._delete_tag

    def update_account(self) -> Mutation[UpdateAccountInput, AccountMetadata]:
        """Return the updateAccount Mutation bound to this connection."""
        if self._update_account is None:
            raise ValueError("updateAccount is not bound to this ActiveCampaign connection")
        return self._update_account

    def update_account_contact(self) -> Mutation[UpdateAccountContactInput, AccountContactAssociation]:
        """Return the updateAccountContact Mutation bound to this connection."""
        if self._update_account_contact is None:
            raise ValueError("updateAccountContact is not bound to this ActiveCampaign connection")
        return self._update_account_contact

    def update_connection(self) -> Mutation[UpdateConnectionInput, ConnectionMetadata]:
        """Return the updateConnection Mutation bound to this connection."""
        if self._update_connection is None:
            raise ValueError("updateConnection is not bound to this ActiveCampaign connection")
        return self._update_connection

    def update_contact(self) -> Mutation[UpdateContactInput, ContactMetadata]:
        """Return the updateContact Mutation bound to this connection."""
        if self._update_contact is None:
            raise ValueError("updateContact is not bound to this ActiveCampaign connection")
        return self._update_contact

    def sync_contact(self) -> Mutation[SyncContactInput, ContactMetadata]:
        """Return the syncContact Mutation bound to this connection."""
        if self._sync_contact is None:
            raise ValueError("syncContact is not bound to this ActiveCampaign connection")
        return self._sync_contact

    def update_deal(self) -> Mutation[UpdateDealInput, DealMetadata]:
        """Return the updateDeal Mutation bound to this connection."""
        if self._update_deal is None:
            raise ValueError("updateDeal is not bound to this ActiveCampaign connection")
        return self._update_deal

    def update_deal_note(self) -> Mutation[UpdateDealNoteInput, DealNoteMetadata]:
        """Return the updateDealNote Mutation bound to this connection."""
        if self._update_deal_note is None:
            raise ValueError("updateDealNote is not bound to this ActiveCampaign connection")
        return self._update_deal_note

    def update_ecommerce_customer(self) -> Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata]:
        """Return the updateEcommerceCustomer Mutation bound to this connection."""
        if self._update_ecommerce_customer is None:
            raise ValueError("updateEcommerceCustomer is not bound to this ActiveCampaign connection")
        return self._update_ecommerce_customer

    def update_tag(self) -> Mutation[UpdateTagInput, TagMetadata]:
        """Return the updateTag Mutation bound to this connection."""
        if self._update_tag is None:
            raise ValueError("updateTag is not bound to this ActiveCampaign connection")
        return self._update_tag

    def create_account(self) -> Mutation[CreateAccountInput, AccountMetadata]:
        """Return the createAccount Mutation bound to this connection."""
        if self._create_account is None:
            raise ValueError("createAccount is not bound to this ActiveCampaign connection")
        return self._create_account

    def create_account_contact(self) -> Mutation[CreateAccountContactInput, AccountContactAssociation]:
        """Return the createAccountContact Mutation bound to this connection."""
        if self._create_account_contact is None:
            raise ValueError("createAccountContact is not bound to this ActiveCampaign connection")
        return self._create_account_contact

    def create_connection(self) -> Mutation[CreateConnectionInput, ConnectionMetadata]:
        """Return the createConnection Mutation bound to this connection."""
        if self._create_connection is None:
            raise ValueError("createConnection is not bound to this ActiveCampaign connection")
        return self._create_connection

    def create_deal(self) -> Mutation[CreateDealInput, DealMetadata]:
        """Return the createDeal Mutation bound to this connection."""
        if self._create_deal is None:
            raise ValueError("createDeal is not bound to this ActiveCampaign connection")
        return self._create_deal

    def create_deal_note(self) -> Mutation[CreateDealNoteInput, DealNoteMetadata]:
        """Return the createDealNote Mutation bound to this connection."""
        if self._create_deal_note is None:
            raise ValueError("createDealNote is not bound to this ActiveCampaign connection")
        return self._create_deal_note

    def create_ecommerce_customer(self) -> Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata]:
        """Return the createEcommerceCustomer Mutation bound to this connection."""
        if self._create_ecommerce_customer is None:
            raise ValueError("createEcommerceCustomer is not bound to this ActiveCampaign connection")
        return self._create_ecommerce_customer

    def create_tag(self) -> Mutation[CreateTagInput, TagMetadata]:
        """Return the createTag Mutation bound to this connection."""
        if self._create_tag is None:
            raise ValueError("createTag is not bound to this ActiveCampaign connection")
        return self._create_tag

    def upsert_ecommerce_order(self) -> Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata]:
        """Return the upsertEcommerceOrder Mutation bound to this connection."""
        if self._upsert_ecommerce_order is None:
            raise ValueError("upsertEcommerceOrder is not bound to this ActiveCampaign connection")
        return self._upsert_ecommerce_order

    def apply_tag_to_contact(self) -> Mutation[ApplyTagToContactInput, ContactTagAssociation]:
        """Return the applyTagToContact Mutation bound to this connection."""
        if self._apply_tag_to_contact is None:
            raise ValueError("applyTagToContact is not bound to this ActiveCampaign connection")
        return self._apply_tag_to_contact

    def remove_tag_from_contact(self) -> Mutation[RemoveTagFromContactInput, ContactTagRemoval]:
        """Return the removeTagFromContact Mutation bound to this connection."""
        if self._remove_tag_from_contact is None:
            raise ValueError("removeTagFromContact is not bound to this ActiveCampaign connection")
        return self._remove_tag_from_contact

    def subscribe_contact_to_list(self) -> Mutation[SetContactListMembershipInput, ContactListMembership]:
        """Return the subscribeContactToList Mutation bound to this connection."""
        if self._subscribe_contact_to_list is None:
            raise ValueError("subscribeContactToList is not bound to this ActiveCampaign connection")
        return self._subscribe_contact_to_list

    def unsubscribe_contact_from_list(self) -> Mutation[SetContactListMembershipInput, ContactListMembership]:
        """Return the unsubscribeContactFromList Mutation bound to this connection."""
        if self._unsubscribe_contact_from_list is None:
            raise ValueError("unsubscribeContactFromList is not bound to this ActiveCampaign connection")
        return self._unsubscribe_contact_from_list

    async def aclose(self) -> None:
        """Close the owned HTTP transport, if this binding has one."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "activecampaign.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("ActiveCampaign connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every supported operation to the named connection."""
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
        update_account=client.update_account(),
        update_account_contact=client.update_account_contact(),
        update_connection=client.update_connection(),
        update_contact=client.update_contact(),
        sync_contact=client.sync_contact(),
        update_deal=client.update_deal(),
        update_deal_note=client.update_deal_note(),
        update_ecommerce_customer=client.update_ecommerce_customer(),
        update_tag=client.update_tag(),
        create_account=client.create_account(),
        create_account_contact=client.create_account_contact(),
        create_connection=client.create_connection(),
        create_deal=client.create_deal(),
        create_deal_note=client.create_deal_note(),
        create_ecommerce_customer=client.create_ecommerce_customer(),
        create_tag=client.create_tag(),
        upsert_ecommerce_order=client.upsert_ecommerce_order(),
        apply_tag_to_contact=client.apply_tag_to_contact(),
        remove_tag_from_contact=client.remove_tag_from_contact(),
        subscribe_contact_to_list=client.subscribe_contact_to_list(),
        unsubscribe_contact_from_list=client.unsubscribe_contact_from_list(),
        delete_account=client.delete_account(),
        delete_account_contact=client.delete_account_contact(),
        delete_connection=client.delete_connection(),
        delete_deal=client.delete_deal(),
        delete_ecommerce_customer=client.delete_ecommerce_customer(),
        delete_tag=client.delete_tag(),
        list_deals=client.list_deals(),
        get_deal=client.get_deal(),
        list_ecommerce_customers=client.list_ecommerce_customers(),
        get_ecommerce_customer=client.get_ecommerce_customer(),
        list_ecommerce_orders=client.list_ecommerce_orders(),
        get_ecommerce_order=client.get_ecommerce_order(),
        list_ecommerce_order_products=client.list_ecommerce_order_products(),
        get_ecommerce_order_product=client.get_ecommerce_order_product(),
        list_products_for_ecommerce_order=client.list_products_for_ecommerce_order(),
        list_account_contacts=client.list_account_contacts(),
        get_account_contact=client.get_account_contact(),
        list_contact_list_memberships=client.list_contact_list_memberships(),
        list_contact_tags=client.list_contact_tags(),
        list_connections=client.list_connections(),
        get_connection=client.get_connection(),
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
    update_account: Mutation[UpdateAccountInput, AccountMetadata] | None = None,
    update_account_contact: Mutation[UpdateAccountContactInput, AccountContactAssociation] | None = None,
    update_connection: Mutation[UpdateConnectionInput, ConnectionMetadata] | None = None,
    update_contact: Mutation[UpdateContactInput, ContactMetadata] | None = None,
    sync_contact: Mutation[SyncContactInput, ContactMetadata] | None = None,
    update_deal: Mutation[UpdateDealInput, DealMetadata] | None = None,
    update_deal_note: Mutation[UpdateDealNoteInput, DealNoteMetadata] | None = None,
    update_ecommerce_customer: Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata]
    | None = None,
    update_tag: Mutation[UpdateTagInput, TagMetadata] | None = None,
    create_account: Mutation[CreateAccountInput, AccountMetadata] | None = None,
    create_account_contact: Mutation[CreateAccountContactInput, AccountContactAssociation] | None = None,
    create_connection: Mutation[CreateConnectionInput, ConnectionMetadata] | None = None,
    create_deal: Mutation[CreateDealInput, DealMetadata] | None = None,
    create_deal_note: Mutation[CreateDealNoteInput, DealNoteMetadata] | None = None,
    create_ecommerce_customer: Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata]
    | None = None,
    create_tag: Mutation[CreateTagInput, TagMetadata] | None = None,
    upsert_ecommerce_order: Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata] | None = None,
    apply_tag_to_contact: Mutation[ApplyTagToContactInput, ContactTagAssociation] | None = None,
    remove_tag_from_contact: Mutation[RemoveTagFromContactInput, ContactTagRemoval] | None = None,
    subscribe_contact_to_list: Mutation[SetContactListMembershipInput, ContactListMembership] | None = None,
    unsubscribe_contact_from_list: Mutation[SetContactListMembershipInput, ContactListMembership]
    | None = None,
    delete_account: Mutation[DeleteAccountInput, AccountDeletion] | None = None,
    delete_account_contact: Mutation[DeleteAccountContactInput, AccountContactDeletion] | None = None,
    delete_connection: Mutation[DeleteConnectionInput, ConnectionDeletion] | None = None,
    delete_deal: Mutation[DeleteDealInput, DealDeletion] | None = None,
    delete_ecommerce_customer: Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion]
    | None = None,
    delete_tag: Mutation[DeleteTagInput, TagDeletion] | None = None,
    list_deals: Query[ListDealsInput, DealsPage] | None = None,
    get_deal: Query[GetDealInput, DealMetadata] | None = None,
    list_ecommerce_customers: Query[ListEcommerceCustomersInput, EcommerceCustomersPage] | None = None,
    get_ecommerce_customer: Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata] | None = None,
    list_ecommerce_orders: Query[ListEcommerceOrdersInput, EcommerceOrdersPage] | None = None,
    get_ecommerce_order: Query[GetEcommerceOrderInput, EcommerceOrderMetadata] | None = None,
    list_ecommerce_order_products: Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage]
    | None = None,
    get_ecommerce_order_product: Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata]
    | None = None,
    list_products_for_ecommerce_order: Query[ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage]
    | None = None,
    list_account_contacts: Query[ListAccountContactsInput, AccountContactsPage] | None = None,
    get_account_contact: Query[GetAccountContactInput, AccountContactAssociation] | None = None,
    list_contact_list_memberships: Query[ListContactListMembershipsInput, ContactListMembershipsPage]
    | None = None,
    list_contact_tags: Query[ListContactTagsInput, ContactTagAssociations] | None = None,
    list_connections: Query[ListConnectionsInput, ConnectionsPage] | None = None,
    get_connection: Query[GetConnectionInput, ConnectionMetadata] | None = None,
) -> Connection:
    """Bind custom operations. A Step requesting an omitted operation raises an error."""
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
        update_account=update_account,
        update_account_contact=update_account_contact,
        update_connection=update_connection,
        update_contact=update_contact,
        sync_contact=sync_contact,
        update_deal=update_deal,
        update_deal_note=update_deal_note,
        update_ecommerce_customer=update_ecommerce_customer,
        update_tag=update_tag,
        create_account=create_account,
        create_account_contact=create_account_contact,
        create_connection=create_connection,
        create_deal=create_deal,
        create_deal_note=create_deal_note,
        create_ecommerce_customer=create_ecommerce_customer,
        create_tag=create_tag,
        upsert_ecommerce_order=upsert_ecommerce_order,
        apply_tag_to_contact=apply_tag_to_contact,
        remove_tag_from_contact=remove_tag_from_contact,
        subscribe_contact_to_list=subscribe_contact_to_list,
        unsubscribe_contact_from_list=unsubscribe_contact_from_list,
        delete_account=delete_account,
        delete_account_contact=delete_account_contact,
        delete_connection=delete_connection,
        delete_deal=delete_deal,
        delete_ecommerce_customer=delete_ecommerce_customer,
        delete_tag=delete_tag,
        list_deals=list_deals,
        get_deal=get_deal,
        list_ecommerce_customers=list_ecommerce_customers,
        get_ecommerce_customer=get_ecommerce_customer,
        list_ecommerce_orders=list_ecommerce_orders,
        get_ecommerce_order=get_ecommerce_order,
        list_ecommerce_order_products=list_ecommerce_order_products,
        get_ecommerce_order_product=get_ecommerce_order_product,
        list_products_for_ecommerce_order=list_products_for_ecommerce_order,
        list_account_contacts=list_account_contacts,
        get_account_contact=get_account_contact,
        list_contact_list_memberships=list_contact_list_memberships,
        list_contact_tags=list_contact_tags,
        list_connections=list_connections,
        get_connection=get_connection,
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
        update_account=binding.update_account(),
        update_account_contact=binding.update_account_contact(),
        update_connection=binding.update_connection(),
        update_contact=binding.update_contact(),
        sync_contact=binding.sync_contact(),
        update_deal=binding.update_deal(),
        update_deal_note=binding.update_deal_note(),
        update_ecommerce_customer=binding.update_ecommerce_customer(),
        update_tag=binding.update_tag(),
        create_account=binding.create_account(),
        create_account_contact=binding.create_account_contact(),
        create_connection=binding.create_connection(),
        create_deal=binding.create_deal(),
        create_deal_note=binding.create_deal_note(),
        create_ecommerce_customer=binding.create_ecommerce_customer(),
        create_tag=binding.create_tag(),
        upsert_ecommerce_order=binding.upsert_ecommerce_order(),
        apply_tag_to_contact=binding.apply_tag_to_contact(),
        remove_tag_from_contact=binding.remove_tag_from_contact(),
        subscribe_contact_to_list=binding.subscribe_contact_to_list(),
        unsubscribe_contact_from_list=binding.unsubscribe_contact_from_list(),
        delete_account=binding.delete_account(),
        delete_account_contact=binding.delete_account_contact(),
        delete_connection=binding.delete_connection(),
        delete_deal=binding.delete_deal(),
        delete_ecommerce_customer=binding.delete_ecommerce_customer(),
        delete_tag=binding.delete_tag(),
        list_deals=binding.list_deals(),
        get_deal=binding.get_deal(),
        list_ecommerce_customers=binding.list_ecommerce_customers(),
        get_ecommerce_customer=binding.get_ecommerce_customer(),
        list_ecommerce_orders=binding.list_ecommerce_orders(),
        get_ecommerce_order=binding.get_ecommerce_order(),
        list_ecommerce_order_products=binding.list_ecommerce_order_products(),
        get_ecommerce_order_product=binding.get_ecommerce_order_product(),
        list_products_for_ecommerce_order=binding.list_products_for_ecommerce_order(),
        list_account_contacts=binding.list_account_contacts(),
        get_account_contact=binding.get_account_contact(),
        list_contact_list_memberships=binding.list_contact_list_memberships(),
        list_contact_tags=binding.list_contact_tags(),
        list_connections=binding.list_connections(),
        get_connection=binding.get_connection(),
    )
