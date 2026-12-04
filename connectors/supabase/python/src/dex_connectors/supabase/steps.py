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
from ._generated.steps import new_create_row_step as new_create_row_step
from ._generated.steps import new_delete_row_step as new_delete_row_step
from ._generated.steps import new_get_row_step as new_get_row_step
from ._generated.steps import (
    new_select_rows_step as new_select_rows_step,
)
from ._generated.steps import new_update_row_step as new_update_row_step
from ._generated.steps import (
    new_upsert_rows_step as new_upsert_rows_step,
)
from .connection import Connection as Connection
from .models import SelectRowsInput as SelectRowsInput
from .models import SelectRowsOutput as SelectRowsOutput
from .models import UpsertRowsInput as UpsertRowsInput
from .models import UpsertRowsOutput as UpsertRowsOutput

BranchTarget = TypeVar("BranchTarget")

new_upsert_rows_step.__doc__ = "Create the typed row upsert Step; unwired optional outcomes fail the Flow."
new_select_rows_step.__doc__ = "Create the typed row selection Step; unwired optional outcomes fail the Flow."
