# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "activecampaign"
PROVIDER = "activecampaign"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
GET_ACCOUNT_OPERATION_ID = "getAccount"
LIST_TAGS_OPERATION_ID = "listTags"
GET_TAG_OPERATION_ID = "getTag"
LIST_LISTS_OPERATION_ID = "listLists"
GET_LIST_OPERATION_ID = "getList"
LIST_DEAL_NOTES_OPERATION_ID = "listDealNotes"
GET_DEAL_NOTE_OPERATION_ID = "getDealNote"
LIST_ACCOUNT_CONTACTS_OPERATION_ID = "listAccountContacts"
GET_ACCOUNT_CONTACT_OPERATION_ID = "getAccountContact"
LIST_CONTACT_LIST_MEMBERSHIPS_OPERATION_ID = "listContactListMemberships"
LIST_CONTACT_TAGS_OPERATION_ID = "listContactTags"
LIST_CONNECTIONS_OPERATION_ID = "listConnections"
GET_CONNECTION_OPERATION_ID = "getConnection"
LIST_DEALS_OPERATION_ID = "listDeals"
GET_DEAL_OPERATION_ID = "getDeal"
LIST_ECOMMERCE_CUSTOMERS_OPERATION_ID = "listEcommerceCustomers"
GET_ECOMMERCE_CUSTOMER_OPERATION_ID = "getEcommerceCustomer"
LIST_ECOMMERCE_ORDERS_OPERATION_ID = "listEcommerceOrders"
GET_ECOMMERCE_ORDER_OPERATION_ID = "getEcommerceOrder"
LIST_ECOMMERCE_ORDER_PRODUCTS_OPERATION_ID = "listEcommerceOrderProducts"
GET_ECOMMERCE_ORDER_PRODUCT_OPERATION_ID = "getEcommerceOrderProduct"
LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_OPERATION_ID = "listProductsForEcommerceOrder"
DELETE_ACCOUNT_OPERATION_ID = "deleteAccount"
DELETE_ACCOUNT_CONTACT_OPERATION_ID = "deleteAccountContact"
DELETE_CONNECTION_OPERATION_ID = "deleteConnection"
DELETE_DEAL_OPERATION_ID = "deleteDeal"
DELETE_ECOMMERCE_CUSTOMER_OPERATION_ID = "deleteEcommerceCustomer"
DELETE_TAG_OPERATION_ID = "deleteTag"
UPDATE_ACCOUNT_OPERATION_ID = "updateAccount"
UPDATE_ACCOUNT_CONTACT_OPERATION_ID = "updateAccountContact"
UPDATE_CONNECTION_OPERATION_ID = "updateConnection"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
SYNC_CONTACT_OPERATION_ID = "syncContact"
UPDATE_DEAL_OPERATION_ID = "updateDeal"
UPDATE_DEAL_NOTE_OPERATION_ID = "updateDealNote"
UPDATE_ECOMMERCE_CUSTOMER_OPERATION_ID = "updateEcommerceCustomer"
UPDATE_TAG_OPERATION_ID = "updateTag"
APPLY_TAG_TO_CONTACT_OPERATION_ID = "applyTagToContact"
REMOVE_TAG_FROM_CONTACT_OPERATION_ID = "removeTagFromContact"
SUBSCRIBE_CONTACT_TO_LIST_OPERATION_ID = "subscribeContactToList"
UNSUBSCRIBE_CONTACT_FROM_LIST_OPERATION_ID = "unsubscribeContactFromList"
CREATE_ACCOUNT_OPERATION_ID = "createAccount"
CREATE_ACCOUNT_CONTACT_OPERATION_ID = "createAccountContact"
CREATE_CONNECTION_OPERATION_ID = "createConnection"
CREATE_DEAL_OPERATION_ID = "createDeal"
CREATE_DEAL_NOTE_OPERATION_ID = "createDealNote"
CREATE_ECOMMERCE_CUSTOMER_OPERATION_ID = "createEcommerceCustomer"
CREATE_TAG_OPERATION_ID = "createTag"
UPSERT_ECOMMERCE_ORDER_OPERATION_ID = "upsertEcommerceOrder"
APPLIED = "applied"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
SUBSCRIBED = "subscribed"
SYNCED = "synced"
UNCERTAIN = "uncertain"
UNSUBSCRIBED = "unsubscribed"
UPDATED = "updated"
UPSERTED = "upserted"

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign returned the selected contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign returned contact metadata.", False),
        BranchDefinition(NOT_FOUND, "No contact with this ID is visible to the API user.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the account operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ACCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the account operation.", False),
        BranchDefinition(NOT_FOUND, "No account exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TAGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TAGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the tag operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TAG_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TAG_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the tag operation.", False),
        BranchDefinition(NOT_FOUND, "The tag ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign returned the selected list page.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign returned list metadata.", False),
        BranchDefinition(NOT_FOUND, "No list with this ID is visible to the API user.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DEAL_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DEAL_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the note operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DEAL_NOTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DEAL_NOTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the note operation.", False),
        BranchDefinition(NOT_FOUND, "The deal or note does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACCOUNT_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNT_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the contact-account link operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ACCOUNT_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNT_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the contact-account link operation.", False),
        BranchDefinition(NOT_FOUND, "No link exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_LIST_MEMBERSHIPS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the list-membership operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_TAGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_TAGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the contact-tag operation.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONNECTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONNECTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the ecommerce connection operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONNECTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONNECTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the ecommerce connection operation.", False),
        BranchDefinition(NOT_FOUND, "No connection exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DEALS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DEALS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the deal operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DEAL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DEAL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the deal operation.", False),
        BranchDefinition(NOT_FOUND, "The deal ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ECOMMERCE_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ECOMMERCE_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign completed the ecommerce customer operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ECOMMERCE_CUSTOMER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ECOMMERCE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign completed the ecommerce customer operation.", False),
        BranchDefinition(NOT_FOUND, "No customer exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ECOMMERCE_ORDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ECOMMERCE_ORDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign returned the selected ecommerce data.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ECOMMERCE_ORDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ECOMMERCE_ORDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign returned the selected ecommerce data.", False),
        BranchDefinition(NOT_FOUND, "No matching order or product exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ECOMMERCE_ORDER_PRODUCTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign returned the selected ecommerce data.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ECOMMERCE_ORDER_PRODUCT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ActiveCampaign returned the selected ecommerce data.", False),
        BranchDefinition(NOT_FOUND, "No matching order or product exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ActiveCampaign returned the selected ecommerce data.", False),
        BranchDefinition(NOT_FOUND, "No matching order or product exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "ActiveCampaign completed the account operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ACCOUNT_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ACCOUNT_CONTACT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "ActiveCampaign completed the contact-account link operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONNECTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONNECTION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "ActiveCampaign completed the ecommerce connection operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DEAL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DEAL_OPERATION_ID),
    (
        BranchDefinition(DELETED, "ActiveCampaign deleted the deal.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ECOMMERCE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ECOMMERCE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "ActiveCampaign completed the ecommerce customer operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TAG_OPERATION_ID),
    (
        BranchDefinition(DELETED, "ActiveCampaign deleted the tag definition.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign completed the account operation.", False),
        BranchDefinition(NOT_FOUND, "No account exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ACCOUNT_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ACCOUNT_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign completed the contact-account link operation.", False),
        BranchDefinition(NOT_FOUND, "No link exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CONNECTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONNECTION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign completed the ecommerce connection operation.", False),
        BranchDefinition(NOT_FOUND, "No connection exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign updated the contact.", False),
        BranchDefinition(NOT_FOUND, "No contact with this ID exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SYNC_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SYNC_CONTACT_OPERATION_ID),
    (
        BranchDefinition(SYNCED, "ActiveCampaign created or updated the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the contact.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_DEAL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DEAL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign updated the deal.", False),
        BranchDefinition(NOT_FOUND, "The deal ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_DEAL_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DEAL_NOTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign completed the note operation.", False),
        BranchDefinition(NOT_FOUND, "The deal or note does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ECOMMERCE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ECOMMERCE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign completed the ecommerce customer operation.", False),
        BranchDefinition(NOT_FOUND, "No customer exists at the selected ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TAG_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ActiveCampaign updated the tag definition.", False),
        BranchDefinition(NOT_FOUND, "The tag ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

APPLY_TAG_TO_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, APPLY_TAG_TO_CONTACT_OPERATION_ID),
    (
        BranchDefinition(APPLIED, "ActiveCampaign completed the contact-tag operation.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_TAG_FROM_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_TAG_FROM_CONTACT_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "ActiveCampaign completed the contact-tag operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "ActiveCampaign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SUBSCRIBE_CONTACT_TO_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SUBSCRIBE_CONTACT_TO_LIST_OPERATION_ID),
    (
        BranchDefinition(SUBSCRIBED, "ActiveCampaign completed the list-membership operation.", False),
        BranchDefinition(UNCERTAIN, "A bounded subscription change could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSUBSCRIBE_CONTACT_FROM_LIST_OPERATION_ID),
    (
        BranchDefinition(UNSUBSCRIBED, "ActiveCampaign completed the list-membership operation.", False),
        BranchDefinition(UNCERTAIN, "A bounded subscription change could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the account operation.", False),
        BranchDefinition(UNCERTAIN, "Bounded account creation could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_ACCOUNT_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACCOUNT_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the contact-account link operation.", False),
        BranchDefinition(UNCERTAIN, "Bounded link creation could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_CONNECTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONNECTION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the ecommerce connection operation.", False),
        BranchDefinition(UNCERTAIN, "Bounded connection creation could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_DEAL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DEAL_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the deal operation.", False),
        BranchDefinition(UNCERTAIN, "A bounded deal create could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retained for existing Flow wiring. A malformed write confirmation follows the bounded retry policy.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_DEAL_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DEAL_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the note operation.", False),
        BranchDefinition(UNCERTAIN, "A bounded note create could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retained for existing Flow wiring. A malformed write confirmation follows the bounded retry policy.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_ECOMMERCE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ECOMMERCE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the ecommerce customer operation.", False),
        BranchDefinition(UNCERTAIN, "Bounded customer creation could not be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TAG_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ActiveCampaign completed the tag operation.", False),
        BranchDefinition(UNCERTAIN, "A prior tag create may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retained for existing Flow wiring. A malformed write confirmation follows the bounded retry policy.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPSERT_ECOMMERCE_ORDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_ECOMMERCE_ORDER_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "ActiveCampaign accepted the keyed order upsert.", False),
        BranchDefinition(PROVIDER_REJECTED, "ActiveCampaign conclusively rejected the order.", True),
        BranchDefinition(DEFECT, "Local order input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
