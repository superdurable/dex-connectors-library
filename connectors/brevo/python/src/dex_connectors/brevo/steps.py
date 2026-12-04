# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Step factories from connector.yaml."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import MutationResult as MutationResult
from dex_connectors.sdk import MutationStep as MutationStep
from dex_connectors.sdk import MutationStepConfig as MutationStepConfig
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import (
    StepInput as StepInput,
)
from ._generated.steps import new_create_attribute_step as new_create_attribute_step
from ._generated.steps import new_create_contact_step as new_create_contact_step
from ._generated.steps import (
    new_create_or_update_contact_step as new_create_or_update_contact_step,
)
from ._generated.steps import new_create_sender_step as new_create_sender_step
from ._generated.steps import new_delete_attribute_step as new_delete_attribute_step
from ._generated.steps import new_delete_contact_step as new_delete_contact_step
from ._generated.steps import new_delete_sender_step as new_delete_sender_step
from ._generated.steps import (
    new_get_contact_step as new_get_contact_step,
)
from ._generated.steps import new_list_attributes_step as new_list_attributes_step
from ._generated.steps import new_list_contacts_step as new_list_contacts_step
from ._generated.steps import new_list_senders_step as new_list_senders_step
from ._generated.steps import new_send_email_step as new_send_email_step
from ._generated.steps import new_send_template_email_step as new_send_template_email_step
from ._generated.steps import new_update_attribute_step as new_update_attribute_step
from ._generated.steps import new_update_contact_step as new_update_contact_step
from ._generated.steps import new_update_sender_step as new_update_sender_step
from .connection import Connection as Connection
from .models import Contact as Contact
from .models import ContactWriteResult as ContactWriteResult
from .models import CreateOrUpdateContactInput as CreateOrUpdateContactInput
from .models import GetContactInput as GetContactInput

BranchTarget = TypeVar("BranchTarget")

new_get_contact_step.__doc__ = "Create the typed contact Step; unwired optional outcomes fail the Flow."
new_create_or_update_contact_step.__doc__ = (
    "Create the typed contact upsert Step; unwired optional outcomes fail the Flow."
)
