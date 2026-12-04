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


# ListOrdersInput selects one WooCommerce order page.
@dataclass(frozen=True, slots=True)
class ListOrdersInput:
    # Page is one-based; zero uses the provider default.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage bounds one page to 100; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListOrdersInput, '__module__', 'dex_connectors.woocommerce.models')


# Order is a minimal WooCommerce order summary without customer data.
@dataclass(frozen=True, slots=True)
class Order:
    # ID is the numeric WooCommerce order ID.
    id: int = 0
    # Status is the provider order status.
    status: str = ''
    # Total is the decimal order total.
    total: str = ''
    # Currency is the ISO currency code.
    currency: str = ''


setattr(Order, '__module__', 'dex_connectors.woocommerce.models')


# OrderPage contains one WooCommerce order page.
@dataclass(frozen=True, slots=True)
class OrderPage:
    # Orders contains the returned orders, possibly none.
    orders: tuple[Order, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


OrderPage.__annotations__['orders'] = tuple[Order, ...] | None
OrderPage.__dataclass_fields__['orders'].type = tuple[Order, ...] | None
setattr(OrderPage, '__module__', 'dex_connectors.woocommerce.models')


# GetOrderInput identifies one WooCommerce order.
@dataclass(frozen=True, slots=True)
class GetOrderInput:
    # OrderID is the numeric WooCommerce order ID.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})


setattr(GetOrderInput, '__module__', 'dex_connectors.woocommerce.models')


# OrderLineItem identifies a product and quantity in an order request.
@dataclass(frozen=True, slots=True)
class OrderLineItem:
    # ProductID is the WooCommerce product ID.
    product_id: int = 0
    # Quantity is the number of units ordered.
    quantity: int = 0


setattr(OrderLineItem, '__module__', 'dex_connectors.woocommerce.models')


# CreateOrderInput describes a new WooCommerce order.
@dataclass(frozen=True, slots=True)
class CreateOrderInput:
    # CustomerID is an existing customer ID; zero creates a guest order.
    customer_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customerId', 'dex_json_omit_default': True})
    # LineItems contains at least one product with a positive quantity.
    line_items: tuple[OrderLineItem, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'lineItems'})
    # Status is a provider order status; blank uses the provider default.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'line_items', _replace_nil_slices(self.line_items, 1))


CreateOrderInput.__annotations__['line_items'] = tuple[OrderLineItem, ...] | None
CreateOrderInput.__dataclass_fields__['line_items'].type = tuple[OrderLineItem, ...] | None
setattr(CreateOrderInput, '__module__', 'dex_connectors.woocommerce.models')


# UpdateOrderInput replaces the status of an existing order.
@dataclass(frozen=True, slots=True)
class UpdateOrderInput:
    # OrderID identifies the order.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})
    # Status is the replacement provider order status.
    status: str = ''


setattr(UpdateOrderInput, '__module__', 'dex_connectors.woocommerce.models')


# ListCustomersInput selects a customer page.
@dataclass(frozen=True, slots=True)
class ListCustomersInput:
    # Page is one-based; zero uses the provider default.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListCustomersInput, '__module__', 'dex_connectors.woocommerce.models')


# Customer is the public, non-secret part of one WooCommerce customer.
@dataclass(frozen=True, slots=True)
class Customer:
    # ID is the provider customer ID.
    id: int = 0
    # Email is the customer's email address.
    email: str = ''
    # FirstName is the customer's first name.
    first_name: str = ''
    # LastName is the customer's last name.
    last_name: str = ''


setattr(Customer, '__module__', 'dex_connectors.woocommerce.models')


# CustomerPage contains one page of customers.
@dataclass(frozen=True, slots=True)
class CustomerPage:
    # Customers contains the returned customers, possibly none.
    customers: tuple[Customer, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'customers', _replace_nil_slices(self.customers, 1))


CustomerPage.__annotations__['customers'] = tuple[Customer, ...] | None
CustomerPage.__dataclass_fields__['customers'].type = tuple[Customer, ...] | None
setattr(CustomerPage, '__module__', 'dex_connectors.woocommerce.models')


# GetCustomerInput identifies one customer.
@dataclass(frozen=True, slots=True)
class GetCustomerInput:
    # CustomerID is the numeric provider ID.
    customer_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customerId'})


setattr(GetCustomerInput, '__module__', 'dex_connectors.woocommerce.models')


# CreateCustomerInput describes a new customer.
@dataclass(frozen=True, slots=True)
class CreateCustomerInput:
    # Email is the new customer's email address.
    email: str = ''
    # FirstName is the optional first name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the optional last name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(CreateCustomerInput, '__module__', 'dex_connectors.woocommerce.models')


# UpdateCustomerInput replaces one customer's name fields.
@dataclass(frozen=True, slots=True)
class UpdateCustomerInput:
    # CustomerID identifies the customer.
    customer_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customerId'})
    # FirstName replaces the first name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName replaces the last name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})


setattr(UpdateCustomerInput, '__module__', 'dex_connectors.woocommerce.models')


# DeleteCustomerInput identifies one customer to permanently delete.
@dataclass(frozen=True, slots=True)
class DeleteCustomerInput:
    # CustomerID identifies the customer.
    customer_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customerId'})


setattr(DeleteCustomerInput, '__module__', 'dex_connectors.woocommerce.models')


# ListProductsInput selects one product page.
@dataclass(frozen=True, slots=True)
class ListProductsInput:
    # Page is one-based; zero uses the provider default.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListProductsInput, '__module__', 'dex_connectors.woocommerce.models')


# Product is a minimal public product summary.
@dataclass(frozen=True, slots=True)
class Product:
    # ID is the provider product ID.
    id: int = 0
    # Name is the provider product name.
    name: str = ''
    # SKU is the merchant stock-keeping unit.
    sku: str = ''
    # RegularPrice is a decimal amount in the store currency.
    regular_price: str = ''


setattr(Product, '__module__', 'dex_connectors.woocommerce.models')


# ProductPage contains one page of products.
@dataclass(frozen=True, slots=True)
class ProductPage:
    # Products contains the returned products, possibly none.
    products: tuple[Product, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'products', _replace_nil_slices(self.products, 1))


ProductPage.__annotations__['products'] = tuple[Product, ...] | None
ProductPage.__dataclass_fields__['products'].type = tuple[Product, ...] | None
setattr(ProductPage, '__module__', 'dex_connectors.woocommerce.models')


# GetProductInput identifies one product.
@dataclass(frozen=True, slots=True)
class GetProductInput:
    # ProductID is the numeric provider ID.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})


setattr(GetProductInput, '__module__', 'dex_connectors.woocommerce.models')


# CreateProductInput describes a new simple product.
@dataclass(frozen=True, slots=True)
class CreateProductInput:
    # Name is the displayed product name.
    name: str = ''
    # SKU is a merchant-unique stock-keeping unit.
    sku: str = ''
    # RegularPrice is a decimal amount in the store currency.
    regular_price: str = _dataclass_field(default='', metadata={'dex_json_name': 'regularPrice'})


setattr(CreateProductInput, '__module__', 'dex_connectors.woocommerce.models')


# UpdateProductInput replaces product display and price fields.
@dataclass(frozen=True, slots=True)
class UpdateProductInput:
    # ProductID identifies the product.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})
    # Name is the replacement displayed name.
    name: str = ''
    # RegularPrice is a decimal amount in the store currency.
    regular_price: str = _dataclass_field(default='', metadata={'dex_json_name': 'regularPrice'})


setattr(UpdateProductInput, '__module__', 'dex_connectors.woocommerce.models')


# DeleteProductInput identifies one product to permanently delete.
@dataclass(frozen=True, slots=True)
class DeleteProductInput:
    # ProductID identifies the product.
    product_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'productId'})


setattr(DeleteProductInput, '__module__', 'dex_connectors.woocommerce.models')


# DeleteOrderInput identifies an order to permanently delete.
@dataclass(frozen=True, slots=True)
class DeleteOrderInput:
    # OrderID identifies the order.
    order_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'orderId'})


setattr(DeleteOrderInput, '__module__', 'dex_connectors.woocommerce.models')
