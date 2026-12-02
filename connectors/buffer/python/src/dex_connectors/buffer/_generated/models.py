# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# CreateIdeaInput creates an idea in an organization visible to the API key.
@dataclass(frozen=True, slots=True)
class CreateIdeaInput:
    # OrganizationID is returned by ListOrganizations.
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    # Title is the nonempty idea title.
    title: str = ''
    # Text is the nonempty idea body.
    text: str = ''


setattr(CreateIdeaInput, '__module__', 'dex_connectors.buffer.models')


# IdeaProfile contains an idea's identity and text content.
@dataclass(frozen=True, slots=True)
class IdeaProfile:
    # ID is Buffer's idea identifier.
    id: str = ''
    # Title is the idea title.
    title: str = ''
    # Text is the idea body.
    text: str = ''


setattr(IdeaProfile, '__module__', 'dex_connectors.buffer.models')


# ListIdeasInput selects one page of ideas in an organization.
@dataclass(frozen=True, slots=True)
class ListIdeasInput:
    # OrganizationID is returned by ListOrganizations.
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    # First is the page size from 1 to 100; zero uses 20.
    first: int = 0
    # After is an opaque cursor; blank begins at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListIdeasInput, '__module__', 'dex_connectors.buffer.models')


# IdeasPage contains one page of ideas and its next-page cursor.
@dataclass(frozen=True, slots=True)
class IdeasPage:
    # Ideas are the selected idea identities and text.
    ideas: tuple[IdeaProfile, ...] = ()
    # EndCursor is passed as After when HasNextPage is true.
    end_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'endCursor', 'dex_json_omit_default': True})
    # HasNextPage reports whether another page exists.
    has_next_page: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasNextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ideas', _replace_nil_slices(self.ideas, 1))


IdeasPage.__annotations__['ideas'] = tuple[IdeaProfile, ...] | None
IdeasPage.__dataclass_fields__['ideas'].type = tuple[IdeaProfile, ...] | None
setattr(IdeasPage, '__module__', 'dex_connectors.buffer.models')


# ListOrganizationsInput requests organizations available to the API key.
@dataclass(frozen=True, slots=True)
class ListOrganizationsInput:
    pass


setattr(ListOrganizationsInput, '__module__', 'dex_connectors.buffer.models')


# OrganizationIdentity contains one organization ID and name.
@dataclass(frozen=True, slots=True)
class OrganizationIdentity:
    # ID is Buffer's organization identifier.
    id: str = ''
    # Name is the organization display name.
    name: str = ''


setattr(OrganizationIdentity, '__module__', 'dex_connectors.buffer.models')


# OrganizationsList contains the account's organization identities.
@dataclass(frozen=True, slots=True)
class OrganizationsList:
    # Organizations are those visible to the API key.
    organizations: tuple[OrganizationIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'organizations', _replace_nil_slices(self.organizations, 1))


OrganizationsList.__annotations__['organizations'] = tuple[OrganizationIdentity, ...] | None
OrganizationsList.__dataclass_fields__['organizations'].type = tuple[OrganizationIdentity, ...] | None
setattr(OrganizationsList, '__module__', 'dex_connectors.buffer.models')


# ListChannelsInput selects an organization.
@dataclass(frozen=True, slots=True)
class ListChannelsInput:
    # OrganizationID is returned by ListOrganizations.
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})


setattr(ListChannelsInput, '__module__', 'dex_connectors.buffer.models')


# ChannelProfile contains public metadata for one connected channel.
@dataclass(frozen=True, slots=True)
class ChannelProfile:
    # ID is the Buffer channel ID.
    id: str = ''
    # Name is the connected channel name.
    name: str = ''
    # Service is the social platform identifier.
    service: str = ''


setattr(ChannelProfile, '__module__', 'dex_connectors.buffer.models')


# ChannelsList contains the organization's visible channels.
@dataclass(frozen=True, slots=True)
class ChannelsList:
    # Channels are the channel IDs, names, and services.
    channels: tuple[ChannelProfile, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'channels', _replace_nil_slices(self.channels, 1))


ChannelsList.__annotations__['channels'] = tuple[ChannelProfile, ...] | None
ChannelsList.__dataclass_fields__['channels'].type = tuple[ChannelProfile, ...] | None
setattr(ChannelsList, '__module__', 'dex_connectors.buffer.models')


# GetPostInput selects one Buffer post.
@dataclass(frozen=True, slots=True)
class GetPostInput:
    # PostID is returned by create or list operations.
    post_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'postId'})


setattr(GetPostInput, '__module__', 'dex_connectors.buffer.models')


# PostProfile contains a post's selected public fields.
@dataclass(frozen=True, slots=True)
class PostProfile:
    # ID is the Buffer post ID.
    id: str = ''
    # Text is the post's text content.
    text: str = ''
    # ChannelID is the connected channel ID.
    channel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'channelId'})


setattr(PostProfile, '__module__', 'dex_connectors.buffer.models')


# ListPostsInput selects a bounded page of organization posts.
@dataclass(frozen=True, slots=True)
class ListPostsInput:
    # OrganizationID is returned by ListOrganizations.
    organization_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationId'})
    # First is the page size from 1 to 100; zero uses 20.
    first: int = 0
    # After is an opaque cursor; blank begins at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListPostsInput, '__module__', 'dex_connectors.buffer.models')


# PostsList contains one page of posts and a next-page cursor.
@dataclass(frozen=True, slots=True)
class PostsList:
    # Posts are the selected post fields in this page.
    posts: tuple[PostProfile, ...] = ()
    # EndCursor is passed as After to continue when HasNextPage is true.
    end_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'endCursor', 'dex_json_omit_default': True})
    # HasNextPage reports whether another page is available.
    has_next_page: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasNextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'posts', _replace_nil_slices(self.posts, 1))


PostsList.__annotations__['posts'] = tuple[PostProfile, ...] | None
PostsList.__dataclass_fields__['posts'].type = tuple[PostProfile, ...] | None
setattr(PostsList, '__module__', 'dex_connectors.buffer.models')


# PostAsset references one publicly hosted image, video, or document.
@dataclass(frozen=True, slots=True)
class PostAsset:
    # Type is image, video, or document.
    type: str = ''
    # URL is a direct public HTTPS file URL without credentials or a query string.
    url: str = ''
    # ThumbnailURL is optional for images and required for documents.
    thumbnail_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'thumbnailUrl', 'dex_json_omit_default': True})
    # Title is required for documents.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ThumbnailOffsetMs selects a video thumbnail frame in milliseconds.
    thumbnail_offset_ms: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'thumbnailOffsetMs', 'dex_json_omit_default': True})


setattr(PostAsset, '__module__', 'dex_connectors.buffer.models')


# CreatePostInput queues a post with text or public media on a connected channel.
@dataclass(frozen=True, slots=True)
class CreatePostInput:
    # ChannelID is the target channel ID.
    channel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'channelId'})
    # Text is post content; at least one asset is required when blank.
    text: str = ''
    # Assets are publicly hosted images, videos, or documents.
    assets: tuple[PostAsset, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(CreatePostInput, '__module__', 'dex_connectors.buffer.models')


# CreateScheduledPostInput creates a post at a specific UTC time.
@dataclass(frozen=True, slots=True)
class CreateScheduledPostInput:
    # ChannelID is the connected channel ID.
    channel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'channelId'})
    # Text is post content; at least one asset is required when blank.
    text: str = ''
    # Assets are publicly hosted images, videos, or documents.
    assets: tuple[PostAsset, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # DueAt is the publish time as an RFC 3339 timestamp with a UTC offset.
    due_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueAt'})


setattr(CreateScheduledPostInput, '__module__', 'dex_connectors.buffer.models')


# PublishPostNowInput creates a post for immediate publishing.
@dataclass(frozen=True, slots=True)
class PublishPostNowInput:
    # ChannelID is the connected channel ID.
    channel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'channelId'})
    # Text is post content; at least one asset is required when blank.
    text: str = ''
    # Assets are publicly hosted images, videos, or documents.
    assets: tuple[PostAsset, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(PublishPostNowInput, '__module__', 'dex_connectors.buffer.models')


# EditPostInput replaces the text of one Buffer post.
@dataclass(frozen=True, slots=True)
class EditPostInput:
    # PostID is the post to edit.
    post_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'postId'})
    # Text is replacement content; at least one asset is required when blank.
    text: str = ''
    # Assets replace attached media when nonnil.
    assets: tuple[PostAsset, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(EditPostInput, '__module__', 'dex_connectors.buffer.models')


# DeletePostInput selects one post for deletion from Buffer.
@dataclass(frozen=True, slots=True)
class DeletePostInput:
    # PostID is the post to delete.
    post_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'postId'})


setattr(DeletePostInput, '__module__', 'dex_connectors.buffer.models')


# PostDeleteResult identifies the post Buffer deleted.
@dataclass(frozen=True, slots=True)
class PostDeleteResult:
    # ID is the deleted Buffer post ID.
    id: str = ''


setattr(PostDeleteResult, '__module__', 'dex_connectors.buffer.models')


# GetChannelInput selects a connected Buffer channel by opaque ID.
@dataclass(frozen=True, slots=True)
class GetChannelInput:
    # ChannelID is the ID returned by Buffer channel queries.
    channel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'channelId'})


setattr(GetChannelInput, '__module__', 'dex_connectors.buffer.models')
