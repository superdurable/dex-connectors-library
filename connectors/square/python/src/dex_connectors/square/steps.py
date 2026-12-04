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
from ._generated.steps import new_cancel_invoice_step as new_cancel_invoice_step
from ._generated.steps import new_cancel_payment_step as new_cancel_payment_step
from ._generated.steps import new_complete_payment_step as new_complete_payment_step
from ._generated.steps import new_create_customer_step as new_create_customer_step
from ._generated.steps import new_create_invoice_step as new_create_invoice_step
from ._generated.steps import new_create_order_step as new_create_order_step
from ._generated.steps import new_create_payment_step as new_create_payment_step
from ._generated.steps import new_delete_catalog_object_step as new_delete_catalog_object_step
from ._generated.steps import new_delete_customer_step as new_delete_customer_step
from ._generated.steps import new_delete_invoice_step as new_delete_invoice_step
from ._generated.steps import new_get_catalog_object_step as new_get_catalog_object_step
from ._generated.steps import new_get_customer_step as new_get_customer_step
from ._generated.steps import new_get_invoice_step as new_get_invoice_step
from ._generated.steps import new_get_location_step as new_get_location_step
from ._generated.steps import new_get_order_step as new_get_order_step
from ._generated.steps import (
    new_get_payment_step as new_get_payment_step,
)
from ._generated.steps import new_get_refund_step as new_get_refund_step
from ._generated.steps import new_list_catalog_objects_step as new_list_catalog_objects_step
from ._generated.steps import new_list_customers_step as new_list_customers_step
from ._generated.steps import new_list_invoices_step as new_list_invoices_step
from ._generated.steps import new_list_locations_step as new_list_locations_step
from ._generated.steps import (
    new_list_payments_step as new_list_payments_step,
)
from ._generated.steps import new_list_refunds_step as new_list_refunds_step
from ._generated.steps import new_publish_invoice_step as new_publish_invoice_step
from ._generated.steps import new_refund_payment_step as new_refund_payment_step
from ._generated.steps import new_retrieve_inventory_count_step as new_retrieve_inventory_count_step
from ._generated.steps import new_search_catalog_objects_step as new_search_catalog_objects_step
from ._generated.steps import new_search_customers_step as new_search_customers_step
from ._generated.steps import new_search_orders_step as new_search_orders_step
from ._generated.steps import new_set_inventory_physical_count_step as new_set_inventory_physical_count_step
from ._generated.steps import new_update_customer_step as new_update_customer_step
from ._generated.steps import new_update_invoice_step as new_update_invoice_step
from ._generated.steps import new_update_order_step as new_update_order_step
from ._generated.steps import new_update_payment_step as new_update_payment_step
from ._generated.steps import new_upsert_catalog_object_step as new_upsert_catalog_object_step
from .connection import Connection as Connection
from .models import GetPaymentInput as GetPaymentInput
from .models import ListPaymentsInput as ListPaymentsInput
from .models import Payment as Payment
from .models import PaymentPage as PaymentPage

BranchTarget = TypeVar("BranchTarget")

new_list_payments_step.__doc__ = (
    "Create the typed payment page Step; unwired optional outcomes fail the Flow."
)
new_get_payment_step.__doc__ = (
    "Create the typed payment lookup Step; unwired optional outcomes fail the Flow."
)
