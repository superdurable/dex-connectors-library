# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public Buffer models generated from the Go connector."""

from dataclasses import dataclass, field

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.models import ChannelProfile as ChannelProfile
from ._generated.models import ChannelsList as ChannelsList
from ._generated.models import CreateIdeaInput as CreateIdeaInput
from ._generated.models import CreatePostInput as CreatePostInput
from ._generated.models import CreateScheduledPostInput as CreateScheduledPostInput
from ._generated.models import DeletePostInput as DeletePostInput
from ._generated.models import GetChannelInput as GetChannelInput
from ._generated.models import GetPostInput as GetPostInput
from ._generated.models import IdeaProfile as IdeaProfile
from ._generated.models import IdeasPage as IdeasPage
from ._generated.models import ListChannelsInput as ListChannelsInput
from ._generated.models import ListIdeasInput as ListIdeasInput
from ._generated.models import ListOrganizationsInput as ListOrganizationsInput
from ._generated.models import ListPostsInput as ListPostsInput
from ._generated.models import OrganizationIdentity as OrganizationIdentity
from ._generated.models import OrganizationsList as OrganizationsList
from ._generated.models import PostAsset as PostAsset
from ._generated.models import PostDeleteResult as PostDeleteResult
from ._generated.models import PostProfile as PostProfile
from ._generated.models import PostsList as PostsList
from ._generated.models import PublishPostNowInput as PublishPostNowInput


@dataclass(frozen=True, slots=True)
class EditPostInput:
    """Replace a Buffer post's text and optionally its attached media."""

    post_id: str = field(default="", metadata={"dex_json_name": "postId"})
    """Buffer post ID."""
    text: str = ""
    """Replacement text. At least one asset is required when blank."""
    assets: tuple[PostAsset, ...] | None = field(default=None, metadata={"dex_json_omit_default": True})
    """Replacement media. None preserves the attachments and an empty tuple clears them."""
