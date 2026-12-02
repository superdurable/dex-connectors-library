# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import CountOrdersInput as CountOrdersInput
from ._generated.models import CreateOrderInput as CreateOrderInput
from ._generated.models import CreateProductInput as CreateProductInput
from ._generated.models import DeletedOrder as DeletedOrder
from ._generated.models import DeletedProduct as DeletedProduct
from ._generated.models import DeleteOrderInput as DeleteOrderInput
from ._generated.models import DeleteProductInput as DeleteProductInput
from ._generated.models import (
    GetOrderInput as GetOrderInput,
)
from ._generated.models import GetProductInput as GetProductInput
from ._generated.models import (
    ListOrdersInput as ListOrdersInput,
)
from ._generated.models import ListProductsInput as ListProductsInput
from ._generated.models import (
    Order as Order,
)
from ._generated.models import OrderCount as OrderCount
from ._generated.models import OrderLineItem as OrderLineItem
from ._generated.models import OrderPage as OrderPage
from ._generated.models import Product as Product
from ._generated.models import ProductPage as ProductPage
from ._generated.models import UpdateOrderInput as UpdateOrderInput
from ._generated.models import UpdateProductInput as UpdateProductInput

OrderPage.__doc__ = "One page of orders."

GetOrderInput.__doc__ = "Positive Shopify order ID."
ListOrdersInput.__doc__ = "Orders per page; zero uses Shopify's default, at most 250."
Order.__doc__ = (
    "Order identity, display name such as #101, financial status, decimal total text, and currency."
)
