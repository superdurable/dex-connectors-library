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


# ListProfilesInput bounds the number of profiles returned to the Flow.
@dataclass(frozen=True, slots=True)
class ListProfilesInput:
    # MaxProfiles is a local result cap from 1 to 100; Wise still returns the full list.
    max_profiles: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxProfiles'})


setattr(ListProfilesInput, '__module__', 'dex_connectors.wise.models')


# ProfileSummary excludes names, addresses, and other personal details.
@dataclass(frozen=True, slots=True)
class ProfileSummary:
    # ID is the Wise numeric profile ID.
    id: str = ''
    # Type is the Wise profile type, such as business or personal.
    type: str = ''


setattr(ProfileSummary, '__module__', 'dex_connectors.wise.models')


# ProfilesOutput contains accessible profile summaries.
@dataclass(frozen=True, slots=True)
class ProfilesOutput:
    # Profiles is the sanitized profile list.
    profiles: tuple[ProfileSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'profiles', _replace_nil_slices(self.profiles, 1))


ProfilesOutput.__annotations__['profiles'] = tuple[ProfileSummary, ...] | None
ProfilesOutput.__dataclass_fields__['profiles'].type = tuple[ProfileSummary, ...] | None
setattr(ProfilesOutput, '__module__', 'dex_connectors.wise.models')


# GetProfileInput selects one accessible Wise profile.
@dataclass(frozen=True, slots=True)
class GetProfileInput:
    # ProfileID is a positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})


setattr(GetProfileInput, '__module__', 'dex_connectors.wise.models')


# GetBalanceInput selects one Wise balance account.
@dataclass(frozen=True, slots=True)
class GetBalanceInput:
    # ProfileID is a positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})
    # BalanceID is a positive decimal Wise balance ID.
    balance_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'balanceId'})


setattr(GetBalanceInput, '__module__', 'dex_connectors.wise.models')


# BalanceSummary excludes bank account details and transaction history.
@dataclass(frozen=True, slots=True)
class BalanceSummary:
    # ID is the Wise balance account ID.
    id: str = ''
    # Currency is the ISO 4217 currency.
    currency: str = ''
    # Type is STANDARD or SAVINGS.
    type: str = ''
    # AvailableAmount is the amount Wise marks available for transfers.
    available_amount: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'availableAmount'})


setattr(BalanceSummary, '__module__', 'dex_connectors.wise.models')


# CreateBalanceInput opens a standard or savings balance.
@dataclass(frozen=True, slots=True)
class CreateBalanceInput:
    # ProfileID is a positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})
    # Currency is the ISO 4217 currency to hold.
    currency: str = ''
    # Type is STANDARD or SAVINGS.
    type: str = ''
    # Name is required for SAVINGS and omitted for STANDARD.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateBalanceInput, '__module__', 'dex_connectors.wise.models')


# ListBalancesInput selects balance types within a Wise profile.
@dataclass(frozen=True, slots=True)
class ListBalancesInput:
    # ProfileID is a positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})
    # Types is STANDARD, SAVINGS, or STANDARD,SAVINGS.
    types: str = ''


setattr(ListBalancesInput, '__module__', 'dex_connectors.wise.models')


# BalancesOutput contains sanitized balance summaries.
@dataclass(frozen=True, slots=True)
class BalancesOutput:
    # Balances is the list for the selected types.
    balances: tuple[BalanceSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'balances', _replace_nil_slices(self.balances, 1))


BalancesOutput.__annotations__['balances'] = tuple[BalanceSummary, ...] | None
BalancesOutput.__dataclass_fields__['balances'].type = tuple[BalanceSummary, ...] | None
setattr(BalancesOutput, '__module__', 'dex_connectors.wise.models')


# ListPayinCurrenciesInput selects a Wise profile.
@dataclass(frozen=True, slots=True)
class ListPayinCurrenciesInput:
    # ProfileID is a positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})


setattr(ListPayinCurrenciesInput, '__module__', 'dex_connectors.wise.models')


# PayinCurrenciesOutput lists currencies supporting balance bank account details.
@dataclass(frozen=True, slots=True)
class PayinCurrenciesOutput:
    # Currencies are ISO 4217 codes.
    currencies: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'currencies', _replace_nil_slices(self.currencies, 1))


PayinCurrenciesOutput.__annotations__['currencies'] = tuple[str, ...] | None
PayinCurrenciesOutput.__dataclass_fields__['currencies'].type = tuple[str, ...] | None
setattr(PayinCurrenciesOutput, '__module__', 'dex_connectors.wise.models')


# ListRecipientsInput selects a profile and a bounded result size.
@dataclass(frozen=True, slots=True)
class ListRecipientsInput:
    # ProfileID is the positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})
    # Size is the maximum recipient count, from 1 to 100.
    size: int = 0


setattr(ListRecipientsInput, '__module__', 'dex_connectors.wise.models')


# RecipientSummary excludes names and bank account details.
@dataclass(frozen=True, slots=True)
class RecipientSummary:
    # ID is the Wise recipient account ID.
    id: str = ''
    # Currency is the recipient's ISO 4217 currency.
    currency: str = ''
    # Active reports whether the account may be selected.
    active: bool = False


setattr(RecipientSummary, '__module__', 'dex_connectors.wise.models')


# RecipientsOutput contains sanitized recipient summaries.
@dataclass(frozen=True, slots=True)
class RecipientsOutput:
    # Recipients is the bounded recipient list.
    recipients: tuple[RecipientSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'recipients', _replace_nil_slices(self.recipients, 1))


RecipientsOutput.__annotations__['recipients'] = tuple[RecipientSummary, ...] | None
RecipientsOutput.__dataclass_fields__['recipients'].type = tuple[RecipientSummary, ...] | None
setattr(RecipientsOutput, '__module__', 'dex_connectors.wise.models')


# GetExchangeRatesInput selects one ISO 4217 currency pair.
@dataclass(frozen=True, slots=True)
class GetExchangeRatesInput:
    # Source is the three-letter source currency code.
    source: str = ''
    # Target is the three-letter target currency code.
    target: str = ''


setattr(GetExchangeRatesInput, '__module__', 'dex_connectors.wise.models')


# ExchangeRate is a Wise rate at a documented timestamp.
@dataclass(frozen=True, slots=True)
class ExchangeRate:
    # Source is the source ISO 4217 currency.
    source: str = ''
    # Target is the target ISO 4217 currency.
    target: str = ''
    # Rate is the quoted multiplier.
    rate: float = 0.0
    # Time is Wise's rate timestamp.
    time: str = ''


setattr(ExchangeRate, '__module__', 'dex_connectors.wise.models')


# ExchangeRatesOutput contains one or more rates for the pair.
@dataclass(frozen=True, slots=True)
class ExchangeRatesOutput:
    # Rates is the provider rate list.
    rates: tuple[ExchangeRate, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rates', _replace_nil_slices(self.rates, 1))


ExchangeRatesOutput.__annotations__['rates'] = tuple[ExchangeRate, ...] | None
ExchangeRatesOutput.__dataclass_fields__['rates'].type = tuple[ExchangeRate, ...] | None
setattr(ExchangeRatesOutput, '__module__', 'dex_connectors.wise.models')


# CreateQuoteInput prices one source or target amount for a profile.
@dataclass(frozen=True, slots=True)
class CreateQuoteInput:
    # ProfileID is the positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})
    # SourceCurrency is the source ISO 4217 currency.
    source_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceCurrency'})
    # TargetCurrency is the target ISO 4217 currency.
    target_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetCurrency'})
    # AmountSide is source or target and selects which amount is fixed.
    amount_side: str = _dataclass_field(default='', metadata={'dex_json_name': 'amountSide'})
    # Amount is a positive decimal with up to eight fractional digits.
    amount: str = ''


setattr(CreateQuoteInput, '__module__', 'dex_connectors.wise.models')


# QuoteSummary excludes recipient and payment details.
@dataclass(frozen=True, slots=True)
class QuoteSummary:
    # ID is the quote UUID.
    id: str = ''
    # SourceCurrency is the source ISO 4217 currency.
    source_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceCurrency'})
    # TargetCurrency is the target ISO 4217 currency.
    target_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetCurrency'})


setattr(QuoteSummary, '__module__', 'dex_connectors.wise.models')


# GetQuoteInput selects an authenticated profile quote.
@dataclass(frozen=True, slots=True)
class GetQuoteInput:
    # ProfileID is the positive decimal Wise profile ID.
    profile_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileId'})
    # QuoteID is the Wise quote UUID.
    quote_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'quoteId'})


setattr(GetQuoteInput, '__module__', 'dex_connectors.wise.models')


# CreateTransferInput creates an unfunded transfer using an authenticated quote.
@dataclass(frozen=True, slots=True)
class CreateTransferInput:
    # QuoteID is the authenticated Wise quote UUID.
    quote_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'quoteId'})
    # RecipientID is the positive decimal recipient account ID.
    recipient_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recipientId'})
    # Reference is optional recipient-visible text, subject to corridor rules.
    reference: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # TransferPurpose is an optional purpose code from Wise transfer requirements.
    transfer_purpose: str = _dataclass_field(default='', metadata={'dex_json_name': 'transferPurpose', 'dex_json_omit_default': True})


setattr(CreateTransferInput, '__module__', 'dex_connectors.wise.models')


# TransferStatus excludes recipient, customer, and payment details.
@dataclass(frozen=True, slots=True)
class TransferStatus:
    # ID is the Wise transfer ID.
    id: str = ''
    # SourceCurrency is the source ISO 4217 currency code.
    source_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceCurrency'})
    # Status is the transfer workflow state such as incoming_payment_waiting.
    status: str = ''


setattr(TransferStatus, '__module__', 'dex_connectors.wise.models')


# CancelTransferInput selects an unfunded transfer for cancellation.
@dataclass(frozen=True, slots=True)
class CancelTransferInput:
    # TransferID is the positive decimal transfer ID.
    transfer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'transferId'})


setattr(CancelTransferInput, '__module__', 'dex_connectors.wise.models')


# GetTransferInput selects a transfer by its non-secret Wise ID.
@dataclass(frozen=True, slots=True)
class GetTransferInput:
    # TransferID is the ID shown in Wise Transfers or returned by the API.
    transfer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'transferId'})


setattr(GetTransferInput, '__module__', 'dex_connectors.wise.models')
