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
from ._generated.steps import new_create_list_step as new_create_list_step
from ._generated.steps import new_delete_contact_step as new_delete_contact_step
from ._generated.steps import new_delete_list_step as new_delete_list_step
from ._generated.steps import new_get_contact_step as new_get_contact_step
from ._generated.steps import new_get_list_step as new_get_list_step
from ._generated.steps import (
    new_get_stats_step as new_get_stats_step,
)
from ._generated.steps import new_list_contacts_step as new_list_contacts_step
from ._generated.steps import new_list_lists_step as new_list_lists_step
from ._generated.steps import (
    new_list_templates_step as new_list_templates_step,
)
from ._generated.steps import new_search_contacts_step as new_search_contacts_step
from ._generated.steps import new_send_mail_step as new_send_mail_step
from ._generated.steps import new_update_list_step as new_update_list_step
from ._generated.steps import new_upsert_contact_step as new_upsert_contact_step
from .connection import Connection as Connection
from .models import GetStatsInput as GetStatsInput
from .models import ListTemplatesInput as ListTemplatesInput
from .models import StatsOutput as StatsOutput
from .models import TemplatesOutput as TemplatesOutput

BranchTarget = TypeVar("BranchTarget")

new_get_stats_step.__doc__ = "Create the typed statistics Step; unwired optional outcomes fail the Flow."
new_list_templates_step.__doc__ = (
    "Create the typed template listing Step; unwired optional outcomes fail the Flow."
)
