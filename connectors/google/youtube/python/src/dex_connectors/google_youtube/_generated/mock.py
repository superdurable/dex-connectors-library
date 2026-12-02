# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AddPlaylistItemInput, AddedPlaylistItem, Channel, ChannelIdentity, ChannelsPage, CreatePlaylistInput, DeletedPlaylist, DeletedPlaylistItem, DeletedVideo, GetChannelInput, GetPlaylistInput, GetVideoInput, ListChannelsInput, ListPlaylistItemsInput, ListPlaylistsInput, ListVideoCategoriesInput, ListVideosInput, Playlist, PlaylistItem, PlaylistItemIDInput, PlaylistItemPage, PlaylistsPage, RateVideoInput, RatedVideo, SearchVideosInput, UpdateChannelInput, UpdatePlaylistInput, UpdateVideoInput, UpdatedChannelDescription, UpdatedVideo, Video, VideoCategoriesPage, VideoCategory, VideoSearchPage, VideoSearchResult, VideosPage
from .definitions import CONNECTOR_ID, PROVIDER, ADDED, ADD_PLAYLIST_ITEM_DEFINITION, CREATED, CREATE_PLAYLIST_DEFINITION, DEFECT, DELETED, DELETE_PLAYLIST_DEFINITION, DELETE_PLAYLIST_ITEM_DEFINITION, DELETE_VIDEO_DEFINITION, FOUND, GET_CHANNEL_DEFINITION, GET_PLAYLIST_DEFINITION, GET_PLAYLIST_ITEM_DEFINITION, GET_VIDEO_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CHANNELS_DEFINITION, LIST_PLAYLISTS_DEFINITION, LIST_PLAYLIST_ITEMS_DEFINITION, LIST_VIDEOS_DEFINITION, LIST_VIDEO_CATEGORIES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, QUOTA_EXHAUSTED, RATED, RATE_VIDEO_DEFINITION, SEARCHED, SEARCH_VIDEOS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CHANNEL_DEFINITION, UPDATE_PLAYLIST_DEFINITION, UPDATE_VIDEO_DEFINITION

def list_channels_listed(value: ChannelsPage, failure: Failure | None = None) -> Case[ChannelsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_channels_listed, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_not_found(value: ChannelsPage, failure: Failure | None = None) -> Case[ChannelsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_channels_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_quota_exhausted(value: ChannelsPage, failure: Failure | None = None) -> Case[ChannelsPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(list_channels_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_provider_rejected(value: ChannelsPage, failure: Failure | None = None) -> Case[ChannelsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_channels_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_invalid_response(value: ChannelsPage, failure: Failure | None = None) -> Case[ChannelsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_channels_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_defect(value: ChannelsPage, failure: Failure | None = None) -> Case[ChannelsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_channels_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_retry(failure: Failure, after_seconds: float = 0) -> Case[ChannelsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_channels_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_channels_listed_default() -> Case[ChannelsPage]:
    return Case.branch_result(LISTED, ChannelsPage(channels=(ChannelIdentity(id='UC1234567890123456789012', title='Compiler Lab', description='Compiler tutorials'),), next_page_token=''))

setattr(list_channels_listed_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_updated(value: UpdatedChannelDescription, failure: Failure | None = None) -> Case[UpdatedChannelDescription]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_channel_updated, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_not_found(value: UpdatedChannelDescription, failure: Failure | None = None) -> Case[UpdatedChannelDescription]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_channel_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_quota_exhausted(value: UpdatedChannelDescription, failure: Failure | None = None) -> Case[UpdatedChannelDescription]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(update_channel_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_provider_rejected(value: UpdatedChannelDescription, failure: Failure | None = None) -> Case[UpdatedChannelDescription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_channel_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_invalid_response(value: UpdatedChannelDescription, failure: Failure | None = None) -> Case[UpdatedChannelDescription]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_channel_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_defect(value: UpdatedChannelDescription, failure: Failure | None = None) -> Case[UpdatedChannelDescription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_channel_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedChannelDescription]:
    return Case.retry(failure, after_seconds)

setattr(update_channel_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_channel_updated_default() -> Case[UpdatedChannelDescription]:
    return Case.branch_result(UPDATED, UpdatedChannelDescription(id='UC1234567890123456789012', description='Updated compiler tutorials'))

setattr(update_channel_updated_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_listed(value: VideosPage, failure: Failure | None = None) -> Case[VideosPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_videos_listed, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_not_found(value: VideosPage, failure: Failure | None = None) -> Case[VideosPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_videos_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_quota_exhausted(value: VideosPage, failure: Failure | None = None) -> Case[VideosPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(list_videos_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_provider_rejected(value: VideosPage, failure: Failure | None = None) -> Case[VideosPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_videos_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_invalid_response(value: VideosPage, failure: Failure | None = None) -> Case[VideosPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_videos_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_defect(value: VideosPage, failure: Failure | None = None) -> Case[VideosPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_videos_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_retry(failure: Failure, after_seconds: float = 0) -> Case[VideosPage]:
    return Case.retry(failure, after_seconds)

setattr(list_videos_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_videos_listed_default() -> Case[VideosPage]:
    return Case.branch_result(LISTED, VideosPage(videos=(Video(id='AbCdEfGhI12', channel_id='UC1234567890123456789012', channel_title='Compiler Lab', title='Compiler release walkthrough', description='A short compiler tour', published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00')), privacy_status='public'),), next_page_token=''))

setattr(list_videos_listed_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_listed(value: VideoCategoriesPage, failure: Failure | None = None) -> Case[VideoCategoriesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_video_categories_listed, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_not_found(value: VideoCategoriesPage, failure: Failure | None = None) -> Case[VideoCategoriesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_video_categories_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_quota_exhausted(value: VideoCategoriesPage, failure: Failure | None = None) -> Case[VideoCategoriesPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(list_video_categories_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_provider_rejected(value: VideoCategoriesPage, failure: Failure | None = None) -> Case[VideoCategoriesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_video_categories_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_invalid_response(value: VideoCategoriesPage, failure: Failure | None = None) -> Case[VideoCategoriesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_video_categories_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_defect(value: VideoCategoriesPage, failure: Failure | None = None) -> Case[VideoCategoriesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_video_categories_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_retry(failure: Failure, after_seconds: float = 0) -> Case[VideoCategoriesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_video_categories_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_video_categories_listed_default() -> Case[VideoCategoriesPage]:
    return Case.branch_result(LISTED, VideoCategoriesPage(categories=(VideoCategory(id='27', title='Education', assignable=True),)))

setattr(list_video_categories_listed_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_rated(value: RatedVideo, failure: Failure | None = None) -> Case[RatedVideo]:
    return Case.branch_result(RATED, value, failure)

setattr(rate_video_rated, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_not_found(value: RatedVideo, failure: Failure | None = None) -> Case[RatedVideo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(rate_video_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_quota_exhausted(value: RatedVideo, failure: Failure | None = None) -> Case[RatedVideo]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(rate_video_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_provider_rejected(value: RatedVideo, failure: Failure | None = None) -> Case[RatedVideo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(rate_video_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_invalid_response(value: RatedVideo, failure: Failure | None = None) -> Case[RatedVideo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(rate_video_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_defect(value: RatedVideo, failure: Failure | None = None) -> Case[RatedVideo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(rate_video_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_retry(failure: Failure, after_seconds: float = 0) -> Case[RatedVideo]:
    return Case.retry(failure, after_seconds)

setattr(rate_video_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def rate_video_rated_default() -> Case[RatedVideo]:
    return Case.branch_result(RATED, RatedVideo(video_id='AbCdEfGhI12', rating='like'))

setattr(rate_video_rated_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_deleted(value: DeletedVideo, failure: Failure | None = None) -> Case[DeletedVideo]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_video_deleted, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_not_found(value: DeletedVideo, failure: Failure | None = None) -> Case[DeletedVideo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_video_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_quota_exhausted(value: DeletedVideo, failure: Failure | None = None) -> Case[DeletedVideo]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(delete_video_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_provider_rejected(value: DeletedVideo, failure: Failure | None = None) -> Case[DeletedVideo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_video_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_invalid_response(value: DeletedVideo, failure: Failure | None = None) -> Case[DeletedVideo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_video_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_defect(value: DeletedVideo, failure: Failure | None = None) -> Case[DeletedVideo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_video_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedVideo]:
    return Case.retry(failure, after_seconds)

setattr(delete_video_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_video_deleted_default() -> Case[DeletedVideo]:
    return Case.branch_result(DELETED, DeletedVideo(video_id='AbCdEfGhI12'))

setattr(delete_video_deleted_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_updated(value: UpdatedVideo, failure: Failure | None = None) -> Case[UpdatedVideo]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_video_updated, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_not_found(value: UpdatedVideo, failure: Failure | None = None) -> Case[UpdatedVideo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_video_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_quota_exhausted(value: UpdatedVideo, failure: Failure | None = None) -> Case[UpdatedVideo]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(update_video_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_provider_rejected(value: UpdatedVideo, failure: Failure | None = None) -> Case[UpdatedVideo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_video_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_invalid_response(value: UpdatedVideo, failure: Failure | None = None) -> Case[UpdatedVideo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_video_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_defect(value: UpdatedVideo, failure: Failure | None = None) -> Case[UpdatedVideo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_video_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedVideo]:
    return Case.retry(failure, after_seconds)

setattr(update_video_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_video_updated_default() -> Case[UpdatedVideo]:
    return Case.branch_result(UPDATED, UpdatedVideo(video_id='AbCdEfGhI12', title='Updated walkthrough', description='A short compiler tour', category_id='27', privacy_status='public'))

setattr(update_video_updated_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_created(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_playlist_created, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_quota_exhausted(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(create_playlist_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_provider_rejected(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_playlist_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_uncertain(value: Playlist, failure: Failure) -> Case[Playlist]:
    return Case.uncertain(value, failure)

setattr(create_playlist_uncertain, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_defect(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_playlist_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_retry(failure: Failure, after_seconds: float = 0) -> Case[Playlist]:
    return Case.retry(failure, after_seconds)

setattr(create_playlist_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def create_playlist_created_default() -> Case[Playlist]:
    return Case.branch_result(CREATED, Playlist(id='PLcurated123', title='Compiler picks', description='Curated videos', privacy_status='private'))

setattr(create_playlist_created_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_found(value: PlaylistItem, failure: Failure | None = None) -> Case[PlaylistItem]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_playlist_item_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_not_found(value: PlaylistItem, failure: Failure | None = None) -> Case[PlaylistItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_playlist_item_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_quota_exhausted(value: PlaylistItem, failure: Failure | None = None) -> Case[PlaylistItem]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(get_playlist_item_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_provider_rejected(value: PlaylistItem, failure: Failure | None = None) -> Case[PlaylistItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_playlist_item_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_invalid_response(value: PlaylistItem, failure: Failure | None = None) -> Case[PlaylistItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_playlist_item_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_defect(value: PlaylistItem, failure: Failure | None = None) -> Case[PlaylistItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_playlist_item_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistItem]:
    return Case.retry(failure, after_seconds)

setattr(get_playlist_item_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_item_found_default() -> Case[PlaylistItem]:
    return Case.branch_result(FOUND, PlaylistItem(id='PLITEM001', playlist_id='PLcurated123', video_id='AbCdEfGhI12', title='Compiler release walkthrough', position=0, added_at=datetime.fromisoformat("2026-10-26T10:00:00Z".replace('Z', '+00:00')), video_published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00'))))

setattr(get_playlist_item_found_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_deleted(value: DeletedPlaylistItem, failure: Failure | None = None) -> Case[DeletedPlaylistItem]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_playlist_item_deleted, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_not_found(value: DeletedPlaylistItem, failure: Failure | None = None) -> Case[DeletedPlaylistItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_playlist_item_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_quota_exhausted(value: DeletedPlaylistItem, failure: Failure | None = None) -> Case[DeletedPlaylistItem]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(delete_playlist_item_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_provider_rejected(value: DeletedPlaylistItem, failure: Failure | None = None) -> Case[DeletedPlaylistItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_playlist_item_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_invalid_response(value: DeletedPlaylistItem, failure: Failure | None = None) -> Case[DeletedPlaylistItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_playlist_item_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_defect(value: DeletedPlaylistItem, failure: Failure | None = None) -> Case[DeletedPlaylistItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_playlist_item_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedPlaylistItem]:
    return Case.retry(failure, after_seconds)

setattr(delete_playlist_item_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_item_deleted_default() -> Case[DeletedPlaylistItem]:
    return Case.branch_result(DELETED, DeletedPlaylistItem(playlist_item_id='PLITEM001'))

setattr(delete_playlist_item_deleted_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_found(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_playlist_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_not_found(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_playlist_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_quota_exhausted(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(get_playlist_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_provider_rejected(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_playlist_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_invalid_response(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_playlist_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_defect(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_playlist_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_retry(failure: Failure, after_seconds: float = 0) -> Case[Playlist]:
    return Case.retry(failure, after_seconds)

setattr(get_playlist_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_playlist_found_default() -> Case[Playlist]:
    return Case.branch_result(FOUND, Playlist(id='PLcurated123', title='Compiler picks', description='Curated videos', privacy_status='private'))

setattr(get_playlist_found_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_listed(value: PlaylistsPage, failure: Failure | None = None) -> Case[PlaylistsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_playlists_listed, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_not_found(value: PlaylistsPage, failure: Failure | None = None) -> Case[PlaylistsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_playlists_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_quota_exhausted(value: PlaylistsPage, failure: Failure | None = None) -> Case[PlaylistsPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(list_playlists_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_provider_rejected(value: PlaylistsPage, failure: Failure | None = None) -> Case[PlaylistsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_playlists_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_invalid_response(value: PlaylistsPage, failure: Failure | None = None) -> Case[PlaylistsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_playlists_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_defect(value: PlaylistsPage, failure: Failure | None = None) -> Case[PlaylistsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_playlists_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_playlists_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlists_listed_default() -> Case[PlaylistsPage]:
    return Case.branch_result(LISTED, PlaylistsPage(playlists=(Playlist(id='PLcurated123', title='Compiler picks', description='Curated videos', privacy_status='private'),), next_page_token=''))

setattr(list_playlists_listed_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_updated(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_playlist_updated, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_not_found(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_playlist_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_quota_exhausted(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(update_playlist_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_provider_rejected(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_playlist_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_invalid_response(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_playlist_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_defect(value: Playlist, failure: Failure | None = None) -> Case[Playlist]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_playlist_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_retry(failure: Failure, after_seconds: float = 0) -> Case[Playlist]:
    return Case.retry(failure, after_seconds)

setattr(update_playlist_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def update_playlist_updated_default() -> Case[Playlist]:
    return Case.branch_result(UPDATED, Playlist(id='PLcurated123', title='Updated picks', description='Curated videos', privacy_status='private'))

setattr(update_playlist_updated_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_deleted(value: DeletedPlaylist, failure: Failure | None = None) -> Case[DeletedPlaylist]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_playlist_deleted, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_not_found(value: DeletedPlaylist, failure: Failure | None = None) -> Case[DeletedPlaylist]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_playlist_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_quota_exhausted(value: DeletedPlaylist, failure: Failure | None = None) -> Case[DeletedPlaylist]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(delete_playlist_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_provider_rejected(value: DeletedPlaylist, failure: Failure | None = None) -> Case[DeletedPlaylist]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_playlist_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_invalid_response(value: DeletedPlaylist, failure: Failure | None = None) -> Case[DeletedPlaylist]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_playlist_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_defect(value: DeletedPlaylist, failure: Failure | None = None) -> Case[DeletedPlaylist]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_playlist_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedPlaylist]:
    return Case.retry(failure, after_seconds)

setattr(delete_playlist_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def delete_playlist_deleted_default() -> Case[DeletedPlaylist]:
    return Case.branch_result(DELETED, DeletedPlaylist(playlist_id='PLcurated123'))

setattr(delete_playlist_deleted_default, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_searched(value: VideoSearchPage, failure: Failure | None = None) -> Case[VideoSearchPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_videos_searched, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_quota_exhausted(value: VideoSearchPage, failure: Failure | None = None) -> Case[VideoSearchPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(search_videos_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_provider_rejected(value: VideoSearchPage, failure: Failure | None = None) -> Case[VideoSearchPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_videos_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_invalid_response(value: VideoSearchPage, failure: Failure | None = None) -> Case[VideoSearchPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_videos_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_defect(value: VideoSearchPage, failure: Failure | None = None) -> Case[VideoSearchPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_videos_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_retry(failure: Failure, after_seconds: float = 0) -> Case[VideoSearchPage]:
    return Case.retry(failure, after_seconds)

setattr(search_videos_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_matching_compiler_video() -> Case[VideoSearchPage]:
    return Case.paged(SEARCHED, (VideoSearchPage(results=(VideoSearchResult(video_id='AbCdEfGhI12', channel_id='UC1234567890123456789012', channel_title='Compiler Lab', title='Compiler release walkthrough', description='A short compiler tour', published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00'))),), next_page_token='compiler-search-2', total_results=2), VideoSearchPage(results=(VideoSearchResult(video_id='AbCdEfGhI12', channel_id='UC1234567890123456789012', channel_title='Compiler Lab', title='Compiler release walkthrough', description='A short compiler tour', published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00'))), VideoSearchResult(video_id='ZxCvBnMaS34', channel_id='UC1234567890123456789012', channel_title='Compiler Lab', title='Compiler setup tips', description='A setup guide', published_at=datetime.fromisoformat("2026-10-10T10:00:00Z".replace('Z', '+00:00')))), next_page_token='compiler-search-3', total_results=2), VideoSearchPage(results=(), total_results=2)))

setattr(search_videos_matching_compiler_video, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_quota_exhausted_failure() -> Case[VideoSearchPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, VideoSearchPage(), Failure(FailureKind.QUOTA_EXHAUSTED, CONNECTOR_ID, "searchVideos", "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time."))

setattr(search_videos_quota_exhausted_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def search_videos_provider_rejected_failure() -> Case[VideoSearchPage]:
    return Case.branch_result(PROVIDER_REJECTED, VideoSearchPage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "searchVideos", "YouTube denied the request."))

setattr(search_videos_provider_rejected_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_found(value: Video, failure: Failure | None = None) -> Case[Video]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_video_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_not_found(value: Video, failure: Failure | None = None) -> Case[Video]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_video_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_quota_exhausted(value: Video, failure: Failure | None = None) -> Case[Video]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(get_video_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_provider_rejected(value: Video, failure: Failure | None = None) -> Case[Video]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_video_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_invalid_response(value: Video, failure: Failure | None = None) -> Case[Video]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_video_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_defect(value: Video, failure: Failure | None = None) -> Case[Video]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_video_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_retry(failure: Failure, after_seconds: float = 0) -> Case[Video]:
    return Case.retry(failure, after_seconds)

setattr(get_video_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_compiler_video() -> Case[Video]:
    return Case.branch_result(FOUND, Video(id='AbCdEfGhI12', channel_id='UC1234567890123456789012', channel_title='Compiler Lab', title='Compiler release walkthrough', description='A short compiler tour', published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00')), duration='PT4M13S', privacy_status='public', view_count=1200))

setattr(get_video_compiler_video, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_not_found_failure() -> Case[Video]:
    return Case.branch_result(NOT_FOUND, Video(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getVideo", "No visible video has the ID, such as a deleted or private video."))

setattr(get_video_not_found_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_quota_exhausted_failure() -> Case[Video]:
    return Case.branch_result(QUOTA_EXHAUSTED, Video(), Failure(FailureKind.QUOTA_EXHAUSTED, CONNECTOR_ID, "getVideo", "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time."))

setattr(get_video_quota_exhausted_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_video_provider_rejected_failure() -> Case[Video]:
    return Case.branch_result(PROVIDER_REJECTED, Video(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getVideo", "YouTube denied the request."))

setattr(get_video_provider_rejected_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_found(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_channel_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_not_found(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_channel_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_quota_exhausted(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(get_channel_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_provider_rejected(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_channel_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_invalid_response(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_channel_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_defect(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_channel_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[Channel]:
    return Case.retry(failure, after_seconds)

setattr(get_channel_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_compiler_channel() -> Case[Channel]:
    return Case.branch_result(FOUND, Channel(id='UC1234567890123456789012', title='Compiler Lab', description='Compiler tutorials', custom_url='@CompilerLab', published_at=datetime.fromisoformat("2020-01-01T00:00:00Z".replace('Z', '+00:00')), uploads_playlist_id='UU1234567890123456789012', video_count=42))

setattr(get_channel_compiler_channel, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_not_found_failure() -> Case[Channel]:
    return Case.branch_result(NOT_FOUND, Channel(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getChannel", "No channel has the ID or handle, or the authorized account has no channel."))

setattr(get_channel_not_found_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_quota_exhausted_failure() -> Case[Channel]:
    return Case.branch_result(QUOTA_EXHAUSTED, Channel(), Failure(FailureKind.QUOTA_EXHAUSTED, CONNECTOR_ID, "getChannel", "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time."))

setattr(get_channel_quota_exhausted_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def get_channel_provider_rejected_failure() -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, Channel(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getChannel", "YouTube denied the request."))

setattr(get_channel_provider_rejected_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_listed(value: PlaylistItemPage, failure: Failure | None = None) -> Case[PlaylistItemPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_playlist_items_listed, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_not_found(value: PlaylistItemPage, failure: Failure | None = None) -> Case[PlaylistItemPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_playlist_items_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_quota_exhausted(value: PlaylistItemPage, failure: Failure | None = None) -> Case[PlaylistItemPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(list_playlist_items_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_provider_rejected(value: PlaylistItemPage, failure: Failure | None = None) -> Case[PlaylistItemPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_playlist_items_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_invalid_response(value: PlaylistItemPage, failure: Failure | None = None) -> Case[PlaylistItemPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_playlist_items_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_defect(value: PlaylistItemPage, failure: Failure | None = None) -> Case[PlaylistItemPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_playlist_items_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistItemPage]:
    return Case.retry(failure, after_seconds)

setattr(list_playlist_items_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_curated_video() -> Case[PlaylistItemPage]:
    return Case.paged(LISTED, (PlaylistItemPage(items=(PlaylistItem(id='PLITEM001', playlist_id='PLcurated123', video_id='AbCdEfGhI12', title='Compiler release walkthrough', position=0, added_at=datetime.fromisoformat("2026-10-26T10:00:00Z".replace('Z', '+00:00')), video_published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00'))),), next_page_token='curated-items-2', total_results=1), PlaylistItemPage(items=(PlaylistItem(id='PLITEM001', playlist_id='PLcurated123', video_id='AbCdEfGhI12', title='Compiler release walkthrough', position=0, added_at=datetime.fromisoformat("2026-10-26T10:00:00Z".replace('Z', '+00:00')), video_published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00'))),), next_page_token='curated-items-3', total_results=1), PlaylistItemPage(items=(), total_results=1)))

setattr(list_playlist_items_curated_video, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_not_found_failure() -> Case[PlaylistItemPage]:
    return Case.branch_result(NOT_FOUND, PlaylistItemPage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listPlaylistItems", "No playlist visible to the account has the ID."))

setattr(list_playlist_items_not_found_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_quota_exhausted_failure() -> Case[PlaylistItemPage]:
    return Case.branch_result(QUOTA_EXHAUSTED, PlaylistItemPage(), Failure(FailureKind.QUOTA_EXHAUSTED, CONNECTOR_ID, "listPlaylistItems", "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time."))

setattr(list_playlist_items_quota_exhausted_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def list_playlist_items_provider_rejected_failure() -> Case[PlaylistItemPage]:
    return Case.branch_result(PROVIDER_REJECTED, PlaylistItemPage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listPlaylistItems", "YouTube denied the request."))

setattr(list_playlist_items_provider_rejected_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_added(value: AddedPlaylistItem, failure: Failure | None = None) -> Case[AddedPlaylistItem]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_playlist_item_added, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_not_found(value: AddedPlaylistItem, failure: Failure | None = None) -> Case[AddedPlaylistItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_playlist_item_not_found, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_quota_exhausted(value: AddedPlaylistItem, failure: Failure | None = None) -> Case[AddedPlaylistItem]:
    return Case.branch_result(QUOTA_EXHAUSTED, value, failure)

setattr(add_playlist_item_quota_exhausted, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_provider_rejected(value: AddedPlaylistItem, failure: Failure | None = None) -> Case[AddedPlaylistItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_playlist_item_provider_rejected, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_invalid_response(value: AddedPlaylistItem, failure: Failure | None = None) -> Case[AddedPlaylistItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(add_playlist_item_invalid_response, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_uncertain(value: AddedPlaylistItem, failure: Failure) -> Case[AddedPlaylistItem]:
    return Case.uncertain(value, failure)

setattr(add_playlist_item_uncertain, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_defect(value: AddedPlaylistItem, failure: Failure | None = None) -> Case[AddedPlaylistItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_playlist_item_defect, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_retry(failure: Failure, after_seconds: float = 0) -> Case[AddedPlaylistItem]:
    return Case.retry(failure, after_seconds)

setattr(add_playlist_item_retry, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_compiler_video_added() -> Case[AddedPlaylistItem]:
    return Case.branch_result(ADDED, AddedPlaylistItem(item=PlaylistItem(id='PLITEM001', playlist_id='PLcurated123', video_id='AbCdEfGhI12', title='Compiler release walkthrough', position=0, added_at=datetime.fromisoformat("2026-10-26T10:00:00Z".replace('Z', '+00:00')), video_published_at=datetime.fromisoformat("2026-10-20T10:00:00Z".replace('Z', '+00:00'))), was_already_present=False))

setattr(add_playlist_item_compiler_video_added, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_not_found_failure() -> Case[AddedPlaylistItem]:
    return Case.branch_result(NOT_FOUND, AddedPlaylistItem(item=PlaylistItem()), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "addPlaylistItem", "No playlist the account can manage or no visible video has the ID."))

setattr(add_playlist_item_not_found_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_quota_exhausted_failure() -> Case[AddedPlaylistItem]:
    return Case.branch_result(QUOTA_EXHAUSTED, AddedPlaylistItem(item=PlaylistItem()), Failure(FailureKind.QUOTA_EXHAUSTED, CONNECTOR_ID, "addPlaylistItem", "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time."))

setattr(add_playlist_item_quota_exhausted_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_provider_rejected_failure() -> Case[AddedPlaylistItem]:
    return Case.branch_result(PROVIDER_REJECTED, AddedPlaylistItem(item=PlaylistItem()), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "addPlaylistItem", "YouTube denied the request."))

setattr(add_playlist_item_provider_rejected_failure, '__module__', "dex_connectors.google_youtube.youtubemock")

def add_playlist_item_insert_outcome_unknown() -> Case[AddedPlaylistItem]:
    return Case.uncertain(AddedPlaylistItem(item=PlaylistItem()), Failure(FailureKind.TRANSPORT, CONNECTOR_ID, "addPlaylistItem", "An earlier attempt may have added the video, and the playlist listing does not show it yet; check the playlist before adding the video again."))

setattr(add_playlist_item_insert_outcome_unknown, '__module__', "dex_connectors.google_youtube.youtubemock")


class Mock:

    def __init__(self, connection_name: str = "google-youtube") -> None:
        self.list_channels_script: Query[ListChannelsInput, ChannelsPage] = Query(LIST_CHANNELS_DEFINITION)
        self.list_channels_script.default(list_channels_listed_default())
        self.update_channel_script: Mutation[UpdateChannelInput, UpdatedChannelDescription] = Mutation(UPDATE_CHANNEL_DEFINITION)
        self.update_channel_script.default(update_channel_updated_default())
        self.list_videos_script: Query[ListVideosInput, VideosPage] = Query(LIST_VIDEOS_DEFINITION)
        self.list_videos_script.default(list_videos_listed_default())
        self.list_video_categories_script: Query[ListVideoCategoriesInput, VideoCategoriesPage] = Query(LIST_VIDEO_CATEGORIES_DEFINITION)
        self.list_video_categories_script.default(list_video_categories_listed_default())
        self.rate_video_script: Mutation[RateVideoInput, RatedVideo] = Mutation(RATE_VIDEO_DEFINITION)
        self.rate_video_script.default(rate_video_rated_default())
        self.delete_video_script: Mutation[GetVideoInput, DeletedVideo] = Mutation(DELETE_VIDEO_DEFINITION)
        self.delete_video_script.default(delete_video_deleted_default())
        self.update_video_script: Mutation[UpdateVideoInput, UpdatedVideo] = Mutation(UPDATE_VIDEO_DEFINITION)
        self.update_video_script.default(update_video_updated_default())
        self.create_playlist_script: Mutation[CreatePlaylistInput, Playlist] = Mutation(CREATE_PLAYLIST_DEFINITION)
        self.create_playlist_script.default(create_playlist_created_default())
        self.get_playlist_item_script: Query[PlaylistItemIDInput, PlaylistItem] = Query(GET_PLAYLIST_ITEM_DEFINITION)
        self.get_playlist_item_script.default(get_playlist_item_found_default())
        self.delete_playlist_item_script: Mutation[PlaylistItemIDInput, DeletedPlaylistItem] = Mutation(DELETE_PLAYLIST_ITEM_DEFINITION)
        self.delete_playlist_item_script.default(delete_playlist_item_deleted_default())
        self.get_playlist_script: Query[GetPlaylistInput, Playlist] = Query(GET_PLAYLIST_DEFINITION)
        self.get_playlist_script.default(get_playlist_found_default())
        self.list_playlists_script: Query[ListPlaylistsInput, PlaylistsPage] = Query(LIST_PLAYLISTS_DEFINITION)
        self.list_playlists_script.default(list_playlists_listed_default())
        self.update_playlist_script: Mutation[UpdatePlaylistInput, Playlist] = Mutation(UPDATE_PLAYLIST_DEFINITION)
        self.update_playlist_script.default(update_playlist_updated_default())
        self.delete_playlist_script: Mutation[GetPlaylistInput, DeletedPlaylist] = Mutation(DELETE_PLAYLIST_DEFINITION)
        self.delete_playlist_script.default(delete_playlist_deleted_default())
        self.search_videos_script: Query[SearchVideosInput, VideoSearchPage] = Query(SEARCH_VIDEOS_DEFINITION)
        self.search_videos_script.default(search_videos_matching_compiler_video())
        self.get_video_script: Query[GetVideoInput, Video] = Query(GET_VIDEO_DEFINITION)
        self.get_video_script.default(get_video_compiler_video())
        self.get_channel_script: Query[GetChannelInput, Channel] = Query(GET_CHANNEL_DEFINITION)
        self.get_channel_script.default(get_channel_compiler_channel())
        self.list_playlist_items_script: Query[ListPlaylistItemsInput, PlaylistItemPage] = Query(LIST_PLAYLIST_ITEMS_DEFINITION)
        self.list_playlist_items_script.default(list_playlist_items_curated_video())
        self.add_playlist_item_script: Mutation[AddPlaylistItemInput, AddedPlaylistItem] = Mutation(ADD_PLAYLIST_ITEM_DEFINITION)
        self.add_playlist_item_script.default(add_playlist_item_compiler_video_added())
        self._connection = new_connection_with_operations(
            list_channels=self.list_channels_script,
            update_channel=self.update_channel_script,
            list_videos=self.list_videos_script,
            list_video_categories=self.list_video_categories_script,
            rate_video=self.rate_video_script,
            delete_video=self.delete_video_script,
            update_video=self.update_video_script,
            create_playlist=self.create_playlist_script,
            get_playlist_item=self.get_playlist_item_script,
            delete_playlist_item=self.delete_playlist_item_script,
            get_playlist=self.get_playlist_script,
            list_playlists=self.list_playlists_script,
            update_playlist=self.update_playlist_script,
            delete_playlist=self.delete_playlist_script,
            search_videos=self.search_videos_script,
            get_video=self.get_video_script,
            get_channel=self.get_channel_script,
            list_playlist_items=self.list_playlist_items_script,
            add_playlist_item=self.add_playlist_item_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_youtube.youtubemock")

__all__ = [
    "Mock",
    "list_channels_listed",
    "list_channels_not_found",
    "list_channels_quota_exhausted",
    "list_channels_provider_rejected",
    "list_channels_invalid_response",
    "list_channels_defect",
    "list_channels_retry",
    "list_channels_listed_default",
    "update_channel_updated",
    "update_channel_not_found",
    "update_channel_quota_exhausted",
    "update_channel_provider_rejected",
    "update_channel_invalid_response",
    "update_channel_defect",
    "update_channel_retry",
    "update_channel_updated_default",
    "list_videos_listed",
    "list_videos_not_found",
    "list_videos_quota_exhausted",
    "list_videos_provider_rejected",
    "list_videos_invalid_response",
    "list_videos_defect",
    "list_videos_retry",
    "list_videos_listed_default",
    "list_video_categories_listed",
    "list_video_categories_not_found",
    "list_video_categories_quota_exhausted",
    "list_video_categories_provider_rejected",
    "list_video_categories_invalid_response",
    "list_video_categories_defect",
    "list_video_categories_retry",
    "list_video_categories_listed_default",
    "rate_video_rated",
    "rate_video_not_found",
    "rate_video_quota_exhausted",
    "rate_video_provider_rejected",
    "rate_video_invalid_response",
    "rate_video_defect",
    "rate_video_retry",
    "rate_video_rated_default",
    "delete_video_deleted",
    "delete_video_not_found",
    "delete_video_quota_exhausted",
    "delete_video_provider_rejected",
    "delete_video_invalid_response",
    "delete_video_defect",
    "delete_video_retry",
    "delete_video_deleted_default",
    "update_video_updated",
    "update_video_not_found",
    "update_video_quota_exhausted",
    "update_video_provider_rejected",
    "update_video_invalid_response",
    "update_video_defect",
    "update_video_retry",
    "update_video_updated_default",
    "create_playlist_created",
    "create_playlist_quota_exhausted",
    "create_playlist_provider_rejected",
    "create_playlist_uncertain",
    "create_playlist_defect",
    "create_playlist_retry",
    "create_playlist_created_default",
    "get_playlist_item_found",
    "get_playlist_item_not_found",
    "get_playlist_item_quota_exhausted",
    "get_playlist_item_provider_rejected",
    "get_playlist_item_invalid_response",
    "get_playlist_item_defect",
    "get_playlist_item_retry",
    "get_playlist_item_found_default",
    "delete_playlist_item_deleted",
    "delete_playlist_item_not_found",
    "delete_playlist_item_quota_exhausted",
    "delete_playlist_item_provider_rejected",
    "delete_playlist_item_invalid_response",
    "delete_playlist_item_defect",
    "delete_playlist_item_retry",
    "delete_playlist_item_deleted_default",
    "get_playlist_found",
    "get_playlist_not_found",
    "get_playlist_quota_exhausted",
    "get_playlist_provider_rejected",
    "get_playlist_invalid_response",
    "get_playlist_defect",
    "get_playlist_retry",
    "get_playlist_found_default",
    "list_playlists_listed",
    "list_playlists_not_found",
    "list_playlists_quota_exhausted",
    "list_playlists_provider_rejected",
    "list_playlists_invalid_response",
    "list_playlists_defect",
    "list_playlists_retry",
    "list_playlists_listed_default",
    "update_playlist_updated",
    "update_playlist_not_found",
    "update_playlist_quota_exhausted",
    "update_playlist_provider_rejected",
    "update_playlist_invalid_response",
    "update_playlist_defect",
    "update_playlist_retry",
    "update_playlist_updated_default",
    "delete_playlist_deleted",
    "delete_playlist_not_found",
    "delete_playlist_quota_exhausted",
    "delete_playlist_provider_rejected",
    "delete_playlist_invalid_response",
    "delete_playlist_defect",
    "delete_playlist_retry",
    "delete_playlist_deleted_default",
    "search_videos_searched",
    "search_videos_quota_exhausted",
    "search_videos_provider_rejected",
    "search_videos_invalid_response",
    "search_videos_defect",
    "search_videos_retry",
    "search_videos_matching_compiler_video",
    "search_videos_quota_exhausted_failure",
    "search_videos_provider_rejected_failure",
    "get_video_found",
    "get_video_not_found",
    "get_video_quota_exhausted",
    "get_video_provider_rejected",
    "get_video_invalid_response",
    "get_video_defect",
    "get_video_retry",
    "get_video_compiler_video",
    "get_video_not_found_failure",
    "get_video_quota_exhausted_failure",
    "get_video_provider_rejected_failure",
    "get_channel_found",
    "get_channel_not_found",
    "get_channel_quota_exhausted",
    "get_channel_provider_rejected",
    "get_channel_invalid_response",
    "get_channel_defect",
    "get_channel_retry",
    "get_channel_compiler_channel",
    "get_channel_not_found_failure",
    "get_channel_quota_exhausted_failure",
    "get_channel_provider_rejected_failure",
    "list_playlist_items_listed",
    "list_playlist_items_not_found",
    "list_playlist_items_quota_exhausted",
    "list_playlist_items_provider_rejected",
    "list_playlist_items_invalid_response",
    "list_playlist_items_defect",
    "list_playlist_items_retry",
    "list_playlist_items_curated_video",
    "list_playlist_items_not_found_failure",
    "list_playlist_items_quota_exhausted_failure",
    "list_playlist_items_provider_rejected_failure",
    "add_playlist_item_added",
    "add_playlist_item_not_found",
    "add_playlist_item_quota_exhausted",
    "add_playlist_item_provider_rejected",
    "add_playlist_item_invalid_response",
    "add_playlist_item_uncertain",
    "add_playlist_item_defect",
    "add_playlist_item_retry",
    "add_playlist_item_compiler_video_added",
    "add_playlist_item_not_found_failure",
    "add_playlist_item_quota_exhausted_failure",
    "add_playlist_item_provider_rejected_failure",
    "add_playlist_item_insert_outcome_unknown",
]
