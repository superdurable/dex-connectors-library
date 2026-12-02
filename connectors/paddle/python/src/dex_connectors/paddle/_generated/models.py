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


# ListCustomersInput selects a page of Paddle customers.
@dataclass(frozen=True, slots=True)
class ListCustomersInput:
    # PerPage is the page size from 1 through 200.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # After is an optional ctm_ ID from the previous page's nextCursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email optionally filters for one exact email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCustomersInput, '__module__', 'dex_connectors.paddle.models')


# PaddleCustomer contains customer identity and non-secret profile fields.
@dataclass(frozen=True, slots=True)
class PaddleCustomer:
    # ID is the Paddle customer ID.
    id: str = ''
    # Email is the customer's email address.
    email: str = ''
    # Name is the customer's full name, when supplied.
    name: str = ''
    # Status is active or archived.
    status: str = ''


setattr(PaddleCustomer, '__module__', 'dex_connectors.paddle.models')


# CustomerPage contains one page and its next cursor.
@dataclass(frozen=True, slots=True)
class CustomerPage:
    # Items are customers in this page.
    items: tuple[PaddleCustomer, ...] = ()
    # HasMore says whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextCursor is the next page's ctm_ ID, or blank after the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


CustomerPage.__annotations__['items'] = tuple[PaddleCustomer, ...] | None
CustomerPage.__dataclass_fields__['items'].type = tuple[PaddleCustomer, ...] | None
setattr(CustomerPage, '__module__', 'dex_connectors.paddle.models')


# CustomerIDInput selects one Paddle customer by its non-secret ID.
@dataclass(frozen=True, slots=True)
class CustomerIDInput:
    # CustomerID is a ctm_ ID from the Paddle Customers page or an API response.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(CustomerIDInput, '__module__', 'dex_connectors.paddle.models')


# CreateCustomerInput supplies a customer's email and name.
@dataclass(frozen=True, slots=True)
class CreateCustomerInput:
    # Email is the unique customer email address.
    email: str = ''
    # Name is the customer's full name; blank omits it.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateCustomerInput, '__module__', 'dex_connectors.paddle.models')


# UpdateCustomerInput replaces a customer's name and email.
@dataclass(frozen=True, slots=True)
class UpdateCustomerInput:
    # CustomerID identifies the customer to update.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # Email is the replacement email address.
    email: str = ''
    # Name is the replacement full name.
    name: str = ''


setattr(UpdateCustomerInput, '__module__', 'dex_connectors.paddle.models')


# ListDiscountsInput selects one page of discounts.
@dataclass(frozen=True, slots=True)
class ListDiscountsInput:
    # PerPage is the page size from 1 through 200.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # After is the optional dsc_ cursor from the previous page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Code optionally filters for one exact checkout code.
    code: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListDiscountsInput, '__module__', 'dex_connectors.paddle.models')


# PaddleDiscount contains a discount's identity and public configuration.
@dataclass(frozen=True, slots=True)
class PaddleDiscount:
    # ID is the Paddle discount ID.
    id: str = ''
    # Code is the customer checkout code.
    code: str = ''
    # Description is the private merchant reference label.
    description: str = ''
    # Type is the discount calculation type.
    type: str = ''
    # Amount is the percentage or minor-unit amount as a decimal string.
    amount: str = ''
    # Status is active or archived.
    status: str = ''


setattr(PaddleDiscount, '__module__', 'dex_connectors.paddle.models')


# DiscountPage is one page of discounts.
@dataclass(frozen=True, slots=True)
class DiscountPage:
    # Items are discounts on this page.
    items: tuple[PaddleDiscount, ...] = ()
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextCursor is the next page's dsc_ ID or blank after the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


DiscountPage.__annotations__['items'] = tuple[PaddleDiscount, ...] | None
DiscountPage.__dataclass_fields__['items'].type = tuple[PaddleDiscount, ...] | None
setattr(DiscountPage, '__module__', 'dex_connectors.paddle.models')


# DiscountIDInput identifies one Paddle discount.
@dataclass(frozen=True, slots=True)
class DiscountIDInput:
    # DiscountID is a dsc_ ID from Catalog > Discounts or an API response.
    discount_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'discountId'})


setattr(DiscountIDInput, '__module__', 'dex_connectors.paddle.models')


# CreateDiscountInput specifies a percentage checkout discount.
@dataclass(frozen=True, slots=True)
class CreateDiscountInput:
    # Code is a unique 1–32 character alphanumeric checkout code.
    code: str = ''
    # Description is a private reference label from 1–500 characters.
    description: str = ''
    # Amount is a percentage from 0.01 through 100, represented as a decimal string.
    amount: str = ''


setattr(CreateDiscountInput, '__module__', 'dex_connectors.paddle.models')


# UpdateDiscountInput replaces a discount's description and percentage amount.
@dataclass(frozen=True, slots=True)
class UpdateDiscountInput:
    # DiscountID identifies the discount.
    discount_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'discountId'})
    # Description is the replacement private reference label.
    description: str = ''
    # Amount is the replacement percentage as a decimal string.
    amount: str = ''


setattr(UpdateDiscountInput, '__module__', 'dex_connectors.paddle.models')


# ListProductsInput selects one page of products.
@dataclass(frozen=True, slots=True)
class ListProductsInput:
    # PerPage is the page size from 1 through 200.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # After is the optional pro_ cursor from the previous page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListProductsInput, '__module__', 'dex_connectors.paddle.models')


# PaddleProduct contains catalog identity, tax category, and status.
@dataclass(frozen=True, slots=True)
class PaddleProduct:
    # ID is the Paddle product ID.
    id: str = ''
    # Name is the product name.
    name: str = ''
    # TaxCategory is the product's tax category.
    tax_category: str = _dataclass_field(default='', metadata={'dex_json_name': 'taxCategory'})
    # Status is active or archived.
    status: str = ''


setattr(PaddleProduct, '__module__', 'dex_connectors.paddle.models')


# ProductPage is one page of products.
@dataclass(frozen=True, slots=True)
class ProductPage:
    # Items are products on this page.
    items: tuple[PaddleProduct, ...] = ()
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextCursor is the next page's pro_ ID or blank after the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


ProductPage.__annotations__['items'] = tuple[PaddleProduct, ...] | None
ProductPage.__dataclass_fields__['items'].type = tuple[PaddleProduct, ...] | None
setattr(ProductPage, '__module__', 'dex_connectors.paddle.models')


# ProductIDInput identifies one Paddle catalog product.
@dataclass(frozen=True, slots=True)
class ProductIDInput:
    # ProductID is a pro_ ID from Catalog > Products or an API response.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})


setattr(ProductIDInput, '__module__', 'dex_connectors.paddle.models')


# CreateProductInput specifies a reusable Paddle catalog product.
@dataclass(frozen=True, slots=True)
class CreateProductInput:
    # Name is a 1–200 character product name.
    name: str = ''
    # TaxCategory is an enabled Paddle tax category, such as standard or saas.
    tax_category: str = _dataclass_field(default='', metadata={'dex_json_name': 'taxCategory'})
    # Description is an optional short product description.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateProductInput, '__module__', 'dex_connectors.paddle.models')


# UpdateProductInput replaces a product's name and description.
@dataclass(frozen=True, slots=True)
class UpdateProductInput:
    # ProductID identifies the product to update.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Name is the replacement product name.
    name: str = ''
    # Description is the replacement description; blank clears it.
    description: str = ''


setattr(UpdateProductInput, '__module__', 'dex_connectors.paddle.models')


# ListPricesInput selects a page of product prices.
@dataclass(frozen=True, slots=True)
class ListPricesInput:
    # PerPage is the page size from 1 through 200.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # After is the optional pri_ cursor from the previous page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ProductID optionally filters to prices for one pro_ product.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId', 'dex_json_omit_default': True})


setattr(ListPricesInput, '__module__', 'dex_connectors.paddle.models')


# PaddlePrice contains the primary price configuration.
@dataclass(frozen=True, slots=True)
class PaddlePrice:
    # ID is the Paddle price ID.
    id: str = ''
    # ProductID is the related Paddle product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Description is the private merchant reference.
    description: str = ''
    # Amount is the base price in minor currency units.
    amount: str = ''
    # CurrencyCode is the ISO 4217 currency code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # Status is active or archived.
    status: str = ''
    # BillingInterval is blank for one-time prices.
    billing_interval: str = _dataclass_field(default='', metadata={'dex_json_name': 'billingInterval'})
    # BillingFrequency is zero for one-time prices.
    billing_frequency: int = _dataclass_field(default=0, metadata={'dex_json_name': 'billingFrequency'})


setattr(PaddlePrice, '__module__', 'dex_connectors.paddle.models')


# PricePage is one page of prices.
@dataclass(frozen=True, slots=True)
class PricePage:
    # Items are prices on this page.
    items: tuple[PaddlePrice, ...] = ()
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextCursor is the next page's pri_ ID or blank after the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


PricePage.__annotations__['items'] = tuple[PaddlePrice, ...] | None
PricePage.__dataclass_fields__['items'].type = tuple[PaddlePrice, ...] | None
setattr(PricePage, '__module__', 'dex_connectors.paddle.models')


# PriceIDInput identifies one Paddle price.
@dataclass(frozen=True, slots=True)
class PriceIDInput:
    # PriceID is a pri_ ID from Catalog > Products > Prices or an API response.
    price_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'priceId'})


setattr(PriceIDInput, '__module__', 'dex_connectors.paddle.models')


# PriceBillingCycle specifies how often a recurring price is charged.
@dataclass(frozen=True, slots=True)
class PriceBillingCycle:
    # Interval is day, week, month, or year.
    interval: str = ''
    # Frequency is the positive number of intervals between charges.
    frequency: int = 0


setattr(PriceBillingCycle, '__module__', 'dex_connectors.paddle.models')


# CreatePriceInput specifies a reusable product price.
@dataclass(frozen=True, slots=True)
class CreatePriceInput:
    # ProductID is the related pro_ catalog product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Description is a private merchant reference of 2–500 characters.
    description: str = ''
    # Amount is the positive minor-unit amount as an integer string.
    amount: str = ''
    # CurrencyCode is a three-letter uppercase ISO 4217 currency code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # BillingCycle is omitted for a one-time price.
    billing_cycle: PriceBillingCycle | None = _dataclass_field(default=None, metadata={'dex_json_name': 'billingCycle', 'dex_json_omit_default': True})


setattr(CreatePriceInput, '__module__', 'dex_connectors.paddle.models')


# UpdatePriceInput replaces a price's description and base amount.
@dataclass(frozen=True, slots=True)
class UpdatePriceInput:
    # PriceID identifies the price.
    price_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'priceId'})
    # Description is the replacement private merchant reference.
    description: str = ''
    # Amount is the replacement positive minor-unit amount.
    amount: str = ''
    # CurrencyCode is the replacement ISO 4217 currency code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(UpdatePriceInput, '__module__', 'dex_connectors.paddle.models')


# ListTransactionsInput selects one page of Paddle transactions.
@dataclass(frozen=True, slots=True)
class ListTransactionsInput:
    # PerPage is the page size from 1 through 30.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # After is an optional txn_ ID from the previous page's cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status optionally filters by one Paddle transaction status.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTransactionsInput, '__module__', 'dex_connectors.paddle.models')


# TransactionStatus excludes customer identities and payment details.
@dataclass(frozen=True, slots=True)
class TransactionStatus:
    # ID is the Paddle transaction ID.
    id: str = ''
    # Status is a Paddle transaction state such as completed.
    status: str = ''
    # CurrencyCode is the transaction's ISO 4217 currency.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(TransactionStatus, '__module__', 'dex_connectors.paddle.models')


# TransactionPage contains one page of transaction states.
@dataclass(frozen=True, slots=True)
class TransactionPage:
    # Items are transaction identities and states on this page.
    items: tuple[TransactionStatus, ...] = ()
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextCursor is the next page's txn_ ID or blank after the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


TransactionPage.__annotations__['items'] = tuple[TransactionStatus, ...] | None
TransactionPage.__dataclass_fields__['items'].type = tuple[TransactionStatus, ...] | None
setattr(TransactionPage, '__module__', 'dex_connectors.paddle.models')


# CreateTransactionInput creates a draft transaction with one catalog price.
@dataclass(frozen=True, slots=True)
class CreateTransactionInput:
    # PriceID is a pri_ catalog price ID.
    price_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'priceId'})
    # Quantity is the positive number of units.
    quantity: int = 0


setattr(CreateTransactionInput, '__module__', 'dex_connectors.paddle.models')


# UpdateTransactionInput attaches a customer and billing address to a draft transaction.
@dataclass(frozen=True, slots=True)
class UpdateTransactionInput:
    # TransactionID identifies a draft or ready transaction.
    transaction_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'transactionId'})
    # CustomerID identifies the customer to bill.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # AddressID identifies that customer's billing address.
    address_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'addressId'})


setattr(UpdateTransactionInput, '__module__', 'dex_connectors.paddle.models')


# GetTransactionInput selects a transaction by its non-secret Paddle ID.
@dataclass(frozen=True, slots=True)
class GetTransactionInput:
    # TransactionID is a Paddle Billing transaction ID prefixed txn_.
    transaction_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'transactionId'})


setattr(GetTransactionInput, '__module__', 'dex_connectors.paddle.models')


# ListSubscriptionsInput selects a page of subscriptions.
@dataclass(frozen=True, slots=True)
class ListSubscriptionsInput:
    # PerPage is the page size from 1 through 200.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # After is the sub_ cursor from a previous page, or blank for the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSubscriptionsInput, '__module__', 'dex_connectors.paddle.models')


# PaddleSubscription contains the identity, state, and next renewal time.
@dataclass(frozen=True, slots=True)
class PaddleSubscription:
    # ID is the Paddle sub_ identifier.
    id: str = ''
    # Status is the provider's lifecycle state.
    status: str = ''
    # NextBilledAt is the next renewal time or blank when absent.
    next_billed_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextBilledAt'})


setattr(PaddleSubscription, '__module__', 'dex_connectors.paddle.models')


# SubscriptionPage contains one page of subscriptions.
@dataclass(frozen=True, slots=True)
class SubscriptionPage:
    # Items are the subscription summaries in this page.
    items: tuple[PaddleSubscription, ...] = ()
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextCursor is the next page's sub_ cursor, or blank on the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


SubscriptionPage.__annotations__['items'] = tuple[PaddleSubscription, ...] | None
SubscriptionPage.__dataclass_fields__['items'].type = tuple[PaddleSubscription, ...] | None
setattr(SubscriptionPage, '__module__', 'dex_connectors.paddle.models')


# SubscriptionIDInput identifies one Paddle subscription.
@dataclass(frozen=True, slots=True)
class SubscriptionIDInput:
    # SubscriptionID is a Paddle sub_ identifier.
    subscription_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionId'})


setattr(SubscriptionIDInput, '__module__', 'dex_connectors.paddle.models')


# SetNextBillingDateInput shifts the next renewal without an immediate charge.
@dataclass(frozen=True, slots=True)
class SetNextBillingDateInput:
    # SubscriptionID is the Paddle sub_ identifier.
    subscription_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionId'})
    # NextBilledAt is the new next renewal time in RFC 3339 format.
    next_billed_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextBilledAt'})


setattr(SetNextBillingDateInput, '__module__', 'dex_connectors.paddle.models')
