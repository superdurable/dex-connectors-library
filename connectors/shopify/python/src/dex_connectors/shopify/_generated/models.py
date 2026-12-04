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


# GetOrderInput identifies one Shopify order.
@dataclass(frozen=True, slots=True)
class GetOrderInput:
    # OrderID is the numeric Shopify order ID.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})


setattr(GetOrderInput, '__module__', 'dex_connectors.shopify.models')


# Order is a minimal Shopify order summary; protected customer data is omitted.
@dataclass(frozen=True, slots=True)
class Order:
    # ID is the numeric Shopify order ID.
    id: int = 0
    # Name is the human-readable order number.
    name: str = ''
    # FinancialStatus is the payment state.
    financial_status: str = ''
    # TotalPrice is the decimal order total.
    total_price: str = ''
    # Currency is the ISO currency code.
    currency: str = ''


setattr(Order, '__module__', 'dex_connectors.shopify.models')


# ListOrdersInput selects one bounded page of Shopify orders.
@dataclass(frozen=True, slots=True)
class ListOrdersInput:
    # Limit bounds one page from 1 through 250; zero uses Shopify default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageInfo is the opaque cursor returned by a previous listOrders page.
    page_info: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageInfo', 'dex_json_omit_default': True})
    # Status filters open, closed, cancelled, or any orders; blank means any.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # FinancialStatus filters by Shopify's order financial status; blank omits the filter.
    financial_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'financialStatus', 'dex_json_omit_default': True})
    # FulfillmentStatus filters by Shopify's order fulfillment status; blank omits the filter.
    fulfillment_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'fulfillmentStatus', 'dex_json_omit_default': True})
    # CreatedAtMin filters orders created on or after an RFC3339 timestamp.
    created_at_min: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAtMin', 'dex_json_omit_default': True})
    # CreatedAtMax filters orders created on or before an RFC3339 timestamp.
    created_at_max: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAtMax', 'dex_json_omit_default': True})
    # UpdatedAtMin filters orders updated on or after an RFC3339 timestamp.
    updated_at_min: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedAtMin', 'dex_json_omit_default': True})
    # UpdatedAtMax filters orders updated on or before an RFC3339 timestamp.
    updated_at_max: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedAtMax', 'dex_json_omit_default': True})
    # ProcessedAtMin filters orders processed on or after an RFC3339 timestamp.
    processed_at_min: str = _dataclass_field(default='', metadata={'dex_json_name': 'processedAtMin', 'dex_json_omit_default': True})
    # ProcessedAtMax filters orders processed on or before an RFC3339 timestamp.
    processed_at_max: str = _dataclass_field(default='', metadata={'dex_json_name': 'processedAtMax', 'dex_json_omit_default': True})
    # SinceID selects orders after a numeric Shopify order ID.
    since_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sinceId', 'dex_json_omit_default': True})
    # IDs selects a comma-separated list of numeric Shopify order IDs.
    ids: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # AttributionAppID filters orders attributed to this numeric app ID or "current".
    attribution_app_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'attributionAppId', 'dex_json_omit_default': True})


setattr(ListOrdersInput, '__module__', 'dex_connectors.shopify.models')


# OrderPage contains one Shopify order page.
@dataclass(frozen=True, slots=True)
class OrderPage:
    # Orders contains the returned orders, possibly none.
    orders: tuple[Order, ...] = ()
    # NextPageInfo is the opaque cursor for the next page; blank means no next page.
    next_page_info: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageInfo', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


OrderPage.__annotations__['orders'] = tuple[Order, ...] | None
OrderPage.__dataclass_fields__['orders'].type = tuple[Order, ...] | None
setattr(OrderPage, '__module__', 'dex_connectors.shopify.models')


# CountOrdersInput selects the order status to count.
@dataclass(frozen=True, slots=True)
class CountOrdersInput:
    # Status filters open, closed, cancelled, or any orders; blank means any.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CountOrdersInput, '__module__', 'dex_connectors.shopify.models')


# OrderCount is Shopify's count of matching orders.
@dataclass(frozen=True, slots=True)
class OrderCount:
    # Count is the non-negative number of matching orders.
    count: int = 0


setattr(OrderCount, '__module__', 'dex_connectors.shopify.models')


# OrderLineItem specifies one product title, quantity, and decimal price.
@dataclass(frozen=True, slots=True)
class OrderLineItem:
    # Title is the item label shown on the order.
    title: str = ''
    # Quantity is a positive number of items.
    quantity: int = 0
    # Price is a nonnegative decimal amount in the shop currency.
    price: str = ''


setattr(OrderLineItem, '__module__', 'dex_connectors.shopify.models')


# CreateOrderInput creates one unpaid order without inventory claims or receipts.
@dataclass(frozen=True, slots=True)
class CreateOrderInput:
    # LineItems must contain at least one item.
    line_items: tuple[OrderLineItem, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'lineItems'})
    # Note is optional non-secret order text.
    note: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Tags is an optional comma-separated tag list.
    tags: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'line_items', _replace_nil_slices(self.line_items, 1))


CreateOrderInput.__annotations__['line_items'] = tuple[OrderLineItem, ...] | None
CreateOrderInput.__dataclass_fields__['line_items'].type = tuple[OrderLineItem, ...] | None
setattr(CreateOrderInput, '__module__', 'dex_connectors.shopify.models')


# UpdateOrderInput replaces an order's note and tags with supplied values.
@dataclass(frozen=True, slots=True)
class UpdateOrderInput:
    # OrderID is the numeric Shopify order ID.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})
    # Note replaces the existing note; blank clears it.
    note: str = ''
    # Tags replaces the existing comma-separated tags; blank clears them.
    tags: str = ''


setattr(UpdateOrderInput, '__module__', 'dex_connectors.shopify.models')


# DeleteOrderInput identifies the order to delete.
@dataclass(frozen=True, slots=True)
class DeleteOrderInput:
    # OrderID is the numeric Shopify order ID.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})


setattr(DeleteOrderInput, '__module__', 'dex_connectors.shopify.models')


# DeletedOrder identifies the removed order.
@dataclass(frozen=True, slots=True)
class DeletedOrder:
    # OrderID is the removed Shopify order ID.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})


setattr(DeletedOrder, '__module__', 'dex_connectors.shopify.models')


# GetProductInput identifies one product.
@dataclass(frozen=True, slots=True)
class GetProductInput:
    # ProductID is the numeric Shopify product ID.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})


setattr(GetProductInput, '__module__', 'dex_connectors.shopify.models')


# Product is a bounded Shopify product summary without image or variant payloads.
@dataclass(frozen=True, slots=True)
class Product:
    # ID is the numeric Shopify product ID.
    id: int = 0
    # Title is the product's display title.
    title: str = ''
    # BodyHTML is the product description HTML.
    body_html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Vendor is the merchant's product vendor.
    vendor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ProductType is the merchant's product type label.
    product_type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Handle is Shopify's URL slug.
    handle: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Tags is Shopify's comma-separated tag list.
    tags: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status is active, draft, or archived.
    status: str = ''


setattr(Product, '__module__', 'dex_connectors.shopify.models')


# ListProductsInput chooses a product page and optional first-page filters.
@dataclass(frozen=True, slots=True)
class ListProductsInput:
    # Limit bounds a page from 1 through 250; zero uses Shopify's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageInfo is an opaque cursor from the previous page.
    page_info: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageInfo', 'dex_json_omit_default': True})
    # IDs is a comma-separated list of numeric product IDs.
    ids: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status is active, draft, or archived; blank omits the filter.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Vendor filters by the merchant's vendor label.
    vendor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ProductType filters by the merchant's product type label.
    product_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'productType', 'dex_json_omit_default': True})
    # Title filters by product title.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListProductsInput, '__module__', 'dex_connectors.shopify.models')


# ProductPage contains one bounded product page and the next cursor.
@dataclass(frozen=True, slots=True)
class ProductPage:
    # Products contains the returned product summaries.
    products: tuple[Product, ...] = ()
    # NextPageInfo is blank on the final page.
    next_page_info: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageInfo', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'products', _replace_nil_slices(self.products, 1))


ProductPage.__annotations__['products'] = tuple[Product, ...] | None
ProductPage.__dataclass_fields__['products'].type = tuple[Product, ...] | None
setattr(ProductPage, '__module__', 'dex_connectors.shopify.models')


# CreateProductInput defines the first version of a product.
@dataclass(frozen=True, slots=True)
class CreateProductInput:
    # Title is the required nonblank product title.
    title: str = ''
    # BodyHTML is optional product description HTML.
    body_html: str = _dataclass_field(default='', metadata={'dex_json_name': 'bodyHtml', 'dex_json_omit_default': True})
    # Vendor is an optional vendor label.
    vendor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ProductType is an optional product type label.
    product_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'productType', 'dex_json_omit_default': True})
    # Tags is an optional comma-separated tag list.
    tags: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status is active, draft, or archived; blank uses Shopify's default.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateProductInput, '__module__', 'dex_connectors.shopify.models')


# UpdateProductInput replaces only the product fields whose pointers are set.
@dataclass(frozen=True, slots=True)
class UpdateProductInput:
    # ProductID is the numeric Shopify product ID.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})
    # Title replaces the product title when set.
    title: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # BodyHTML replaces the product description when set; blank clears it.
    body_html: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'bodyHtml', 'dex_json_omit_default': True})
    # Vendor replaces the vendor label when set; blank clears it.
    vendor: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ProductType replaces the product type when set; blank clears it.
    product_type: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'productType', 'dex_json_omit_default': True})
    # Tags replaces the tag list when set; blank clears it.
    tags: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status replaces the product status when set.
    status: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateProductInput, '__module__', 'dex_connectors.shopify.models')


# DeleteProductInput identifies the product to delete.
@dataclass(frozen=True, slots=True)
class DeleteProductInput:
    # ProductID is the numeric Shopify product ID.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})


setattr(DeleteProductInput, '__module__', 'dex_connectors.shopify.models')


# DeletedProduct identifies the removed product.
@dataclass(frozen=True, slots=True)
class DeletedProduct:
    # ProductID is the removed Shopify product ID.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})


setattr(DeletedProduct, '__module__', 'dex_connectors.shopify.models')
