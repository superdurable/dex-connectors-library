# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Account, AccountDeletion, Accounts, Contact, CreateAccountInput, DeleteAccountInput, FindContactInput, GetAccountInput, ListAccountsInput, UpdateAccountInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_ACCOUNT_DEFINITION, DEFECT, DELETED, DELETE_ACCOUNT_DEFINITION, FIND_CONTACT_DEFINITION, FOUND, GET_ACCOUNT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, MISSING, MULTIPLE_MATCHES, PROVIDER_REJECTED, UPDATED, UPDATE_ACCOUNT_DEFINITION

def find_contact_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(FOUND, value, failure)

setattr(find_contact_found, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_missing(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(MISSING, value, failure)

setattr(find_contact_missing, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_multiple_matches(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(MULTIPLE_MATCHES, value, failure)

setattr(find_contact_multiple_matches, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(find_contact_provider_rejected, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(find_contact_invalid_response, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(find_contact_defect, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(find_contact_retry, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def find_contact_found_default() -> Case[Contact]:
    return Case.branch_result(FOUND, Contact(contact_id='00000000-0000-0000-0000-000000000001', full_name='Ada Example', email_address='ada@example.com'))

setattr(find_contact_found_default, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def list_accounts_listed(value: Accounts, failure: Failure | None = None) -> Case[Accounts]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def list_accounts_provider_rejected(value: Accounts, failure: Failure | None = None) -> Case[Accounts]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def list_accounts_invalid_response(value: Accounts, failure: Failure | None = None) -> Case[Accounts]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def list_accounts_defect(value: Accounts, failure: Failure | None = None) -> Case[Accounts]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[Accounts]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def list_accounts_listed_default() -> Case[Accounts]:
    return Case.branch_result(LISTED, Accounts(accounts=(Account(account_id='00000000-0000-0000-0000-000000000001', name='Example'),)))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_found(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_missing(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_account_missing, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_provider_rejected(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_invalid_response(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_defect(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[Account]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def get_account_found_default() -> Case[Account]:
    return Case.branch_result(FOUND, Account(account_id='00000000-0000-0000-0000-000000000001', name='Example'))

setattr(get_account_found_default, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def create_account_created(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_account_created, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def create_account_provider_rejected(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_account_provider_rejected, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def create_account_invalid_response(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_account_invalid_response, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def create_account_defect(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_account_defect, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def create_account_retry(failure: Failure, after_seconds: float = 0) -> Case[Account]:
    return Case.retry(failure, after_seconds)

setattr(create_account_retry, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def create_account_created_default() -> Case[Account]:
    return Case.branch_result(CREATED, Account(account_id='00000000-0000-0000-0000-000000000001', name='Example'))

setattr(create_account_created_default, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def update_account_updated(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_account_updated, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def update_account_missing(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(MISSING, value, failure)

setattr(update_account_missing, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def update_account_provider_rejected(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_account_provider_rejected, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def update_account_defect(value: Account, failure: Failure | None = None) -> Case[Account]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_account_defect, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def update_account_retry(failure: Failure, after_seconds: float = 0) -> Case[Account]:
    return Case.retry(failure, after_seconds)

setattr(update_account_retry, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def update_account_updated_default() -> Case[Account]:
    return Case.branch_result(UPDATED, Account(account_id='00000000-0000-0000-0000-000000000001', name='Example'))

setattr(update_account_updated_default, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def delete_account_deleted(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_account_deleted, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def delete_account_provider_rejected(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_account_provider_rejected, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def delete_account_defect(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_account_defect, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def delete_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_account_retry, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

def delete_account_deleted_default() -> Case[AccountDeletion]:
    return Case.branch_result(DELETED, AccountDeletion(deleted=True))

setattr(delete_account_deleted_default, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")


class Mock:

    def __init__(self, connection_name: str = "microsoft-dynamics-365-sales") -> None:
        self.find_contact_script: Query[FindContactInput, Contact] = Query(FIND_CONTACT_DEFINITION)
        self.find_contact_script.default(find_contact_found_default())
        self.list_accounts_script: Query[ListAccountsInput, Accounts] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.get_account_script: Query[GetAccountInput, Account] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self.create_account_script: Mutation[CreateAccountInput, Account] = Mutation(CREATE_ACCOUNT_DEFINITION)
        self.create_account_script.default(create_account_created_default())
        self.update_account_script: Mutation[UpdateAccountInput, Account] = Mutation(UPDATE_ACCOUNT_DEFINITION)
        self.update_account_script.default(update_account_updated_default())
        self.delete_account_script: Mutation[DeleteAccountInput, AccountDeletion] = Mutation(DELETE_ACCOUNT_DEFINITION)
        self.delete_account_script.default(delete_account_deleted_default())
        self._connection = new_connection_with_operations(
            find_contact=self.find_contact_script,
            list_accounts=self.list_accounts_script,
            get_account=self.get_account_script,
            create_account=self.create_account_script,
            update_account=self.update_account_script,
            delete_account=self.delete_account_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.microsoft_dynamics_365_sales.dynamics365salesmock")

__all__ = [
    "Mock",
    "find_contact_found",
    "find_contact_missing",
    "find_contact_multiple_matches",
    "find_contact_provider_rejected",
    "find_contact_invalid_response",
    "find_contact_defect",
    "find_contact_retry",
    "find_contact_found_default",
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "get_account_found",
    "get_account_missing",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
    "create_account_created",
    "create_account_provider_rejected",
    "create_account_invalid_response",
    "create_account_defect",
    "create_account_retry",
    "create_account_created_default",
    "update_account_updated",
    "update_account_missing",
    "update_account_provider_rejected",
    "update_account_defect",
    "update_account_retry",
    "update_account_updated_default",
    "delete_account_deleted",
    "delete_account_provider_rejected",
    "delete_account_defect",
    "delete_account_retry",
    "delete_account_deleted_default",
]
