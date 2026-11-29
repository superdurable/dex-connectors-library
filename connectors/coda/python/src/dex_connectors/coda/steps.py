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
from ._generated.steps import new_get_doc_step as new_get_doc_step
from ._generated.steps import (
    new_get_row_step as new_get_row_step,
)
from ._generated.steps import new_get_table_step as new_get_table_step
from ._generated.steps import new_list_columns_step as new_list_columns_step
from ._generated.steps import new_list_docs_step as new_list_docs_step
from ._generated.steps import (
    new_list_rows_step as new_list_rows_step,
)
from ._generated.steps import new_list_tables_step as new_list_tables_step
from .connection import Connection as Connection
from .models import GetRowInput as GetRowInput
from .models import GetRowOutput as GetRowOutput
from .models import ListRowsInput as ListRowsInput
from .models import ListRowsOutput as ListRowsOutput

BranchTarget = TypeVar("BranchTarget")

new_list_rows_step.__doc__ = "Create the typed listRows Step; unwired optional outcomes fail the Flow."
new_get_row_step.__doc__ = "Create the typed getRow Step; unwired optional outcomes fail the Flow."
