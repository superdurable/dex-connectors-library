# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Step factories from connector.yaml."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import (
    StepInput as StepInput,
)
from ._generated.steps import new_create_customer_step as new_create_customer_step
from ._generated.steps import new_create_order_step as new_create_order_step
from ._generated.steps import new_create_product_step as new_create_product_step
from ._generated.steps import new_delete_customer_step as new_delete_customer_step
from ._generated.steps import new_delete_order_step as new_delete_order_step
from ._generated.steps import new_delete_product_step as new_delete_product_step
from ._generated.steps import new_get_customer_step as new_get_customer_step
from ._generated.steps import (
    new_get_order_step as new_get_order_step,
)
from ._generated.steps import new_get_product_step as new_get_product_step
from ._generated.steps import new_list_customers_step as new_list_customers_step
from ._generated.steps import (
    new_list_orders_step as new_list_orders_step,
)
from ._generated.steps import new_list_products_step as new_list_products_step
from ._generated.steps import new_update_customer_step as new_update_customer_step
from ._generated.steps import new_update_order_step as new_update_order_step
from ._generated.steps import new_update_product_step as new_update_product_step
from .connection import Connection as Connection
from .models import GetOrderInput as GetOrderInput
from .models import ListOrdersInput as ListOrdersInput
from .models import Order as Order
from .models import OrderPage as OrderPage

BranchTarget = TypeVar("BranchTarget")

new_list_orders_step.__doc__ = "Create the typed order page Step; unwired optional outcomes fail the Flow."
new_get_order_step.__doc__ = "Create the typed order lookup Step; unwired optional outcomes fail the Flow."
