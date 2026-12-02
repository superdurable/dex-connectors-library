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
from ._generated.steps import new_activate_bounce_step as new_activate_bounce_step
from ._generated.steps import new_bypass_inbound_message_step as new_bypass_inbound_message_step
from ._generated.steps import new_create_suppression_step as new_create_suppression_step
from ._generated.steps import new_create_template_step as new_create_template_step
from ._generated.steps import new_delete_suppression_step as new_delete_suppression_step
from ._generated.steps import new_delete_template_step as new_delete_template_step
from ._generated.steps import new_get_bounce_step as new_get_bounce_step
from ._generated.steps import new_get_inbound_message_details_step as new_get_inbound_message_details_step
from ._generated.steps import (
    new_get_message_details_step as new_get_message_details_step,
)
from ._generated.steps import new_get_template_step as new_get_template_step
from ._generated.steps import new_list_bounces_step as new_list_bounces_step
from ._generated.steps import new_list_inbound_messages_step as new_list_inbound_messages_step
from ._generated.steps import (
    new_list_outbound_messages_step as new_list_outbound_messages_step,
)
from ._generated.steps import new_list_suppressions_step as new_list_suppressions_step
from ._generated.steps import new_list_templates_step as new_list_templates_step
from ._generated.steps import new_retry_inbound_message_step as new_retry_inbound_message_step
from ._generated.steps import new_send_email_step as new_send_email_step
from ._generated.steps import new_send_email_with_template_step as new_send_email_with_template_step
from ._generated.steps import new_update_template_step as new_update_template_step
from .connection import Connection as Connection
from .models import GetMessageDetailsInput as GetMessageDetailsInput
from .models import ListOutboundMessagesInput as ListOutboundMessagesInput
from .models import MessageDetails as MessageDetails
from .models import MessagePage as MessagePage

BranchTarget = TypeVar("BranchTarget")

new_list_outbound_messages_step.__doc__ = (
    "Create the typed outbound message search Step; unwired optional outcomes fail the Flow."
)
new_get_message_details_step.__doc__ = (
    "Create the typed message details Step; unwired optional outcomes fail the Flow."
)
