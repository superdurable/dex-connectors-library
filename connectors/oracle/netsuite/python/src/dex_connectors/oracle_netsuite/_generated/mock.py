# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateCustomerInput, CreateVendorInput, CustomerList, CustomerListItem, CustomerSummary, GetCustomerInput, GetVendorInput, ListCustomersInput, ListVendorsInput, UpdateCustomerInput, UpdateVendorInput, VendorList, VendorListItem, VendorSummary
from .definitions import CONNECTOR_ID, CREATED, CREATE_CUSTOMER_DEFINITION, CREATE_VENDOR_DEFINITION, DEFECT, DELETED, DELETE_CUSTOMER_DEFINITION, DELETE_VENDOR_DEFINITION, FOUND, GET_CUSTOMER_DEFINITION, GET_VENDOR_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOMERS_DEFINITION, LIST_VENDORS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_CUSTOMER_DEFINITION, UPDATE_VENDOR_DEFINITION

def list_customers_listed(value: CustomerList, failure: Failure | None = None) -> Case[CustomerList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customers_listed, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_customers_provider_rejected(value: CustomerList, failure: Failure | None = None) -> Case[CustomerList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customers_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_customers_invalid_response(value: CustomerList, failure: Failure | None = None) -> Case[CustomerList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customers_invalid_response, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_customers_defect(value: CustomerList, failure: Failure | None = None) -> Case[CustomerList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customers_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerList]:
    return Case.retry(failure, after_seconds)

setattr(list_customers_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_customers_listed_default() -> Case[CustomerList]:
    return Case.branch_result(LISTED, CustomerList(items=(CustomerListItem(id='107'),), total_results=1, has_more=False))

setattr(list_customers_listed_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_found(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_not_found(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_provider_rejected(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_invalid_response(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_defect(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_customer_found_default() -> Case[CustomerSummary]:
    return Case.branch_result(FOUND, CustomerSummary(id='107', entity_id='CUST107'))

setattr(get_customer_found_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_customer_created(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_customer_created, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_customer_uncertain(value: CustomerSummary, failure: Failure) -> Case[CustomerSummary]:
    return Case.uncertain(value, failure)

setattr(create_customer_uncertain, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_customer_provider_rejected(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_customer_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_customer_defect(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_customer_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_customer_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_customer_created_default() -> Case[CustomerSummary]:
    return Case.branch_result(CREATED, CustomerSummary(id='107', entity_id='CUST107'))

setattr(create_customer_created_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_customer_updated(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_customer_updated, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_customer_not_found(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_customer_not_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_customer_provider_rejected(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_customer_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_customer_defect(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_customer_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_customer_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_customer_updated_default() -> Case[CustomerSummary]:
    return Case.branch_result(UPDATED, CustomerSummary(id='107', entity_id='CUST107'))

setattr(update_customer_updated_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_customer_deleted(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_customer_deleted, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_customer_not_found(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_customer_not_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_customer_provider_rejected(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_customer_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_customer_defect(value: CustomerSummary, failure: Failure | None = None) -> Case[CustomerSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_customer_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerSummary]:
    return Case.retry(failure, after_seconds)

setattr(delete_customer_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_customer_deleted_default() -> Case[CustomerSummary]:
    return Case.branch_result(DELETED, CustomerSummary(id='107', entity_id='CUST107'))

setattr(delete_customer_deleted_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_vendors_listed(value: VendorList, failure: Failure | None = None) -> Case[VendorList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_vendors_listed, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_vendors_provider_rejected(value: VendorList, failure: Failure | None = None) -> Case[VendorList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_vendors_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_vendors_invalid_response(value: VendorList, failure: Failure | None = None) -> Case[VendorList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_vendors_invalid_response, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_vendors_defect(value: VendorList, failure: Failure | None = None) -> Case[VendorList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_vendors_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_vendors_retry(failure: Failure, after_seconds: float = 0) -> Case[VendorList]:
    return Case.retry(failure, after_seconds)

setattr(list_vendors_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def list_vendors_listed_default() -> Case[VendorList]:
    return Case.branch_result(LISTED, VendorList(items=(VendorListItem(id='107'),), total_results=1, has_more=False))

setattr(list_vendors_listed_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_found(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_vendor_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_not_found(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_vendor_not_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_provider_rejected(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_vendor_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_invalid_response(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_vendor_invalid_response, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_defect(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_vendor_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_retry(failure: Failure, after_seconds: float = 0) -> Case[VendorSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_vendor_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def get_vendor_found_default() -> Case[VendorSummary]:
    return Case.branch_result(FOUND, VendorSummary(id='107', entity_id='VEND107'))

setattr(get_vendor_found_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_vendor_created(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_vendor_created, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_vendor_uncertain(value: VendorSummary, failure: Failure) -> Case[VendorSummary]:
    return Case.uncertain(value, failure)

setattr(create_vendor_uncertain, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_vendor_provider_rejected(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_vendor_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_vendor_defect(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_vendor_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_vendor_retry(failure: Failure, after_seconds: float = 0) -> Case[VendorSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_vendor_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def create_vendor_created_default() -> Case[VendorSummary]:
    return Case.branch_result(CREATED, VendorSummary(id='107', entity_id='VEND107'))

setattr(create_vendor_created_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_vendor_updated(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_vendor_updated, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_vendor_not_found(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_vendor_not_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_vendor_provider_rejected(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_vendor_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_vendor_defect(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_vendor_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_vendor_retry(failure: Failure, after_seconds: float = 0) -> Case[VendorSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_vendor_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def update_vendor_updated_default() -> Case[VendorSummary]:
    return Case.branch_result(UPDATED, VendorSummary(id='107', entity_id='VEND107'))

setattr(update_vendor_updated_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_vendor_deleted(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_vendor_deleted, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_vendor_not_found(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_vendor_not_found, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_vendor_provider_rejected(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_vendor_provider_rejected, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_vendor_defect(value: VendorSummary, failure: Failure | None = None) -> Case[VendorSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_vendor_defect, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_vendor_retry(failure: Failure, after_seconds: float = 0) -> Case[VendorSummary]:
    return Case.retry(failure, after_seconds)

setattr(delete_vendor_retry, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

def delete_vendor_deleted_default() -> Case[VendorSummary]:
    return Case.branch_result(DELETED, VendorSummary(id='107', entity_id='VEND107'))

setattr(delete_vendor_deleted_default, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")


class Mock:

    def __init__(self, connection_name: str = "oracle-netsuite") -> None:
        self.list_customers_script: Query[ListCustomersInput, CustomerList] = Query(LIST_CUSTOMERS_DEFINITION)
        self.list_customers_script.default(list_customers_listed_default())
        self.get_customer_script: Query[GetCustomerInput, CustomerSummary] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_found_default())
        self.create_customer_script: Mutation[CreateCustomerInput, CustomerSummary] = Mutation(CREATE_CUSTOMER_DEFINITION)
        self.create_customer_script.default(create_customer_created_default())
        self.update_customer_script: Mutation[UpdateCustomerInput, CustomerSummary] = Mutation(UPDATE_CUSTOMER_DEFINITION)
        self.update_customer_script.default(update_customer_updated_default())
        self.delete_customer_script: Mutation[GetCustomerInput, CustomerSummary] = Mutation(DELETE_CUSTOMER_DEFINITION)
        self.delete_customer_script.default(delete_customer_deleted_default())
        self.list_vendors_script: Query[ListVendorsInput, VendorList] = Query(LIST_VENDORS_DEFINITION)
        self.list_vendors_script.default(list_vendors_listed_default())
        self.get_vendor_script: Query[GetVendorInput, VendorSummary] = Query(GET_VENDOR_DEFINITION)
        self.get_vendor_script.default(get_vendor_found_default())
        self.create_vendor_script: Mutation[CreateVendorInput, VendorSummary] = Mutation(CREATE_VENDOR_DEFINITION)
        self.create_vendor_script.default(create_vendor_created_default())
        self.update_vendor_script: Mutation[UpdateVendorInput, VendorSummary] = Mutation(UPDATE_VENDOR_DEFINITION)
        self.update_vendor_script.default(update_vendor_updated_default())
        self.delete_vendor_script: Mutation[GetVendorInput, VendorSummary] = Mutation(DELETE_VENDOR_DEFINITION)
        self.delete_vendor_script.default(delete_vendor_deleted_default())
        self._connection = new_connection_with_operations(
            list_customers=self.list_customers_script,
            get_customer=self.get_customer_script,
            create_customer=self.create_customer_script,
            update_customer=self.update_customer_script,
            delete_customer=self.delete_customer_script,
            list_vendors=self.list_vendors_script,
            get_vendor=self.get_vendor_script,
            create_vendor=self.create_vendor_script,
            update_vendor=self.update_vendor_script,
            delete_vendor=self.delete_vendor_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.oracle_netsuite.oraclenetsuitemock")

__all__ = [
    "Mock",
    "list_customers_listed",
    "list_customers_provider_rejected",
    "list_customers_invalid_response",
    "list_customers_defect",
    "list_customers_retry",
    "list_customers_listed_default",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_found_default",
    "create_customer_created",
    "create_customer_uncertain",
    "create_customer_provider_rejected",
    "create_customer_defect",
    "create_customer_retry",
    "create_customer_created_default",
    "update_customer_updated",
    "update_customer_not_found",
    "update_customer_provider_rejected",
    "update_customer_defect",
    "update_customer_retry",
    "update_customer_updated_default",
    "delete_customer_deleted",
    "delete_customer_not_found",
    "delete_customer_provider_rejected",
    "delete_customer_defect",
    "delete_customer_retry",
    "delete_customer_deleted_default",
    "list_vendors_listed",
    "list_vendors_provider_rejected",
    "list_vendors_invalid_response",
    "list_vendors_defect",
    "list_vendors_retry",
    "list_vendors_listed_default",
    "get_vendor_found",
    "get_vendor_not_found",
    "get_vendor_provider_rejected",
    "get_vendor_invalid_response",
    "get_vendor_defect",
    "get_vendor_retry",
    "get_vendor_found_default",
    "create_vendor_created",
    "create_vendor_uncertain",
    "create_vendor_provider_rejected",
    "create_vendor_defect",
    "create_vendor_retry",
    "create_vendor_created_default",
    "update_vendor_updated",
    "update_vendor_not_found",
    "update_vendor_provider_rejected",
    "update_vendor_defect",
    "update_vendor_retry",
    "update_vendor_updated_default",
    "delete_vendor_deleted",
    "delete_vendor_not_found",
    "delete_vendor_provider_rejected",
    "delete_vendor_defect",
    "delete_vendor_retry",
    "delete_vendor_deleted_default",
]
