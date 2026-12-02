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


# ListInvoicesInput selects a page of 1 to 200 invoices.
@dataclass(frozen=True, slots=True)
class ListInvoicesInput:
    # Limit is the requested page size from 1 to 200.
    limit: int = 0


setattr(ListInvoicesInput, '__module__', 'dex_connectors.recurly.models')


# InvoiceSummary contains only the invoice ID and lifecycle state.
@dataclass(frozen=True, slots=True)
class InvoiceSummary:
    # ID is the Recurly invoice ID.
    id: str = ''
    # State is the provider lifecycle state, such as active or canceled.
    state: str = ''


setattr(InvoiceSummary, '__module__', 'dex_connectors.recurly.models')


# InvoicePage contains a bounded list of invoice states.
@dataclass(frozen=True, slots=True)
class InvoicePage:
    # Invoices excludes account, billing, and payment details.
    invoices: tuple[InvoiceSummary, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'invoices', _replace_nil_slices(self.invoices, 1))


InvoicePage.__annotations__['invoices'] = tuple[InvoiceSummary, ...] | None
InvoicePage.__dataclass_fields__['invoices'].type = tuple[InvoiceSummary, ...] | None
setattr(InvoicePage, '__module__', 'dex_connectors.recurly.models')


# GetInvoiceInput selects one invoice by ID.
@dataclass(frozen=True, slots=True)
class GetInvoiceInput:
    # InvoiceID is the Recurly invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(GetInvoiceInput, '__module__', 'dex_connectors.recurly.models')


# ListPlansInput selects 1 to 200 plans.
@dataclass(frozen=True, slots=True)
class ListPlansInput:
    # Limit is the requested page size from 1 to 200.
    limit: int = 0


setattr(ListPlansInput, '__module__', 'dex_connectors.recurly.models')


# PlanSummary contains plan identity and display name without pricing internals.
@dataclass(frozen=True, slots=True)
class PlanSummary:
    # ID is the Recurly plan ID.
    id: str = ''
    # Code is the stable merchant-facing plan code.
    code: str = ''
    # Name is the plan name shown to subscribers.
    name: str = ''


setattr(PlanSummary, '__module__', 'dex_connectors.recurly.models')


# PlanPage contains a bounded page of plans.
@dataclass(frozen=True, slots=True)
class PlanPage:
    # Plans contains safe plan identity fields.
    plans: tuple[PlanSummary, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'plans', _replace_nil_slices(self.plans, 1))


PlanPage.__annotations__['plans'] = tuple[PlanSummary, ...] | None
PlanPage.__dataclass_fields__['plans'].type = tuple[PlanSummary, ...] | None
setattr(PlanPage, '__module__', 'dex_connectors.recurly.models')


# GetPlanInput selects a plan by ID or code- prefixed code.
@dataclass(frozen=True, slots=True)
class GetPlanInput:
    # PlanID is the plan ID or code- prefixed code.
    plan_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'planId'})


setattr(GetPlanInput, '__module__', 'dex_connectors.recurly.models')


# CreatePlanInput defines one fixed-price recurring plan.
@dataclass(frozen=True, slots=True)
class CreatePlanInput:
    # CodePrefix is a lowercase 1 to 12 character prefix for the call-derived unique code.
    code_prefix: str = _dataclass_field(default='', metadata={'dex_json_name': 'codePrefix'})
    # Name is the subscriber-facing name of at most 255 characters.
    name: str = ''
    # CurrencyCode is the uppercase ISO 4217 code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # UnitAmount is the price in major currency units from 0 to 1000000.
    unit_amount: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'unitAmount'})
    # IntervalUnit is days or months.
    interval_unit: str = _dataclass_field(default='', metadata={'dex_json_name': 'intervalUnit'})
    # IntervalLength is the positive number of interval units.
    interval_length: int = _dataclass_field(default=0, metadata={'dex_json_name': 'intervalLength'})


setattr(CreatePlanInput, '__module__', 'dex_connectors.recurly.models')


# RenamePlanInput replaces the displayed name of one plan.
@dataclass(frozen=True, slots=True)
class RenamePlanInput:
    # PlanID is the plan ID or code- prefixed code.
    plan_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'planId'})
    # Name is the new subscriber-facing name.
    name: str = ''


setattr(RenamePlanInput, '__module__', 'dex_connectors.recurly.models')


# DeletePlanInput selects a plan for removal.
@dataclass(frozen=True, slots=True)
class DeletePlanInput:
    # PlanID is the plan ID or code- prefixed code.
    plan_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'planId'})


setattr(DeletePlanInput, '__module__', 'dex_connectors.recurly.models')


# DeletedPlan identifies a removed plan.
@dataclass(frozen=True, slots=True)
class DeletedPlan:
    # ID is the plan ID or code- prefixed code supplied for deletion.
    id: str = ''


setattr(DeletedPlan, '__module__', 'dex_connectors.recurly.models')


# ListSubscriptionsInput selects a page of 1 to 200 subscriptions.
@dataclass(frozen=True, slots=True)
class ListSubscriptionsInput:
    # Limit is the requested page size from 1 to 200.
    limit: int = 0


setattr(ListSubscriptionsInput, '__module__', 'dex_connectors.recurly.models')


# SubscriptionSummary contains only the subscription ID and lifecycle state.
@dataclass(frozen=True, slots=True)
class SubscriptionSummary:
    # ID is the Recurly subscription ID.
    id: str = ''
    # State is the provider lifecycle state, such as active or canceled.
    state: str = ''


setattr(SubscriptionSummary, '__module__', 'dex_connectors.recurly.models')


# SubscriptionPage contains a bounded list of subscription states.
@dataclass(frozen=True, slots=True)
class SubscriptionPage:
    # Subscriptions excludes account, billing, and payment details.
    subscriptions: tuple[SubscriptionSummary, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscriptions', _replace_nil_slices(self.subscriptions, 1))


SubscriptionPage.__annotations__['subscriptions'] = tuple[SubscriptionSummary, ...] | None
SubscriptionPage.__dataclass_fields__['subscriptions'].type = tuple[SubscriptionSummary, ...] | None
setattr(SubscriptionPage, '__module__', 'dex_connectors.recurly.models')


# GetSubscriptionInput selects one subscription by ID.
@dataclass(frozen=True, slots=True)
class GetSubscriptionInput:
    # SubscriptionID is the Recurly subscription ID.
    subscription_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionId'})


setattr(GetSubscriptionInput, '__module__', 'dex_connectors.recurly.models')


# CancelSubscriptionInput selects one subscription to cancel at term end.
@dataclass(frozen=True, slots=True)
class CancelSubscriptionInput:
    # SubscriptionID is the active or future subscription to cancel.
    subscription_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionId'})


setattr(CancelSubscriptionInput, '__module__', 'dex_connectors.recurly.models')


# ReactivateSubscriptionInput selects one canceled subscription to reactivate.
@dataclass(frozen=True, slots=True)
class ReactivateSubscriptionInput:
    # SubscriptionID is the canceled subscription to reactivate.
    subscription_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionId'})


setattr(ReactivateSubscriptionInput, '__module__', 'dex_connectors.recurly.models')


# ListAccountsInput selects one bounded page of account identities.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    # Limit is the number of accounts from 1 to 200.
    limit: int = 0


setattr(ListAccountsInput, '__module__', 'dex_connectors.recurly.models')


# AccountIdentity excludes contact, billing, and payment details.
@dataclass(frozen=True, slots=True)
class AccountIdentity:
    # ID is the Recurly account ID.
    id: str = ''
    # Code is the account's stable merchant-supplied code.
    code: str = ''


setattr(AccountIdentity, '__module__', 'dex_connectors.recurly.models')


# AccountPage contains only account IDs and codes.
@dataclass(frozen=True, slots=True)
class AccountPage:
    # Accounts excludes contact and billing information.
    accounts: tuple[AccountIdentity, ...] = ()
    # HasMore reports whether Recurly has another page.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AccountPage.__annotations__['accounts'] = tuple[AccountIdentity, ...] | None
AccountPage.__dataclass_fields__['accounts'].type = tuple[AccountIdentity, ...] | None
setattr(AccountPage, '__module__', 'dex_connectors.recurly.models')


# SetAccountTimeZoneInput replaces an account's preferred time zone.
@dataclass(frozen=True, slots=True)
class SetAccountTimeZoneInput:
    # AccountID is an account ID or code- prefixed code.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TimeZone is a supported IANA time zone such as America/Los_Angeles.
    time_zone: str = _dataclass_field(default='', metadata={'dex_json_name': 'timeZone'})


setattr(SetAccountTimeZoneInput, '__module__', 'dex_connectors.recurly.models')


# AccountTimeZone contains account identity and its preferred time zone.
@dataclass(frozen=True, slots=True)
class AccountTimeZone:
    # ID is the Recurly account ID.
    id: str = ''
    # Code is the stable account code.
    code: str = ''
    # TimeZone is the account's preferred IANA time zone.
    time_zone: str = _dataclass_field(default='', metadata={'dex_json_name': 'timeZone'})


setattr(AccountTimeZone, '__module__', 'dex_connectors.recurly.models')


# ReactivateAccountInput selects one inactive account.
@dataclass(frozen=True, slots=True)
class ReactivateAccountInput:
    # AccountID is an account ID or code- prefixed code.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(ReactivateAccountInput, '__module__', 'dex_connectors.recurly.models')


# AccountLifecycle contains account identity and active state.
@dataclass(frozen=True, slots=True)
class AccountLifecycle:
    # ID is the Recurly account ID.
    id: str = ''
    # Code is the stable account code.
    code: str = ''
    # State is the provider lifecycle state.
    state: str = ''


setattr(AccountLifecycle, '__module__', 'dex_connectors.recurly.models')


# CreateAccountInput supplies a readable prefix for a unique call-derived account code.
@dataclass(frozen=True, slots=True)
class CreateAccountInput:
    # CodePrefix is 1 to 12 URL-safe characters; the connector appends a unique Dex Call marker.
    code_prefix: str = _dataclass_field(default='', metadata={'dex_json_name': 'codePrefix'})


setattr(CreateAccountInput, '__module__', 'dex_connectors.recurly.models')


# GetAccountInput selects a Recurly account by ID or code- prefixed account code.
@dataclass(frozen=True, slots=True)
class GetAccountInput:
    # AccountID is an account ID or a code- prefixed account code.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(GetAccountInput, '__module__', 'dex_connectors.recurly.models')
