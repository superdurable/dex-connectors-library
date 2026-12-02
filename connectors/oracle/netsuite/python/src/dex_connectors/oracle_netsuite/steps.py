# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Operation-specific Oracle NetSuite Step factory."""

from ._generated.steps import new_create_customer_step as new_create_customer_step
from ._generated.steps import new_create_vendor_step as new_create_vendor_step
from ._generated.steps import new_delete_customer_step as new_delete_customer_step
from ._generated.steps import new_delete_vendor_step as new_delete_vendor_step
from ._generated.steps import new_get_customer_step as new_get_customer_step
from ._generated.steps import new_get_vendor_step as new_get_vendor_step
from ._generated.steps import new_list_customers_step as new_list_customers_step
from ._generated.steps import new_list_vendors_step as new_list_vendors_step
from ._generated.steps import new_update_customer_step as new_update_customer_step
from ._generated.steps import new_update_vendor_step as new_update_vendor_step
