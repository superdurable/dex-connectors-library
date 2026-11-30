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


# GetAccountsInput selects a linked Item by its non-secret Plaid ID.
@dataclass(frozen=True, slots=True)
class GetAccountsInput:
    # ItemID is the Item ID returned by Plaid Link token exchange.
    item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'itemId'})


setattr(GetAccountsInput, '__module__', 'dex_connectors.plaid.models')


# AccountSummary contains only routing fields for one linked account.
@dataclass(frozen=True, slots=True)
class AccountSummary:
    # ID is the Plaid account ID.
    id: str = ''
    # Type is the broad account category.
    type: str = ''
    # Subtype is the narrower category when supplied by Plaid.
    subtype: str = ''


setattr(AccountSummary, '__module__', 'dex_connectors.plaid.models')


# AccountsSnapshot excludes names, masks, balances, and credentials.
@dataclass(frozen=True, slots=True)
class AccountsSnapshot:
    # ItemID identifies the linked Item.
    item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'itemId'})
    # Accounts contains the active account routing summaries.
    accounts: tuple[AccountSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AccountsSnapshot.__annotations__['accounts'] = tuple[AccountSummary, ...] | None
AccountsSnapshot.__dataclass_fields__['accounts'].type = tuple[AccountSummary, ...] | None
setattr(AccountsSnapshot, '__module__', 'dex_connectors.plaid.models')


# GetItemInput reads the Item bound to this connection without additional input.
@dataclass(frozen=True, slots=True)
class GetItemInput:
    pass


setattr(GetItemInput, '__module__', 'dex_connectors.plaid.models')


# ItemSummary identifies the Item and its enabled products without credentials.
@dataclass(frozen=True, slots=True)
class ItemSummary:
    # ItemID is the linked Plaid Item identity.
    item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'itemId'})
    # InstitutionID is the institution identity, when Plaid provides one.
    institution_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'institutionId', 'dex_json_omit_default': True})
    # Products are the products enabled on this Item.
    products: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'products', _replace_nil_slices(self.products, 1))


ItemSummary.__annotations__['products'] = tuple[str, ...] | None
ItemSummary.__dataclass_fields__['products'].type = tuple[str, ...] | None
setattr(ItemSummary, '__module__', 'dex_connectors.plaid.models')


# RemoveItemInput removes the Item bound to this connection without additional input.
@dataclass(frozen=True, slots=True)
class RemoveItemInput:
    pass


setattr(RemoveItemInput, '__module__', 'dex_connectors.plaid.models')


# ItemRemoval confirms that Plaid removed the linked Item or it was already absent.
@dataclass(frozen=True, slots=True)
class ItemRemoval:
    # Removed is true when the Item can no longer be accessed with this connection.
    removed: bool = False


setattr(ItemRemoval, '__module__', 'dex_connectors.plaid.models')
