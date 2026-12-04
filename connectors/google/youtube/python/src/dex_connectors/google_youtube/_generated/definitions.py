# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "google-youtube"
PROVIDER = "google"
LIST_CHANNELS_OPERATION_ID = "listChannels"
UPDATE_CHANNEL_OPERATION_ID = "updateChannel"
LIST_VIDEOS_OPERATION_ID = "listVideos"
LIST_VIDEO_CATEGORIES_OPERATION_ID = "listVideoCategories"
RATE_VIDEO_OPERATION_ID = "rateVideo"
DELETE_VIDEO_OPERATION_ID = "deleteVideo"
UPDATE_VIDEO_OPERATION_ID = "updateVideo"
CREATE_PLAYLIST_OPERATION_ID = "createPlaylist"
GET_PLAYLIST_ITEM_OPERATION_ID = "getPlaylistItem"
DELETE_PLAYLIST_ITEM_OPERATION_ID = "deletePlaylistItem"
GET_PLAYLIST_OPERATION_ID = "getPlaylist"
LIST_PLAYLISTS_OPERATION_ID = "listPlaylists"
UPDATE_PLAYLIST_OPERATION_ID = "updatePlaylist"
DELETE_PLAYLIST_OPERATION_ID = "deletePlaylist"
SEARCH_VIDEOS_OPERATION_ID = "searchVideos"
GET_VIDEO_OPERATION_ID = "getVideo"
GET_CHANNEL_OPERATION_ID = "getChannel"
LIST_PLAYLIST_ITEMS_OPERATION_ID = "listPlaylistItems"
ADD_PLAYLIST_ITEM_OPERATION_ID = "addPlaylistItem"
ADDED = "added"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
QUOTA_EXHAUSTED = "quotaExhausted"
RATED = "rated"
SEARCHED = "searched"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_CHANNELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CHANNELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "YouTube confirmed the channel listed result.", False),
        BranchDefinition(NOT_FOUND, "The selected channel is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CHANNEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "YouTube confirmed the channel updated result.", False),
        BranchDefinition(NOT_FOUND, "The selected channel is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_VIDEOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_VIDEOS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "YouTube confirmed the listVideos result.", False),
        BranchDefinition(NOT_FOUND, "The selected video is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_VIDEO_CATEGORIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_VIDEO_CATEGORIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "YouTube confirmed the listVideoCategories result.", False),
        BranchDefinition(NOT_FOUND, "The selected video is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

RATE_VIDEO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RATE_VIDEO_OPERATION_ID),
    (
        BranchDefinition(RATED, "YouTube confirmed the rateVideo result.", False),
        BranchDefinition(NOT_FOUND, "The selected video is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_VIDEO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_VIDEO_OPERATION_ID),
    (
        BranchDefinition(DELETED, "YouTube confirmed the deleteVideo result.", False),
        BranchDefinition(NOT_FOUND, "The selected video is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_VIDEO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_VIDEO_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "YouTube confirmed the updateVideo result.", False),
        BranchDefinition(NOT_FOUND, "The selected video is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_PLAYLIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PLAYLIST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "YouTube confirmed the created playlist.", False),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "A prior create may have succeeded but could not be confirmed.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_PLAYLIST_ITEM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PLAYLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "YouTube confirmed the item found result.", False),
        BranchDefinition(NOT_FOUND, "The item is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_PLAYLIST_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PLAYLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(DELETED, "YouTube confirmed the item deleted result.", False),
        BranchDefinition(NOT_FOUND, "The item is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_PLAYLIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PLAYLIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "YouTube confirmed the getPlaylist result.", False),
        BranchDefinition(NOT_FOUND, "The selected playlist is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PLAYLISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PLAYLISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "YouTube confirmed the listPlaylists result.", False),
        BranchDefinition(NOT_FOUND, "The selected playlist is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PLAYLIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PLAYLIST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "YouTube confirmed the updatePlaylist result.", False),
        BranchDefinition(NOT_FOUND, "The selected playlist is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PLAYLIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PLAYLIST_OPERATION_ID),
    (
        BranchDefinition(DELETED, "YouTube confirmed the deletePlaylist result.", False),
        BranchDefinition(NOT_FOUND, "The selected playlist is not visible.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "YouTube daily quota is exhausted.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_VIDEOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_VIDEOS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "YouTube returned one page of matching videos; the page may be empty.", False),
        BranchDefinition(QUOTA_EXHAUSTED, "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube conclusively rejected the search, such as an invalid parameter, a missing scope, or a revoked grant.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned an invalid or oversized search response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_VIDEO_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VIDEO_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The video exists and the account can see it.", False),
        BranchDefinition(NOT_FOUND, "No visible video has the ID, such as a deleted or private video.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube conclusively rejected the read, such as a missing scope or a revoked grant.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned an invalid or oversized video response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHANNEL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The channel exists and was returned.", False),
        BranchDefinition(NOT_FOUND, "No channel has the ID or handle, or the authorized account has no channel.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube conclusively rejected the read, such as a missing scope or a revoked grant.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned an invalid or oversized channel response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PLAYLIST_ITEMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PLAYLIST_ITEMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "YouTube returned one page of playlist items; the page may be empty.", False),
        BranchDefinition(NOT_FOUND, "No playlist visible to the account has the ID.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube conclusively rejected the listing, such as a private playlist of another account or a revoked grant.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned an invalid or oversized playlist page.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ADD_PLAYLIST_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_PLAYLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(ADDED, "The playlist holds the video, added now or found already present.", False),
        BranchDefinition(NOT_FOUND, "No playlist the account can manage or no visible video has the ID.", True),
        BranchDefinition(QUOTA_EXHAUSTED, "The project's daily YouTube Data API quota is spent; it resets at midnight Pacific Time.", True),
        BranchDefinition(PROVIDER_REJECTED, "YouTube conclusively rejected the insert, such as a playlist of another account, a full playlist, or a revoked grant.", True),
        BranchDefinition(INVALID_RESPONSE, "YouTube returned an invalid or oversized response to the check before any insert.", True),
        BranchDefinition(UNCERTAIN, "An insert may have added the video and cannot be confirmed: the listing does not show it at the send cap, including after an accepted insert with an unusable response, or YouTube refused a resend; check the playlist before adding it again.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
