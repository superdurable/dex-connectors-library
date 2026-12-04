# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ChannelProfile, ChannelsList, CreateIdeaInput, CreatePostInput, CreateScheduledPostInput, DeletePostInput, EditPostInput, GetChannelInput, GetPostInput, IdeaProfile, IdeasPage, ListChannelsInput, ListIdeasInput, ListOrganizationsInput, ListPostsInput, OrganizationIdentity, OrganizationsList, PostAsset, PostDeleteResult, PostProfile, PostsList, PublishPostNowInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_IDEA_DEFINITION, CREATE_POST_DEFINITION, CREATE_SCHEDULED_POST_DEFINITION, DEFECT, DELETED, DELETE_POST_DEFINITION, EDIT_POST_DEFINITION, FOUND, GET_CHANNEL_DEFINITION, GET_POST_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CHANNELS_DEFINITION, LIST_IDEAS_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_POSTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUBLISH_POST_NOW_DEFINITION, UNCERTAIN, UPDATED

def create_idea_created(value: IdeaProfile, failure: Failure | None = None) -> Case[IdeaProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_idea_created, '__module__', "dex_connectors.buffer.buffermock")

def create_idea_provider_rejected(value: IdeaProfile, failure: Failure | None = None) -> Case[IdeaProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_idea_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def create_idea_uncertain(value: IdeaProfile, failure: Failure) -> Case[IdeaProfile]:
    return Case.uncertain(value, failure)

setattr(create_idea_uncertain, '__module__', "dex_connectors.buffer.buffermock")

def create_idea_defect(value: IdeaProfile, failure: Failure | None = None) -> Case[IdeaProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_idea_defect, '__module__', "dex_connectors.buffer.buffermock")

def create_idea_retry(failure: Failure, after_seconds: float = 0) -> Case[IdeaProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_idea_retry, '__module__', "dex_connectors.buffer.buffermock")

def create_idea_created_default() -> Case[IdeaProfile]:
    return Case.branch_result(CREATED, IdeaProfile(id='idea-1', title='Sample idea', text='Sample text'))

setattr(create_idea_created_default, '__module__', "dex_connectors.buffer.buffermock")

def list_ideas_listed(value: IdeasPage, failure: Failure | None = None) -> Case[IdeasPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ideas_listed, '__module__', "dex_connectors.buffer.buffermock")

def list_ideas_provider_rejected(value: IdeasPage, failure: Failure | None = None) -> Case[IdeasPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ideas_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def list_ideas_invalid_response(value: IdeasPage, failure: Failure | None = None) -> Case[IdeasPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ideas_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def list_ideas_defect(value: IdeasPage, failure: Failure | None = None) -> Case[IdeasPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ideas_defect, '__module__', "dex_connectors.buffer.buffermock")

def list_ideas_retry(failure: Failure, after_seconds: float = 0) -> Case[IdeasPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ideas_retry, '__module__', "dex_connectors.buffer.buffermock")

def list_ideas_listed_default() -> Case[IdeasPage]:
    return Case.branch_result(LISTED, IdeasPage(ideas=(IdeaProfile(id='idea-1', title='Sample idea', text='Sample text'),), end_cursor='cursor-1', has_next_page=False))

setattr(list_ideas_listed_default, '__module__', "dex_connectors.buffer.buffermock")

def list_organizations_listed(value: OrganizationsList, failure: Failure | None = None) -> Case[OrganizationsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_organizations_listed, '__module__', "dex_connectors.buffer.buffermock")

def list_organizations_provider_rejected(value: OrganizationsList, failure: Failure | None = None) -> Case[OrganizationsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_organizations_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def list_organizations_invalid_response(value: OrganizationsList, failure: Failure | None = None) -> Case[OrganizationsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_organizations_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def list_organizations_defect(value: OrganizationsList, failure: Failure | None = None) -> Case[OrganizationsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_organizations_defect, '__module__', "dex_connectors.buffer.buffermock")

def list_organizations_retry(failure: Failure, after_seconds: float = 0) -> Case[OrganizationsList]:
    return Case.retry(failure, after_seconds)

setattr(list_organizations_retry, '__module__', "dex_connectors.buffer.buffermock")

def list_organizations_listed_default() -> Case[OrganizationsList]:
    return Case.branch_result(LISTED, OrganizationsList(organizations=(OrganizationIdentity(id='org-1', name='Example Organization'),)))

setattr(list_organizations_listed_default, '__module__', "dex_connectors.buffer.buffermock")

def list_channels_listed(value: ChannelsList, failure: Failure | None = None) -> Case[ChannelsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_channels_listed, '__module__', "dex_connectors.buffer.buffermock")

def list_channels_provider_rejected(value: ChannelsList, failure: Failure | None = None) -> Case[ChannelsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_channels_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def list_channels_invalid_response(value: ChannelsList, failure: Failure | None = None) -> Case[ChannelsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_channels_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def list_channels_defect(value: ChannelsList, failure: Failure | None = None) -> Case[ChannelsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_channels_defect, '__module__', "dex_connectors.buffer.buffermock")

def list_channels_retry(failure: Failure, after_seconds: float = 0) -> Case[ChannelsList]:
    return Case.retry(failure, after_seconds)

setattr(list_channels_retry, '__module__', "dex_connectors.buffer.buffermock")

def list_channels_listed_default() -> Case[ChannelsList]:
    return Case.branch_result(LISTED, ChannelsList(channels=(ChannelProfile(id='channel-1', name='Example Channel', service='instagram'),)))

setattr(list_channels_listed_default, '__module__', "dex_connectors.buffer.buffermock")

def get_post_found(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_post_found, '__module__', "dex_connectors.buffer.buffermock")

def get_post_not_found(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_post_not_found, '__module__', "dex_connectors.buffer.buffermock")

def get_post_provider_rejected(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_post_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def get_post_invalid_response(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_post_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def get_post_defect(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_post_defect, '__module__', "dex_connectors.buffer.buffermock")

def get_post_retry(failure: Failure, after_seconds: float = 0) -> Case[PostProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_post_retry, '__module__', "dex_connectors.buffer.buffermock")

def get_post_found_default() -> Case[PostProfile]:
    return Case.branch_result(FOUND, PostProfile(id='post-1', text='Sample post', channel_id='channel-1'))

setattr(get_post_found_default, '__module__', "dex_connectors.buffer.buffermock")

def list_posts_listed(value: PostsList, failure: Failure | None = None) -> Case[PostsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_posts_listed, '__module__', "dex_connectors.buffer.buffermock")

def list_posts_provider_rejected(value: PostsList, failure: Failure | None = None) -> Case[PostsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_posts_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def list_posts_invalid_response(value: PostsList, failure: Failure | None = None) -> Case[PostsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_posts_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def list_posts_defect(value: PostsList, failure: Failure | None = None) -> Case[PostsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_posts_defect, '__module__', "dex_connectors.buffer.buffermock")

def list_posts_retry(failure: Failure, after_seconds: float = 0) -> Case[PostsList]:
    return Case.retry(failure, after_seconds)

setattr(list_posts_retry, '__module__', "dex_connectors.buffer.buffermock")

def list_posts_listed_default() -> Case[PostsList]:
    return Case.branch_result(LISTED, PostsList(posts=(PostProfile(id='post-1', text='Sample post', channel_id='channel-1'),), end_cursor='cursor-1', has_next_page=False))

setattr(list_posts_listed_default, '__module__', "dex_connectors.buffer.buffermock")

def create_post_created(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_post_created, '__module__', "dex_connectors.buffer.buffermock")

def create_post_provider_rejected(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_post_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def create_post_uncertain(value: PostProfile, failure: Failure) -> Case[PostProfile]:
    return Case.uncertain(value, failure)

setattr(create_post_uncertain, '__module__', "dex_connectors.buffer.buffermock")

def create_post_defect(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_post_defect, '__module__', "dex_connectors.buffer.buffermock")

def create_post_retry(failure: Failure, after_seconds: float = 0) -> Case[PostProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_post_retry, '__module__', "dex_connectors.buffer.buffermock")

def create_post_created_default() -> Case[PostProfile]:
    return Case.branch_result(CREATED, PostProfile(id='post-1', text='Sample post', channel_id='channel-1'))

setattr(create_post_created_default, '__module__', "dex_connectors.buffer.buffermock")

def create_scheduled_post_created(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_scheduled_post_created, '__module__', "dex_connectors.buffer.buffermock")

def create_scheduled_post_provider_rejected(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_scheduled_post_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def create_scheduled_post_uncertain(value: PostProfile, failure: Failure) -> Case[PostProfile]:
    return Case.uncertain(value, failure)

setattr(create_scheduled_post_uncertain, '__module__', "dex_connectors.buffer.buffermock")

def create_scheduled_post_defect(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_scheduled_post_defect, '__module__', "dex_connectors.buffer.buffermock")

def create_scheduled_post_retry(failure: Failure, after_seconds: float = 0) -> Case[PostProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_scheduled_post_retry, '__module__', "dex_connectors.buffer.buffermock")

def create_scheduled_post_created_default() -> Case[PostProfile]:
    return Case.branch_result(CREATED, PostProfile(id='post-2', text='Scheduled post', channel_id='channel-1'))

setattr(create_scheduled_post_created_default, '__module__', "dex_connectors.buffer.buffermock")

def publish_post_now_created(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(publish_post_now_created, '__module__', "dex_connectors.buffer.buffermock")

def publish_post_now_provider_rejected(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_post_now_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def publish_post_now_uncertain(value: PostProfile, failure: Failure) -> Case[PostProfile]:
    return Case.uncertain(value, failure)

setattr(publish_post_now_uncertain, '__module__', "dex_connectors.buffer.buffermock")

def publish_post_now_defect(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_post_now_defect, '__module__', "dex_connectors.buffer.buffermock")

def publish_post_now_retry(failure: Failure, after_seconds: float = 0) -> Case[PostProfile]:
    return Case.retry(failure, after_seconds)

setattr(publish_post_now_retry, '__module__', "dex_connectors.buffer.buffermock")

def publish_post_now_created_default() -> Case[PostProfile]:
    return Case.branch_result(CREATED, PostProfile(id='post-3', text='Published post', channel_id='channel-1'))

setattr(publish_post_now_created_default, '__module__', "dex_connectors.buffer.buffermock")

def edit_post_updated(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(edit_post_updated, '__module__', "dex_connectors.buffer.buffermock")

def edit_post_provider_rejected(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(edit_post_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def edit_post_invalid_response(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(edit_post_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def edit_post_defect(value: PostProfile, failure: Failure | None = None) -> Case[PostProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(edit_post_defect, '__module__', "dex_connectors.buffer.buffermock")

def edit_post_retry(failure: Failure, after_seconds: float = 0) -> Case[PostProfile]:
    return Case.retry(failure, after_seconds)

setattr(edit_post_retry, '__module__', "dex_connectors.buffer.buffermock")

def edit_post_updated_default() -> Case[PostProfile]:
    return Case.branch_result(UPDATED, PostProfile(id='post-1', text='Updated post', channel_id='channel-1'))

setattr(edit_post_updated_default, '__module__', "dex_connectors.buffer.buffermock")

def delete_post_deleted(value: PostDeleteResult, failure: Failure | None = None) -> Case[PostDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_post_deleted, '__module__', "dex_connectors.buffer.buffermock")

def delete_post_provider_rejected(value: PostDeleteResult, failure: Failure | None = None) -> Case[PostDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_post_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def delete_post_invalid_response(value: PostDeleteResult, failure: Failure | None = None) -> Case[PostDeleteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_post_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def delete_post_defect(value: PostDeleteResult, failure: Failure | None = None) -> Case[PostDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_post_defect, '__module__', "dex_connectors.buffer.buffermock")

def delete_post_retry(failure: Failure, after_seconds: float = 0) -> Case[PostDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_post_retry, '__module__', "dex_connectors.buffer.buffermock")

def delete_post_deleted_default() -> Case[PostDeleteResult]:
    return Case.branch_result(DELETED, PostDeleteResult(id='post-1'))

setattr(delete_post_deleted_default, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_found(value: ChannelProfile, failure: Failure | None = None) -> Case[ChannelProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_channel_found, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_not_found(value: ChannelProfile, failure: Failure | None = None) -> Case[ChannelProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_channel_not_found, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_provider_rejected(value: ChannelProfile, failure: Failure | None = None) -> Case[ChannelProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_channel_provider_rejected, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_invalid_response(value: ChannelProfile, failure: Failure | None = None) -> Case[ChannelProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_channel_invalid_response, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_defect(value: ChannelProfile, failure: Failure | None = None) -> Case[ChannelProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_channel_defect, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[ChannelProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_channel_retry, '__module__', "dex_connectors.buffer.buffermock")

def get_channel_found_default() -> Case[ChannelProfile]:
    return Case.branch_result(FOUND, ChannelProfile(id='channel-1', name='Example Channel', service='instagram'))

setattr(get_channel_found_default, '__module__', "dex_connectors.buffer.buffermock")


class Mock:

    def __init__(self, connection_name: str = "buffer") -> None:
        self.create_idea_script: Mutation[CreateIdeaInput, IdeaProfile] = Mutation(CREATE_IDEA_DEFINITION)
        self.create_idea_script.default(create_idea_created_default())
        self.list_ideas_script: Query[ListIdeasInput, IdeasPage] = Query(LIST_IDEAS_DEFINITION)
        self.list_ideas_script.default(list_ideas_listed_default())
        self.list_organizations_script: Query[ListOrganizationsInput, OrganizationsList] = Query(LIST_ORGANIZATIONS_DEFINITION)
        self.list_organizations_script.default(list_organizations_listed_default())
        self.list_channels_script: Query[ListChannelsInput, ChannelsList] = Query(LIST_CHANNELS_DEFINITION)
        self.list_channels_script.default(list_channels_listed_default())
        self.get_post_script: Query[GetPostInput, PostProfile] = Query(GET_POST_DEFINITION)
        self.get_post_script.default(get_post_found_default())
        self.list_posts_script: Query[ListPostsInput, PostsList] = Query(LIST_POSTS_DEFINITION)
        self.list_posts_script.default(list_posts_listed_default())
        self.create_post_script: Mutation[CreatePostInput, PostProfile] = Mutation(CREATE_POST_DEFINITION)
        self.create_post_script.default(create_post_created_default())
        self.create_scheduled_post_script: Mutation[CreateScheduledPostInput, PostProfile] = Mutation(CREATE_SCHEDULED_POST_DEFINITION)
        self.create_scheduled_post_script.default(create_scheduled_post_created_default())
        self.publish_post_now_script: Mutation[PublishPostNowInput, PostProfile] = Mutation(PUBLISH_POST_NOW_DEFINITION)
        self.publish_post_now_script.default(publish_post_now_created_default())
        self.edit_post_script: Mutation[EditPostInput, PostProfile] = Mutation(EDIT_POST_DEFINITION)
        self.edit_post_script.default(edit_post_updated_default())
        self.delete_post_script: Mutation[DeletePostInput, PostDeleteResult] = Mutation(DELETE_POST_DEFINITION)
        self.delete_post_script.default(delete_post_deleted_default())
        self.get_channel_script: Query[GetChannelInput, ChannelProfile] = Query(GET_CHANNEL_DEFINITION)
        self.get_channel_script.default(get_channel_found_default())
        self._connection = new_connection_with_operations(
            create_idea=self.create_idea_script,
            list_ideas=self.list_ideas_script,
            list_organizations=self.list_organizations_script,
            list_channels=self.list_channels_script,
            get_post=self.get_post_script,
            list_posts=self.list_posts_script,
            create_post=self.create_post_script,
            create_scheduled_post=self.create_scheduled_post_script,
            publish_post_now=self.publish_post_now_script,
            edit_post=self.edit_post_script,
            delete_post=self.delete_post_script,
            get_channel=self.get_channel_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.buffer.buffermock")

__all__ = [
    "Mock",
    "create_idea_created",
    "create_idea_provider_rejected",
    "create_idea_uncertain",
    "create_idea_defect",
    "create_idea_retry",
    "create_idea_created_default",
    "list_ideas_listed",
    "list_ideas_provider_rejected",
    "list_ideas_invalid_response",
    "list_ideas_defect",
    "list_ideas_retry",
    "list_ideas_listed_default",
    "list_organizations_listed",
    "list_organizations_provider_rejected",
    "list_organizations_invalid_response",
    "list_organizations_defect",
    "list_organizations_retry",
    "list_organizations_listed_default",
    "list_channels_listed",
    "list_channels_provider_rejected",
    "list_channels_invalid_response",
    "list_channels_defect",
    "list_channels_retry",
    "list_channels_listed_default",
    "get_post_found",
    "get_post_not_found",
    "get_post_provider_rejected",
    "get_post_invalid_response",
    "get_post_defect",
    "get_post_retry",
    "get_post_found_default",
    "list_posts_listed",
    "list_posts_provider_rejected",
    "list_posts_invalid_response",
    "list_posts_defect",
    "list_posts_retry",
    "list_posts_listed_default",
    "create_post_created",
    "create_post_provider_rejected",
    "create_post_uncertain",
    "create_post_defect",
    "create_post_retry",
    "create_post_created_default",
    "create_scheduled_post_created",
    "create_scheduled_post_provider_rejected",
    "create_scheduled_post_uncertain",
    "create_scheduled_post_defect",
    "create_scheduled_post_retry",
    "create_scheduled_post_created_default",
    "publish_post_now_created",
    "publish_post_now_provider_rejected",
    "publish_post_now_uncertain",
    "publish_post_now_defect",
    "publish_post_now_retry",
    "publish_post_now_created_default",
    "edit_post_updated",
    "edit_post_provider_rejected",
    "edit_post_invalid_response",
    "edit_post_defect",
    "edit_post_retry",
    "edit_post_updated_default",
    "delete_post_deleted",
    "delete_post_provider_rejected",
    "delete_post_invalid_response",
    "delete_post_defect",
    "delete_post_retry",
    "delete_post_deleted_default",
    "get_channel_found",
    "get_channel_not_found",
    "get_channel_provider_rejected",
    "get_channel_invalid_response",
    "get_channel_defect",
    "get_channel_retry",
    "get_channel_found_default",
]
