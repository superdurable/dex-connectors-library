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
from ._generated.steps import new_delete_object_step as new_delete_object_step
from ._generated.steps import new_get_object_step as new_get_object_step
from ._generated.steps import new_list_indices_step as new_list_indices_step
from ._generated.steps import new_partial_update_object_step as new_partial_update_object_step
from ._generated.steps import (
    new_save_object_step as new_save_object_step,
)
from ._generated.steps import (
    new_search_step as new_search_step,
)
from .connection import Connection as Connection
from .models import SavedObject as SavedObject
from .models import SaveObjectInput as SaveObjectInput
from .models import SearchInput as SearchInput
from .models import SearchPage as SearchPage

BranchTarget = TypeVar("BranchTarget")

new_save_object_step.__doc__ = (
    "Create the typed record replacement Step; unwired optional outcomes fail the Flow."
)
new_search_step.__doc__ = "Create the typed index search Step; unwired optional outcomes fail the Flow."
