# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import CreateCustomerInput as CreateCustomerInput
from ._generated.models import CreateOrderInput as CreateOrderInput
from ._generated.models import CreateProductInput as CreateProductInput
from ._generated.models import Customer as Customer
from ._generated.models import CustomerPage as CustomerPage
from ._generated.models import DeleteCustomerInput as DeleteCustomerInput
from ._generated.models import DeleteOrderInput as DeleteOrderInput
from ._generated.models import DeleteProductInput as DeleteProductInput
from ._generated.models import GetCustomerInput as GetCustomerInput
from ._generated.models import (
    GetOrderInput as GetOrderInput,
)
from ._generated.models import GetProductInput as GetProductInput
from ._generated.models import ListCustomersInput as ListCustomersInput
from ._generated.models import (
    ListOrdersInput as ListOrdersInput,
)
from ._generated.models import ListProductsInput as ListProductsInput
from ._generated.models import (
    Order as Order,
)
from ._generated.models import OrderLineItem as OrderLineItem
from ._generated.models import OrderPage as OrderPage
from ._generated.models import Product as Product
from ._generated.models import ProductPage as ProductPage
from ._generated.models import UpdateCustomerInput as UpdateCustomerInput
from ._generated.models import UpdateOrderInput as UpdateOrderInput
from ._generated.models import UpdateProductInput as UpdateProductInput

OrderPage.__doc__ = "One page of orders."

ListOrdersInput.__doc__ = (
    "Order page; zero page or per_page uses WooCommerce's default, per_page at most 100."
)
GetOrderInput.__doc__ = "Positive WooCommerce order ID."
Order.__doc__ = "Order identity, status such as processing, decimal total text, and currency code."
