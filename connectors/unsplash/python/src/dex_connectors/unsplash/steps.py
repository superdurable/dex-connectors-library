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
from ._generated.steps import new_get_collection_step as new_get_collection_step
from ._generated.steps import (
    new_get_photo_step as new_get_photo_step,
)
from ._generated.steps import new_get_random_photo_step as new_get_random_photo_step
from ._generated.steps import new_get_topic_step as new_get_topic_step
from ._generated.steps import new_get_user_step as new_get_user_step
from ._generated.steps import new_list_collection_photos_step as new_list_collection_photos_step
from ._generated.steps import new_list_collections_step as new_list_collections_step
from ._generated.steps import new_list_photos_step as new_list_photos_step
from ._generated.steps import new_list_topic_photos_step as new_list_topic_photos_step
from ._generated.steps import new_list_topics_step as new_list_topics_step
from ._generated.steps import new_list_user_photos_step as new_list_user_photos_step
from ._generated.steps import new_search_collections_step as new_search_collections_step
from ._generated.steps import (
    new_search_photos_step as new_search_photos_step,
)
from ._generated.steps import new_search_users_step as new_search_users_step
from ._generated.steps import new_track_photo_download_step as new_track_photo_download_step
from .connection import Connection as Connection
from .models import GetPhotoInput as GetPhotoInput
from .models import Photo as Photo
from .models import PhotoPage as PhotoPage
from .models import SearchPhotosInput as SearchPhotosInput

BranchTarget = TypeVar("BranchTarget")

new_search_photos_step.__doc__ = (
    "Create the typed photo search Step; unwired optional outcomes fail the Flow."
)
new_get_photo_step.__doc__ = "Create the typed photo Step; unwired optional outcomes fail the Flow."
