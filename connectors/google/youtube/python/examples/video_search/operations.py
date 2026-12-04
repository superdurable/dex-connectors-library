# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable YouTube channel, video, and playlist Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_youtube import (
    ChannelsPage,
    Connection,
    CreatePlaylistInput,
    DeletedPlaylist,
    DeletedPlaylistItem,
    DeletedVideo,
    GetPlaylistInput,
    GetVideoInput,
    ListChannelsInput,
    ListPlaylistsInput,
    ListVideoCategoriesInput,
    ListVideosInput,
    Playlist,
    PlaylistItem,
    PlaylistItemIDInput,
    PlaylistsPage,
    RatedVideo,
    RateVideoInput,
    UpdateChannelInput,
    UpdatedChannelDescription,
    UpdatedVideo,
    UpdatePlaylistInput,
    UpdateVideoInput,
    VideoCategoriesPage,
    VideosPage,
    new_create_playlist_step,
    new_delete_playlist_item_step,
    new_delete_playlist_step,
    new_delete_video_step,
    new_get_playlist_item_step,
    new_get_playlist_step,
    new_list_channels_step,
    new_list_playlists_step,
    new_list_video_categories_step,
    new_list_videos_step,
    new_rate_video_step,
    new_update_channel_step,
    new_update_playlist_step,
    new_update_video_step,
)

CONNECTION_NAME = "youtube-playlist-curator"


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the listed result."
class _ListChannelsCompleted(dex.Step[QueryResult[ChannelsPage]]):
    def get_step_type(self) -> str:
        return "YouTubeListChannelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChannelsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListChannelsFlow(dex.Flow[ListChannelsInput]):
    """List channels owned by the connected account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListChannelsCompleted()
        self._operation = new_list_channels_step(
            step_type="YouTubeListChannels",
            step_input_type=ListChannelsInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "List channels owned by the connected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeListChannelsPython"

    def get_steps(self) -> dex.StepList[ListChannelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the updated result."
class _UpdateChannelCompleted(dex.Step[MutationResult[UpdatedChannelDescription]]):
    def get_step_type(self) -> str:
        return "YouTubeUpdateChannelCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[UpdatedChannelDescription]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateChannelFlow(dex.Flow[UpdateChannelInput]):
    """Replace a channel description and preserve the other branding settings."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateChannelCompleted()
        self._operation = new_update_channel_step(
            step_type="YouTubeUpdateChannel",
            step_input_type=UpdateChannelInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Replace a channel description and preserve the other branding settings.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeUpdateChannelPython"

    def get_steps(self) -> dex.StepList[UpdateChannelInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the listed result."
class _ListVideosCompleted(dex.Step[QueryResult[VideosPage]]):
    def get_step_type(self) -> str:
        return "YouTubeListVideosCompleted"

    def execute(self, context: dex.Context, input: QueryResult[VideosPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListVideosFlow(dex.Flow[ListVideosInput]):
    """Read a page of popular videos for one region."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListVideosCompleted()
        self._operation = new_list_videos_step(
            step_type="YouTubeListVideos",
            step_input_type=ListVideosInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Read a page of popular videos for one region.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeListVideosPython"

    def get_steps(self) -> dex.StepList[ListVideosInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the listed result."
class _ListVideoCategoriesCompleted(dex.Step[QueryResult[VideoCategoriesPage]]):
    def get_step_type(self) -> str:
        return "YouTubeListVideoCategoriesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[VideoCategoriesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListVideoCategoriesFlow(dex.Flow[ListVideoCategoriesInput]):
    """List video categories available in one region."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListVideoCategoriesCompleted()
        self._operation = new_list_video_categories_step(
            step_type="YouTubeListVideoCategories",
            step_input_type=ListVideoCategoriesInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "List video categories available in one region.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeListVideoCategoriesPython"

    def get_steps(self) -> dex.StepList[ListVideoCategoriesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the rated result."
class _RateVideoCompleted(dex.Step[MutationResult[RatedVideo]]):
    def get_step_type(self) -> str:
        return "YouTubeRateVideoCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RatedVideo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RateVideoFlow(dex.Flow[RateVideoInput]):
    """Set or clear the connected account rating for one video."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RateVideoCompleted()
        self._operation = new_rate_video_step(
            step_type="YouTubeRateVideo",
            step_input_type=RateVideoInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Set or clear the connected account rating for one video.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            rated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeRateVideoPython"

    def get_steps(self) -> dex.StepList[RateVideoInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the deleted result."
class _DeleteVideoCompleted(dex.Step[MutationResult[DeletedVideo]]):
    def get_step_type(self) -> str:
        return "YouTubeDeleteVideoCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedVideo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteVideoFlow(dex.Flow[GetVideoInput]):
    """Delete one video owned by the connected channel."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteVideoCompleted()
        self._operation = new_delete_video_step(
            step_type="YouTubeDeleteVideo",
            step_input_type=GetVideoInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Delete one video owned by the connected channel.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeDeleteVideoPython"

    def get_steps(self) -> dex.StepList[GetVideoInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the updated result."
class _UpdateVideoCompleted(dex.Step[MutationResult[UpdatedVideo]]):
    def get_step_type(self) -> str:
        return "YouTubeUpdateVideoCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedVideo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateVideoFlow(dex.Flow[UpdateVideoInput]):
    """Replace the editable snippet fields and privacy setting of one video."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateVideoCompleted()
        self._operation = new_update_video_step(
            step_type="YouTubeUpdateVideo",
            step_input_type=UpdateVideoInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Replace the editable snippet fields and privacy setting of one video.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeUpdateVideoPython"

    def get_steps(self) -> dex.StepList[UpdateVideoInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the created result."
class _CreatePlaylistCompleted(dex.Step[MutationResult[Playlist]]):
    def get_step_type(self) -> str:
        return "YouTubeCreatePlaylistCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Playlist]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePlaylistFlow(dex.Flow[CreatePlaylistInput]):
    """Create an owned playlist and reconcile ambiguous responses before resending."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePlaylistCompleted()
        self._operation = new_create_playlist_step(
            step_type="YouTubeCreatePlaylist",
            step_input_type=CreatePlaylistInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Create an owned playlist and reconcile ambiguous responses before resending.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeCreatePlaylistPython"

    def get_steps(self) -> dex.StepList[CreatePlaylistInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the found result."
class _GetPlaylistItemCompleted(dex.Step[QueryResult[PlaylistItem]]):
    def get_step_type(self) -> str:
        return "YouTubeGetPlaylistItemCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PlaylistItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPlaylistItemFlow(dex.Flow[PlaylistItemIDInput]):
    """Read one playlist item by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPlaylistItemCompleted()
        self._operation = new_get_playlist_item_step(
            step_type="YouTubeGetPlaylistItem",
            step_input_type=PlaylistItemIDInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Read one playlist item by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeGetPlaylistItemPython"

    def get_steps(self) -> dex.StepList[PlaylistItemIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the deleted result."
class _DeletePlaylistItemCompleted(dex.Step[MutationResult[DeletedPlaylistItem]]):
    def get_step_type(self) -> str:
        return "YouTubeDeletePlaylistItemCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedPlaylistItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePlaylistItemFlow(dex.Flow[PlaylistItemIDInput]):
    """Delete one playlist item by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePlaylistItemCompleted()
        self._operation = new_delete_playlist_item_step(
            step_type="YouTubeDeletePlaylistItem",
            step_input_type=PlaylistItemIDInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Delete one playlist item by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeDeletePlaylistItemPython"

    def get_steps(self) -> dex.StepList[PlaylistItemIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the found result."
class _GetPlaylistCompleted(dex.Step[QueryResult[Playlist]]):
    def get_step_type(self) -> str:
        return "YouTubeGetPlaylistCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Playlist]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPlaylistFlow(dex.Flow[GetPlaylistInput]):
    """Read one playlist by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPlaylistCompleted()
        self._operation = new_get_playlist_step(
            step_type="YouTubeGetPlaylist",
            step_input_type=GetPlaylistInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Read one playlist by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeGetPlaylistPython"

    def get_steps(self) -> dex.StepList[GetPlaylistInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the listed result."
class _ListPlaylistsCompleted(dex.Step[QueryResult[PlaylistsPage]]):
    def get_step_type(self) -> str:
        return "YouTubeListPlaylistsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PlaylistsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPlaylistsFlow(dex.Flow[ListPlaylistsInput]):
    """List playlists for the connected account or a selected channel."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPlaylistsCompleted()
        self._operation = new_list_playlists_step(
            step_type="YouTubeListPlaylists",
            step_input_type=ListPlaylistsInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "List playlists for the connected account or a selected channel.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeListPlaylistsPython"

    def get_steps(self) -> dex.StepList[ListPlaylistsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the updated result."
class _UpdatePlaylistCompleted(dex.Step[MutationResult[Playlist]]):
    def get_step_type(self) -> str:
        return "YouTubeUpdatePlaylistCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Playlist]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePlaylistFlow(dex.Flow[UpdatePlaylistInput]):
    """Replace an owned playlist title, description, and privacy setting."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePlaylistCompleted()
        self._operation = new_update_playlist_step(
            step_type="YouTubeUpdatePlaylist",
            step_input_type=UpdatePlaylistInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Replace an owned playlist title, description, and privacy setting.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeUpdatePlaylistPython"

    def get_steps(self) -> dex.StepList[UpdatePlaylistInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:youtube-management group-label:"YouTube"
# dex:explanation text:"Return the deleted result."
class _DeletePlaylistCompleted(dex.Step[MutationResult[DeletedPlaylist]]):
    def get_step_type(self) -> str:
        return "YouTubeDeletePlaylistCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedPlaylist]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePlaylistFlow(dex.Flow[GetPlaylistInput]):
    """Delete one playlist owned by the connected account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePlaylistCompleted()
        self._operation = new_delete_playlist_step(
            step_type="YouTubeDeletePlaylist",
            step_input_type=GetPlaylistInput,
            annotations={
                "groupId": "youtube-management",
                "groupLabel": "YouTube",
                "explanation": "Delete one playlist owned by the connected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "YouTubeDeletePlaylistPython"

    def get_steps(self) -> dex.StepList[GetPlaylistInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
