# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, APPLY_TAG_TO_CONTACT_DEFINITION, CREATE_ACCOUNT_CONTACT_DEFINITION, CREATE_ACCOUNT_DEFINITION, CREATE_CONNECTION_DEFINITION, CREATE_DEAL_DEFINITION, CREATE_DEAL_NOTE_DEFINITION, CREATE_ECOMMERCE_CUSTOMER_DEFINITION, CREATE_TAG_DEFINITION, DELETE_ACCOUNT_CONTACT_DEFINITION, DELETE_ACCOUNT_DEFINITION, DELETE_CONNECTION_DEFINITION, DELETE_DEAL_DEFINITION, DELETE_ECOMMERCE_CUSTOMER_DEFINITION, DELETE_TAG_DEFINITION, GET_ACCOUNT_CONTACT_DEFINITION, GET_ACCOUNT_DEFINITION, GET_CONNECTION_DEFINITION, GET_CONTACT_DEFINITION, GET_DEAL_DEFINITION, GET_DEAL_NOTE_DEFINITION, GET_ECOMMERCE_CUSTOMER_DEFINITION, GET_ECOMMERCE_ORDER_DEFINITION, GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION, GET_LIST_DEFINITION, GET_TAG_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_ACCOUNT_CONTACTS_DEFINITION, LIST_CONNECTIONS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION, LIST_CONTACT_TAGS_DEFINITION, LIST_DEALS_DEFINITION, LIST_DEAL_NOTES_DEFINITION, LIST_ECOMMERCE_CUSTOMERS_DEFINITION, LIST_ECOMMERCE_ORDERS_DEFINITION, LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION, LIST_LISTS_DEFINITION, LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION, LIST_TAGS_DEFINITION, REMOVE_TAG_FROM_CONTACT_DEFINITION, SUBSCRIBE_CONTACT_TO_LIST_DEFINITION, SYNC_CONTACT_DEFINITION, UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION, UPDATE_ACCOUNT_CONTACT_DEFINITION, UPDATE_ACCOUNT_DEFINITION, UPDATE_CONNECTION_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_DEAL_DEFINITION, UPDATE_DEAL_NOTE_DEFINITION, UPDATE_ECOMMERCE_CUSTOMER_DEFINITION, UPDATE_TAG_DEFINITION, UPSERT_ECOMMERCE_ORDER_DEFINITION
from ..models import AccountContactAssociation, AccountContactDeletion, AccountContactsPage, AccountDeletion, AccountMetadata, AccountsPage, ApplyTagToContactInput, ConnectionDeletion, ConnectionMetadata, ConnectionsPage, ContactListMembership, ContactListMembershipsPage, ContactMetadata, ContactTagAssociation, ContactTagAssociations, ContactTagRemoval, ContactsPage, CreateAccountContactInput, CreateAccountInput, CreateConnectionInput, CreateDealInput, CreateDealNoteInput, CreateEcommerceCustomerInput, CreateTagInput, DealDeletion, DealMetadata, DealNoteMetadata, DealNotesPage, DealsPage, DeleteAccountContactInput, DeleteAccountInput, DeleteConnectionInput, DeleteDealInput, DeleteEcommerceCustomerInput, DeleteTagInput, EcommerceCustomerDeletion, EcommerceCustomerMetadata, EcommerceCustomersPage, EcommerceOrderMetadata, EcommerceOrderProductMetadata, EcommerceOrderProductsPage, EcommerceOrderUpsertMetadata, EcommerceOrdersPage, GetAccountContactInput, GetAccountInput, GetConnectionInput, GetContactInput, GetDealInput, GetDealNoteInput, GetEcommerceCustomerInput, GetEcommerceOrderInput, GetEcommerceOrderProductInput, GetListInput, GetTagInput, ListAccountContactsInput, ListAccountsInput, ListConnectionsInput, ListContactListMembershipsInput, ListContactTagsInput, ListContactsInput, ListDealNotesInput, ListDealsInput, ListEcommerceCustomersInput, ListEcommerceOrderProductsInput, ListEcommerceOrdersInput, ListListsInput, ListMetadata, ListProductsForEcommerceOrderInput, ListTagsInput, ListsPage, RemoveTagFromContactInput, SetContactListMembershipInput, SyncContactInput, TagDeletion, TagMetadata, TagsPage, UpdateAccountContactInput, UpdateAccountInput, UpdateConnectionInput, UpdateContactInput, UpdateDealInput, UpdateDealNoteInput, UpdateEcommerceCustomerInput, UpdateTagInput, UpsertEcommerceOrderInput

class Connection:

    __slots__ = ('_list_contacts', '_get_contact', '_list_accounts', '_get_account', '_list_tags', '_get_tag', '_list_lists', '_get_list', '_list_deal_notes', '_get_deal_note', '_list_account_contacts', '_get_account_contact', '_list_contact_list_memberships', '_list_contact_tags', '_list_connections', '_get_connection', '_list_deals', '_get_deal', '_list_ecommerce_customers', '_get_ecommerce_customer', '_list_ecommerce_orders', '_get_ecommerce_order', '_list_ecommerce_order_products', '_get_ecommerce_order_product', '_list_products_for_ecommerce_order', '_delete_account', '_delete_account_contact', '_delete_connection', '_delete_deal', '_delete_ecommerce_customer', '_delete_tag', '_update_account', '_update_account_contact', '_update_connection', '_update_contact', '_sync_contact', '_update_deal', '_update_deal_note', '_update_ecommerce_customer', '_update_tag', '_apply_tag_to_contact', '_remove_tag_from_contact', '_subscribe_contact_to_list', '_unsubscribe_contact_from_list', '_create_account', '_create_account_contact', '_create_connection', '_create_deal', '_create_deal_note', '_create_ecommerce_customer', '_create_tag', '_upsert_ecommerce_order', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_contacts: Query[ListContactsInput, ContactsPage],
        get_contact: Query[GetContactInput, ContactMetadata],
        list_accounts: Query[ListAccountsInput, AccountsPage],
        get_account: Query[GetAccountInput, AccountMetadata],
        list_tags: Query[ListTagsInput, TagsPage],
        get_tag: Query[GetTagInput, TagMetadata],
        list_lists: Query[ListListsInput, ListsPage],
        get_list: Query[GetListInput, ListMetadata],
        list_deal_notes: Query[ListDealNotesInput, DealNotesPage],
        get_deal_note: Query[GetDealNoteInput, DealNoteMetadata],
        list_account_contacts: Query[ListAccountContactsInput, AccountContactsPage],
        get_account_contact: Query[GetAccountContactInput, AccountContactAssociation],
        list_contact_list_memberships: Query[ListContactListMembershipsInput, ContactListMembershipsPage],
        list_contact_tags: Query[ListContactTagsInput, ContactTagAssociations],
        list_connections: Query[ListConnectionsInput, ConnectionsPage],
        get_connection: Query[GetConnectionInput, ConnectionMetadata],
        list_deals: Query[ListDealsInput, DealsPage],
        get_deal: Query[GetDealInput, DealMetadata],
        list_ecommerce_customers: Query[ListEcommerceCustomersInput, EcommerceCustomersPage],
        get_ecommerce_customer: Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata],
        list_ecommerce_orders: Query[ListEcommerceOrdersInput, EcommerceOrdersPage],
        get_ecommerce_order: Query[GetEcommerceOrderInput, EcommerceOrderMetadata],
        list_ecommerce_order_products: Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage],
        get_ecommerce_order_product: Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata],
        list_products_for_ecommerce_order: Query[ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage],
        delete_account: Mutation[DeleteAccountInput, AccountDeletion],
        delete_account_contact: Mutation[DeleteAccountContactInput, AccountContactDeletion],
        delete_connection: Mutation[DeleteConnectionInput, ConnectionDeletion],
        delete_deal: Mutation[DeleteDealInput, DealDeletion],
        delete_ecommerce_customer: Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion],
        delete_tag: Mutation[DeleteTagInput, TagDeletion],
        update_account: Mutation[UpdateAccountInput, AccountMetadata],
        update_account_contact: Mutation[UpdateAccountContactInput, AccountContactAssociation],
        update_connection: Mutation[UpdateConnectionInput, ConnectionMetadata],
        update_contact: Mutation[UpdateContactInput, ContactMetadata],
        sync_contact: Mutation[SyncContactInput, ContactMetadata],
        update_deal: Mutation[UpdateDealInput, DealMetadata],
        update_deal_note: Mutation[UpdateDealNoteInput, DealNoteMetadata],
        update_ecommerce_customer: Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata],
        update_tag: Mutation[UpdateTagInput, TagMetadata],
        apply_tag_to_contact: Mutation[ApplyTagToContactInput, ContactTagAssociation],
        remove_tag_from_contact: Mutation[RemoveTagFromContactInput, ContactTagRemoval],
        subscribe_contact_to_list: Mutation[SetContactListMembershipInput, ContactListMembership],
        unsubscribe_contact_from_list: Mutation[SetContactListMembershipInput, ContactListMembership],
        create_account: Mutation[CreateAccountInput, AccountMetadata],
        create_account_contact: Mutation[CreateAccountContactInput, AccountContactAssociation],
        create_connection: Mutation[CreateConnectionInput, ConnectionMetadata],
        create_deal: Mutation[CreateDealInput, DealMetadata],
        create_deal_note: Mutation[CreateDealNoteInput, DealNoteMetadata],
        create_ecommerce_customer: Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata],
        create_tag: Mutation[CreateTagInput, TagMetadata],
        upsert_ecommerce_order: Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_contacts is None or get_contact is None or list_accounts is None or get_account is None or list_tags is None or get_tag is None or list_lists is None or get_list is None or list_deal_notes is None or get_deal_note is None or list_account_contacts is None or get_account_contact is None or list_contact_list_memberships is None or list_contact_tags is None or list_connections is None or get_connection is None or list_deals is None or get_deal is None or list_ecommerce_customers is None or get_ecommerce_customer is None or list_ecommerce_orders is None or get_ecommerce_order is None or list_ecommerce_order_products is None or get_ecommerce_order_product is None or list_products_for_ecommerce_order is None or delete_account is None or delete_account_contact is None or delete_connection is None or delete_deal is None or delete_ecommerce_customer is None or delete_tag is None or update_account is None or update_account_contact is None or update_connection is None or update_contact is None or sync_contact is None or update_deal is None or update_deal_note is None or update_ecommerce_customer is None or update_tag is None or apply_tag_to_contact is None or remove_tag_from_contact is None or subscribe_contact_to_list is None or unsubscribe_contact_from_list is None or create_account is None or create_account_contact is None or create_connection is None or create_deal is None or create_deal_note is None or create_ecommerce_customer is None or create_tag is None or upsert_ecommerce_order is None:
            raise ValueError("ActiveCampaign connection provider and operations are required")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_account.definition().operation != GET_ACCOUNT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_tags.definition().operation != LIST_TAGS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_tag.definition().operation != GET_TAG_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_lists.definition().operation != LIST_LISTS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_list.definition().operation != GET_LIST_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_deal_notes.definition().operation != LIST_DEAL_NOTES_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_deal_note.definition().operation != GET_DEAL_NOTE_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_account_contacts.definition().operation != LIST_ACCOUNT_CONTACTS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_account_contact.definition().operation != GET_ACCOUNT_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_contact_list_memberships.definition().operation != LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_contact_tags.definition().operation != LIST_CONTACT_TAGS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_connections.definition().operation != LIST_CONNECTIONS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_connection.definition().operation != GET_CONNECTION_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_deals.definition().operation != LIST_DEALS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_deal.definition().operation != GET_DEAL_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_ecommerce_customers.definition().operation != LIST_ECOMMERCE_CUSTOMERS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_ecommerce_customer.definition().operation != GET_ECOMMERCE_CUSTOMER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_ecommerce_orders.definition().operation != LIST_ECOMMERCE_ORDERS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_ecommerce_order.definition().operation != GET_ECOMMERCE_ORDER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_ecommerce_order_products.definition().operation != LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if get_ecommerce_order_product.definition().operation != GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if list_products_for_ecommerce_order.definition().operation != LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if delete_account.definition().operation != DELETE_ACCOUNT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if delete_account_contact.definition().operation != DELETE_ACCOUNT_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if delete_connection.definition().operation != DELETE_CONNECTION_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if delete_deal.definition().operation != DELETE_DEAL_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if delete_ecommerce_customer.definition().operation != DELETE_ECOMMERCE_CUSTOMER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if delete_tag.definition().operation != DELETE_TAG_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_account.definition().operation != UPDATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_account_contact.definition().operation != UPDATE_ACCOUNT_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_connection.definition().operation != UPDATE_CONNECTION_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if sync_contact.definition().operation != SYNC_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_deal.definition().operation != UPDATE_DEAL_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_deal_note.definition().operation != UPDATE_DEAL_NOTE_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_ecommerce_customer.definition().operation != UPDATE_ECOMMERCE_CUSTOMER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if update_tag.definition().operation != UPDATE_TAG_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if apply_tag_to_contact.definition().operation != APPLY_TAG_TO_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if remove_tag_from_contact.definition().operation != REMOVE_TAG_FROM_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if subscribe_contact_to_list.definition().operation != SUBSCRIBE_CONTACT_TO_LIST_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if unsubscribe_contact_from_list.definition().operation != UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_account.definition().operation != CREATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_account_contact.definition().operation != CREATE_ACCOUNT_CONTACT_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_connection.definition().operation != CREATE_CONNECTION_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_deal.definition().operation != CREATE_DEAL_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_deal_note.definition().operation != CREATE_DEAL_NOTE_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_ecommerce_customer.definition().operation != CREATE_ECOMMERCE_CUSTOMER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if create_tag.definition().operation != CREATE_TAG_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        if upsert_ecommerce_order.definition().operation != UPSERT_ECOMMERCE_ORDER_DEFINITION.operation:
            raise ValueError("ActiveCampaign connection operation identity differs")
        self.reference = reference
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
        self._list_account_contacts = list_account_contacts
        self._get_account_contact = get_account_contact
        self._list_contact_list_memberships = list_contact_list_memberships
        self._list_contact_tags = list_contact_tags
        self._list_connections = list_connections
        self._get_connection = get_connection
        self._list_deals = list_deals
        self._get_deal = get_deal
        self._list_ecommerce_customers = list_ecommerce_customers
        self._get_ecommerce_customer = get_ecommerce_customer
        self._list_ecommerce_orders = list_ecommerce_orders
        self._get_ecommerce_order = get_ecommerce_order
        self._list_ecommerce_order_products = list_ecommerce_order_products
        self._get_ecommerce_order_product = get_ecommerce_order_product
        self._list_products_for_ecommerce_order = list_products_for_ecommerce_order
        self._delete_account = delete_account
        self._delete_account_contact = delete_account_contact
        self._delete_connection = delete_connection
        self._delete_deal = delete_deal
        self._delete_ecommerce_customer = delete_ecommerce_customer
        self._delete_tag = delete_tag
        self._update_account = update_account
        self._update_account_contact = update_account_contact
        self._update_connection = update_connection
        self._update_contact = update_contact
        self._sync_contact = sync_contact
        self._update_deal = update_deal
        self._update_deal_note = update_deal_note
        self._update_ecommerce_customer = update_ecommerce_customer
        self._update_tag = update_tag
        self._apply_tag_to_contact = apply_tag_to_contact
        self._remove_tag_from_contact = remove_tag_from_contact
        self._subscribe_contact_to_list = subscribe_contact_to_list
        self._unsubscribe_contact_from_list = unsubscribe_contact_from_list
        self._create_account = create_account
        self._create_account_contact = create_account_contact
        self._create_connection = create_connection
        self._create_deal = create_deal
        self._create_deal_note = create_deal_note
        self._create_ecommerce_customer = create_ecommerce_customer
        self._create_tag = create_tag
        self._upsert_ecommerce_order = upsert_ecommerce_order
        self._client = client

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        return self._get_contact

    def list_accounts(self) -> Query[ListAccountsInput, AccountsPage]:
        return self._list_accounts

    def get_account(self) -> Query[GetAccountInput, AccountMetadata]:
        return self._get_account

    def list_tags(self) -> Query[ListTagsInput, TagsPage]:
        return self._list_tags

    def get_tag(self) -> Query[GetTagInput, TagMetadata]:
        return self._get_tag

    def list_lists(self) -> Query[ListListsInput, ListsPage]:
        return self._list_lists

    def get_list(self) -> Query[GetListInput, ListMetadata]:
        return self._get_list

    def list_deal_notes(self) -> Query[ListDealNotesInput, DealNotesPage]:
        return self._list_deal_notes

    def get_deal_note(self) -> Query[GetDealNoteInput, DealNoteMetadata]:
        return self._get_deal_note

    def list_account_contacts(self) -> Query[ListAccountContactsInput, AccountContactsPage]:
        return self._list_account_contacts

    def get_account_contact(self) -> Query[GetAccountContactInput, AccountContactAssociation]:
        return self._get_account_contact

    def list_contact_list_memberships(self) -> Query[ListContactListMembershipsInput, ContactListMembershipsPage]:
        return self._list_contact_list_memberships

    def list_contact_tags(self) -> Query[ListContactTagsInput, ContactTagAssociations]:
        return self._list_contact_tags

    def list_connections(self) -> Query[ListConnectionsInput, ConnectionsPage]:
        return self._list_connections

    def get_connection(self) -> Query[GetConnectionInput, ConnectionMetadata]:
        return self._get_connection

    def list_deals(self) -> Query[ListDealsInput, DealsPage]:
        return self._list_deals

    def get_deal(self) -> Query[GetDealInput, DealMetadata]:
        return self._get_deal

    def list_ecommerce_customers(self) -> Query[ListEcommerceCustomersInput, EcommerceCustomersPage]:
        return self._list_ecommerce_customers

    def get_ecommerce_customer(self) -> Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata]:
        return self._get_ecommerce_customer

    def list_ecommerce_orders(self) -> Query[ListEcommerceOrdersInput, EcommerceOrdersPage]:
        return self._list_ecommerce_orders

    def get_ecommerce_order(self) -> Query[GetEcommerceOrderInput, EcommerceOrderMetadata]:
        return self._get_ecommerce_order

    def list_ecommerce_order_products(self) -> Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage]:
        return self._list_ecommerce_order_products

    def get_ecommerce_order_product(self) -> Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata]:
        return self._get_ecommerce_order_product

    def list_products_for_ecommerce_order(self) -> Query[ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage]:
        return self._list_products_for_ecommerce_order

    def delete_account(self) -> Mutation[DeleteAccountInput, AccountDeletion]:
        return self._delete_account

    def delete_account_contact(self) -> Mutation[DeleteAccountContactInput, AccountContactDeletion]:
        return self._delete_account_contact

    def delete_connection(self) -> Mutation[DeleteConnectionInput, ConnectionDeletion]:
        return self._delete_connection

    def delete_deal(self) -> Mutation[DeleteDealInput, DealDeletion]:
        return self._delete_deal

    def delete_ecommerce_customer(self) -> Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion]:
        return self._delete_ecommerce_customer

    def delete_tag(self) -> Mutation[DeleteTagInput, TagDeletion]:
        return self._delete_tag

    def update_account(self) -> Mutation[UpdateAccountInput, AccountMetadata]:
        return self._update_account

    def update_account_contact(self) -> Mutation[UpdateAccountContactInput, AccountContactAssociation]:
        return self._update_account_contact

    def update_connection(self) -> Mutation[UpdateConnectionInput, ConnectionMetadata]:
        return self._update_connection

    def update_contact(self) -> Mutation[UpdateContactInput, ContactMetadata]:
        return self._update_contact

    def sync_contact(self) -> Mutation[SyncContactInput, ContactMetadata]:
        return self._sync_contact

    def update_deal(self) -> Mutation[UpdateDealInput, DealMetadata]:
        return self._update_deal

    def update_deal_note(self) -> Mutation[UpdateDealNoteInput, DealNoteMetadata]:
        return self._update_deal_note

    def update_ecommerce_customer(self) -> Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata]:
        return self._update_ecommerce_customer

    def update_tag(self) -> Mutation[UpdateTagInput, TagMetadata]:
        return self._update_tag

    def apply_tag_to_contact(self) -> Mutation[ApplyTagToContactInput, ContactTagAssociation]:
        return self._apply_tag_to_contact

    def remove_tag_from_contact(self) -> Mutation[RemoveTagFromContactInput, ContactTagRemoval]:
        return self._remove_tag_from_contact

    def subscribe_contact_to_list(self) -> Mutation[SetContactListMembershipInput, ContactListMembership]:
        return self._subscribe_contact_to_list

    def unsubscribe_contact_from_list(self) -> Mutation[SetContactListMembershipInput, ContactListMembership]:
        return self._unsubscribe_contact_from_list

    def create_account(self) -> Mutation[CreateAccountInput, AccountMetadata]:
        return self._create_account

    def create_account_contact(self) -> Mutation[CreateAccountContactInput, AccountContactAssociation]:
        return self._create_account_contact

    def create_connection(self) -> Mutation[CreateConnectionInput, ConnectionMetadata]:
        return self._create_connection

    def create_deal(self) -> Mutation[CreateDealInput, DealMetadata]:
        return self._create_deal

    def create_deal_note(self) -> Mutation[CreateDealNoteInput, DealNoteMetadata]:
        return self._create_deal_note

    def create_ecommerce_customer(self) -> Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata]:
        return self._create_ecommerce_customer

    def create_tag(self) -> Mutation[CreateTagInput, TagMetadata]:
        return self._create_tag

    def upsert_ecommerce_order(self) -> Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata]:
        return self._upsert_ecommerce_order

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "activecampaign.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("ActiveCampaign connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.activecampaign.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("ActiveCampaign client is required")
    return Connection(reference, client.list_contacts(), client.get_contact(), client.list_accounts(), client.get_account(), client.list_tags(), client.get_tag(), client.list_lists(), client.get_list(), client.list_deal_notes(), client.get_deal_note(), client.list_account_contacts(), client.get_account_contact(), client.list_contact_list_memberships(), client.list_contact_tags(), client.list_connections(), client.get_connection(), client.list_deals(), client.get_deal(), client.list_ecommerce_customers(), client.get_ecommerce_customer(), client.list_ecommerce_orders(), client.get_ecommerce_order(), client.list_ecommerce_order_products(), client.get_ecommerce_order_product(), client.list_products_for_ecommerce_order(), client.delete_account(), client.delete_account_contact(), client.delete_connection(), client.delete_deal(), client.delete_ecommerce_customer(), client.delete_tag(), client.update_account(), client.update_account_contact(), client.update_connection(), client.update_contact(), client.sync_contact(), client.update_deal(), client.update_deal_note(), client.update_ecommerce_customer(), client.update_tag(), client.apply_tag_to_contact(), client.remove_tag_from_contact(), client.subscribe_contact_to_list(), client.unsubscribe_contact_from_list(), client.create_account(), client.create_account_contact(), client.create_connection(), client.create_deal(), client.create_deal_note(), client.create_ecommerce_customer(), client.create_tag(), client.upsert_ecommerce_order(), client)

setattr(new_connection, '__module__', 'dex_connectors.activecampaign.connection')


def new_connection_with_operations(
    list_contacts: Query[ListContactsInput, ContactsPage],
    get_contact: Query[GetContactInput, ContactMetadata],
    list_accounts: Query[ListAccountsInput, AccountsPage],
    get_account: Query[GetAccountInput, AccountMetadata],
    list_tags: Query[ListTagsInput, TagsPage],
    get_tag: Query[GetTagInput, TagMetadata],
    list_lists: Query[ListListsInput, ListsPage],
    get_list: Query[GetListInput, ListMetadata],
    list_deal_notes: Query[ListDealNotesInput, DealNotesPage],
    get_deal_note: Query[GetDealNoteInput, DealNoteMetadata],
    list_account_contacts: Query[ListAccountContactsInput, AccountContactsPage],
    get_account_contact: Query[GetAccountContactInput, AccountContactAssociation],
    list_contact_list_memberships: Query[ListContactListMembershipsInput, ContactListMembershipsPage],
    list_contact_tags: Query[ListContactTagsInput, ContactTagAssociations],
    list_connections: Query[ListConnectionsInput, ConnectionsPage],
    get_connection: Query[GetConnectionInput, ConnectionMetadata],
    list_deals: Query[ListDealsInput, DealsPage],
    get_deal: Query[GetDealInput, DealMetadata],
    list_ecommerce_customers: Query[ListEcommerceCustomersInput, EcommerceCustomersPage],
    get_ecommerce_customer: Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata],
    list_ecommerce_orders: Query[ListEcommerceOrdersInput, EcommerceOrdersPage],
    get_ecommerce_order: Query[GetEcommerceOrderInput, EcommerceOrderMetadata],
    list_ecommerce_order_products: Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage],
    get_ecommerce_order_product: Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata],
    list_products_for_ecommerce_order: Query[ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage],
    delete_account: Mutation[DeleteAccountInput, AccountDeletion],
    delete_account_contact: Mutation[DeleteAccountContactInput, AccountContactDeletion],
    delete_connection: Mutation[DeleteConnectionInput, ConnectionDeletion],
    delete_deal: Mutation[DeleteDealInput, DealDeletion],
    delete_ecommerce_customer: Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion],
    delete_tag: Mutation[DeleteTagInput, TagDeletion],
    update_account: Mutation[UpdateAccountInput, AccountMetadata],
    update_account_contact: Mutation[UpdateAccountContactInput, AccountContactAssociation],
    update_connection: Mutation[UpdateConnectionInput, ConnectionMetadata],
    update_contact: Mutation[UpdateContactInput, ContactMetadata],
    sync_contact: Mutation[SyncContactInput, ContactMetadata],
    update_deal: Mutation[UpdateDealInput, DealMetadata],
    update_deal_note: Mutation[UpdateDealNoteInput, DealNoteMetadata],
    update_ecommerce_customer: Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata],
    update_tag: Mutation[UpdateTagInput, TagMetadata],
    apply_tag_to_contact: Mutation[ApplyTagToContactInput, ContactTagAssociation],
    remove_tag_from_contact: Mutation[RemoveTagFromContactInput, ContactTagRemoval],
    subscribe_contact_to_list: Mutation[SetContactListMembershipInput, ContactListMembership],
    unsubscribe_contact_from_list: Mutation[SetContactListMembershipInput, ContactListMembership],
    create_account: Mutation[CreateAccountInput, AccountMetadata],
    create_account_contact: Mutation[CreateAccountContactInput, AccountContactAssociation],
    create_connection: Mutation[CreateConnectionInput, ConnectionMetadata],
    create_deal: Mutation[CreateDealInput, DealMetadata],
    create_deal_note: Mutation[CreateDealNoteInput, DealNoteMetadata],
    create_ecommerce_customer: Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata],
    create_tag: Mutation[CreateTagInput, TagMetadata],
    upsert_ecommerce_order: Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_contacts, get_contact, list_accounts, get_account, list_tags, get_tag, list_lists, get_list, list_deal_notes, get_deal_note, list_account_contacts, get_account_contact, list_contact_list_memberships, list_contact_tags, list_connections, get_connection, list_deals, get_deal, list_ecommerce_customers, get_ecommerce_customer, list_ecommerce_orders, get_ecommerce_order, list_ecommerce_order_products, get_ecommerce_order_product, list_products_for_ecommerce_order, delete_account, delete_account_contact, delete_connection, delete_deal, delete_ecommerce_customer, delete_tag, update_account, update_account_contact, update_connection, update_contact, sync_contact, update_deal, update_deal_note, update_ecommerce_customer, update_tag, apply_tag_to_contact, remove_tag_from_contact, subscribe_contact_to_list, unsubscribe_contact_from_list, create_account, create_account_contact, create_connection, create_deal, create_deal_note, create_ecommerce_customer, create_tag, upsert_ecommerce_order)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.activecampaign.connection')


class CredentialMaterialError(ValueError):
    "Stored ActiveCampaign credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("ActiveCampaign stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("ActiveCampaign stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("ActiveCampaign credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("ActiveCampaign credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("ActiveCampaign connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("ActiveCampaign project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("ActiveCampaign project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.activecampaign.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("ActiveCampaign configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("ActiveCampaign configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("ActiveCampaign configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("ActiveCampaign configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("ActiveCampaign configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
