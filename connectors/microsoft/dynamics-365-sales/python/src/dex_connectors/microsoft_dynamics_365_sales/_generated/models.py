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


# FindContactInput selects one contact by its primary email address.
@dataclass(frozen=True, slots=True)
class FindContactInput:
    # EmailAddress is the contact's exact primary email address.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(FindContactInput, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# Contact is the stable identity and basic display information for one Dataverse contact.
@dataclass(frozen=True, slots=True)
class Contact:
    # ContactID is the Dataverse contact UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # FullName is the name shown in Dynamics 365 Sales.
    full_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'fullName'})
    # EmailAddress is the primary email returned by Dataverse.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(Contact, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# ListAccountsInput limits the number of accounts read.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    # Top is a result count from 1 to 100.
    top: int = 0


setattr(ListAccountsInput, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# Account is the stable ID and name of a Dynamics 365 Sales account.
@dataclass(frozen=True, slots=True)
class Account:
    # AccountID is the Dataverse account UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name is the account display name.
    name: str = ''


setattr(Account, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# Accounts contains one bounded account result set.
@dataclass(frozen=True, slots=True)
class Accounts:
    # Accounts are the returned account identities.
    accounts: tuple[Account, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


Accounts.__annotations__['accounts'] = tuple[Account, ...] | None
Accounts.__dataclass_fields__['accounts'].type = tuple[Account, ...] | None
setattr(Accounts, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# GetAccountInput identifies an account by UUID.
@dataclass(frozen=True, slots=True)
class GetAccountInput:
    # AccountID is the Dataverse account UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(GetAccountInput, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# CreateAccountInput supplies the name for a new account.
@dataclass(frozen=True, slots=True)
class CreateAccountInput:
    # Name is the nonblank account display name.
    name: str = ''


setattr(CreateAccountInput, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# UpdateAccountInput replaces one account's display name.
@dataclass(frozen=True, slots=True)
class UpdateAccountInput:
    # AccountID is the Dataverse account UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name is the replacement display name.
    name: str = ''


setattr(UpdateAccountInput, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# DeleteAccountInput identifies one account to delete.
@dataclass(frozen=True, slots=True)
class DeleteAccountInput:
    # AccountID is the Dataverse account UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(DeleteAccountInput, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')


# AccountDeletion reports that the account is absent.
@dataclass(frozen=True, slots=True)
class AccountDeletion:
    # Deleted is true after deletion or an already missing account.
    deleted: bool = False


setattr(AccountDeletion, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.models')
