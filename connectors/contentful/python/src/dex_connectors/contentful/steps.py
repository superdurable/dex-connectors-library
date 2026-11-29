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
from ._generated.steps import new_get_asset_step as new_get_asset_step
from ._generated.steps import new_get_content_type_step as new_get_content_type_step
from ._generated.steps import (
    new_get_entry_step as new_get_entry_step,
)
from ._generated.steps import new_get_space_step as new_get_space_step
from ._generated.steps import new_list_assets_step as new_list_assets_step
from ._generated.steps import new_list_content_types_step as new_list_content_types_step
from ._generated.steps import (
    new_list_entries_step as new_list_entries_step,
)
from ._generated.steps import new_list_locales_step as new_list_locales_step
from .connection import Connection as Connection
from .models import GetEntryInput as GetEntryInput
from .models import GetEntryOutput as GetEntryOutput
from .models import ListEntriesInput as ListEntriesInput
from .models import ListEntriesOutput as ListEntriesOutput

BranchTarget = TypeVar("BranchTarget")

new_get_entry_step.__doc__ = "Create the typed getEntry Step; unwired optional outcomes fail the Flow."
new_list_entries_step.__doc__ = "Create the typed listEntries Step; unwired optional outcomes fail the Flow."
