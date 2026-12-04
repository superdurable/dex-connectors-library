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


# GetPaymentLinkInput selects a payment link by its non-secret Adyen ID.
@dataclass(frozen=True, slots=True)
class GetPaymentLinkInput:
    # PaymentLinkID is a payment link ID returned by Adyen Checkout API.
    payment_link_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentLinkId'})


setattr(GetPaymentLinkInput, '__module__', 'dex_connectors.adyen.models')


# PaymentLinkStatus excludes shopper identities and payment details.
@dataclass(frozen=True, slots=True)
class PaymentLinkStatus:
    # ID is the Adyen payment link ID.
    id: str = ''
    # Status is a payment link state such as completed.
    status: str = ''
    # CurrencyCode is the link amount's ISO 4217 currency.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(PaymentLinkStatus, '__module__', 'dex_connectors.adyen.models')


# LookupCardBrandsByBINInput supplies only a six-digit issuer prefix, never a full card number.
@dataclass(frozen=True, slots=True)
class LookupCardBrandsByBINInput:
    # MerchantAccount is the account shown in Customer Area > Settings > Merchant accounts.
    merchant_account: str = _dataclass_field(default='', metadata={'dex_json_name': 'merchantAccount'})
    # IssuerBIN is exactly the first six card digits; never supply the remaining digits.
    issuer_bin: str = _dataclass_field(default='', metadata={'dex_json_name': 'issuerBin'})
    # CountryCode optionally narrows supported brands to an uppercase two-letter shopper country.
    country_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'countryCode', 'dex_json_omit_default': True})


setattr(LookupCardBrandsByBINInput, '__module__', 'dex_connectors.adyen.models')


# CardBrand identifies one returned scheme and merchant support decision.
@dataclass(frozen=True, slots=True)
class CardBrand:
    # Type is the provider's scheme code.
    type: str = ''
    # Supported reports whether this merchant can accept the brand.
    supported: bool = False


setattr(CardBrand, '__module__', 'dex_connectors.adyen.models')


# CardBrands contains only sanitized brand and support information.
@dataclass(frozen=True, slots=True)
class CardBrands:
    # Brands is the returned brand list.
    brands: tuple[CardBrand, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'brands', _replace_nil_slices(self.brands, 1))


CardBrands.__annotations__['brands'] = tuple[CardBrand, ...] | None
CardBrands.__dataclass_fields__['brands'].type = tuple[CardBrand, ...] | None
setattr(CardBrands, '__module__', 'dex_connectors.adyen.models')


# PaymentModificationInput identifies a payment and optional amount to modify.
@dataclass(frozen=True, slots=True)
class PaymentModificationInput:
    # MerchantAccount is the account in Customer Area > Settings > Merchant accounts.
    merchant_account: str = _dataclass_field(default='', metadata={'dex_json_name': 'merchantAccount'})
    # PaymentPspReference is the payment reference from Customer Area > Payments > Payment list.
    payment_psp_reference: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentPspReference'})
    # Reference is an optional merchant reconciliation reference of at most 80 characters.
    reference: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CurrencyCode is the original payment's three-letter ISO currency for amount operations.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode', 'dex_json_omit_default': True})
    # AmountMinorUnits is the positive capture/refund amount or replacement authorised amount.
    amount_minor_units: int = _dataclass_field(default=0, metadata={'dex_json_name': 'amountMinorUnits', 'dex_json_omit_default': True})


setattr(PaymentModificationInput, '__module__', 'dex_connectors.adyen.models')


# PaymentModificationReceipt confirms Adyen accepted a modification request, not its final outcome.
@dataclass(frozen=True, slots=True)
class PaymentModificationReceipt:
    # PaymentPspReference identifies the payment being modified.
    payment_psp_reference: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentPspReference'})
    # ModificationPspReference identifies this asynchronous modification request.
    modification_psp_reference: str = _dataclass_field(default='', metadata={'dex_json_name': 'modificationPspReference'})
    # Status is received; a later webhook determines the final outcome.
    status: str = ''


setattr(PaymentModificationReceipt, '__module__', 'dex_connectors.adyen.models')


# PaymentReferenceModificationInput selects a payment for a full cancel or reversal.
@dataclass(frozen=True, slots=True)
class PaymentReferenceModificationInput:
    # MerchantAccount is the account in Customer Area > Settings > Merchant accounts.
    merchant_account: str = _dataclass_field(default='', metadata={'dex_json_name': 'merchantAccount'})
    # PaymentPspReference is the payment reference from Customer Area > Payments > Payment list.
    payment_psp_reference: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentPspReference'})
    # Reference is an optional merchant reconciliation reference of at most 80 characters.
    reference: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(PaymentReferenceModificationInput, '__module__', 'dex_connectors.adyen.models')


# ListPaymentMethodsInput describes a checkout context without shopper identity.
@dataclass(frozen=True, slots=True)
class ListPaymentMethodsInput:
    # MerchantAccount is the account shown in Adyen Customer Area > Settings > Merchant accounts.
    merchant_account: str = _dataclass_field(default='', metadata={'dex_json_name': 'merchantAccount'})
    # CurrencyCode is the three-letter ISO currency of the proposed payment.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # AmountMinorUnits is the positive proposed amount in currency minor units.
    amount_minor_units: int = _dataclass_field(default=0, metadata={'dex_json_name': 'amountMinorUnits'})
    # CountryCode optionally narrows methods to an uppercase two-letter shopper country.
    country_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'countryCode', 'dex_json_omit_default': True})


setattr(ListPaymentMethodsInput, '__module__', 'dex_connectors.adyen.models')


# AvailablePaymentMethod has only the provider code and display name.
@dataclass(frozen=True, slots=True)
class AvailablePaymentMethod:
    # Type is the payment method code used by Adyen.
    type: str = ''
    # Name is its shopper-facing display name.
    name: str = ''


setattr(AvailablePaymentMethod, '__module__', 'dex_connectors.adyen.models')


# PaymentMethodPage excludes stored shopper methods and payment data.
@dataclass(frozen=True, slots=True)
class PaymentMethodPage:
    # Methods are available for this merchant, amount, currency, and country.
    methods: tuple[AvailablePaymentMethod, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'methods', _replace_nil_slices(self.methods, 1))


PaymentMethodPage.__annotations__['methods'] = tuple[AvailablePaymentMethod, ...] | None
PaymentMethodPage.__dataclass_fields__['methods'].type = tuple[AvailablePaymentMethod, ...] | None
setattr(PaymentMethodPage, '__module__', 'dex_connectors.adyen.models')


# CreatePaymentLinkInput supplies the required Checkout fields and an optional shopper country.
@dataclass(frozen=True, slots=True)
class CreatePaymentLinkInput:
    # MerchantAccount is the account shown in Adyen Customer Area > Settings > Merchant accounts.
    merchant_account: str = _dataclass_field(default='', metadata={'dex_json_name': 'merchantAccount'})
    # Reference identifies the payment in future Adyen status communications.
    reference: str = ''
    # CurrencyCode is the three-letter ISO currency of the amount.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # AmountMinorUnits is the positive amount in the currency's minor units.
    amount_minor_units: int = _dataclass_field(default=0, metadata={'dex_json_name': 'amountMinorUnits'})
    # CountryCode optionally narrows available payment methods to a two-letter shopper country.
    country_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'countryCode', 'dex_json_omit_default': True})


setattr(CreatePaymentLinkInput, '__module__', 'dex_connectors.adyen.models')


# CreatedPaymentLink contains the shopper-facing URL and non-secret payment link identity.
@dataclass(frozen=True, slots=True)
class CreatedPaymentLink:
    # ID identifies the link for later reads and expiry.
    id: str = ''
    # Status is the link status at creation.
    status: str = ''
    # CurrencyCode is the confirmed ISO currency.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # AmountMinorUnits is the confirmed amount in minor units.
    amount_minor_units: int = _dataclass_field(default=0, metadata={'dex_json_name': 'amountMinorUnits'})
    # URL is the shopper-facing payment page; share it only with the intended shopper.
    url: str = ''


setattr(CreatedPaymentLink, '__module__', 'dex_connectors.adyen.models')


# ExpirePaymentLinkInput selects one link whose status should become expired.
@dataclass(frozen=True, slots=True)
class ExpirePaymentLinkInput:
    # PaymentLinkID is the non-secret Adyen link ID.
    payment_link_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentLinkId'})


setattr(ExpirePaymentLinkInput, '__module__', 'dex_connectors.adyen.models')
