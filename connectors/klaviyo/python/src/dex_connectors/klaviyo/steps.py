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
from ._generated.steps import (
    new_create_event_step as new_create_event_step,
)
from ._generated.steps import (
    new_get_profile_step as new_get_profile_step,
)
from ._generated.steps import new_list_profiles_step as new_list_profiles_step
from .connection import Connection as Connection
from .models import CreateEventInput as CreateEventInput
from .models import EventAcceptance as EventAcceptance
from .models import GetProfileInput as GetProfileInput
from .models import Profile as Profile

BranchTarget = TypeVar("BranchTarget")

new_get_profile_step.__doc__ = "Create the typed profile Step; unwired optional outcomes fail the Flow."
new_create_event_step.__doc__ = "Create the typed event Step; unwired optional outcomes fail the Flow."
