# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AddPlaylistItemInput, AddedPlaylistItem, Channel, ChannelsPage, CreatePlaylistInput, DeletedPlaylist, DeletedPlaylistItem, DeletedVideo, GetChannelInput, GetPlaylistInput, GetVideoInput, ListChannelsInput, ListPlaylistItemsInput, ListPlaylistsInput, ListVideoCategoriesInput, ListVideosInput, Playlist, PlaylistItem, PlaylistItemIDInput, PlaylistItemPage, PlaylistsPage, RateVideoInput, RatedVideo, SearchVideosInput, UpdateChannelInput, UpdatePlaylistInput, UpdateVideoInput, UpdatedChannelDescription, UpdatedVideo, Video, VideoCategoriesPage, VideoSearchPage, VideosPage

StepInput = TypeVar("StepInput")

def new_list_channels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChannelsInput],
    listed: dex.StepTarget[QueryResult[ChannelsPage]],
    not_found: dex.StepTarget[QueryResult[ChannelsPage]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[ChannelsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ChannelsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChannelsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ChannelsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChannelsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChannelsInput, ChannelsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_channels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_channels_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_update_channel_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateChannelInput],
    updated: dex.StepTarget[MutationResult[UpdatedChannelDescription]],
    not_found: dex.StepTarget[MutationResult[UpdatedChannelDescription]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[UpdatedChannelDescription]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedChannelDescription]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedChannelDescription]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedChannelDescription]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedChannelDescription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateChannelInput, UpdatedChannelDescription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_channel"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_channel_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_list_videos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListVideosInput],
    listed: dex.StepTarget[QueryResult[VideosPage]],
    not_found: dex.StepTarget[QueryResult[VideosPage]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[VideosPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[VideosPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[VideosPage]] | None = None,
    defect: dex.StepTarget[QueryResult[VideosPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[VideosPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListVideosInput, VideosPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_videos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_videos_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_list_video_categories_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListVideoCategoriesInput],
    listed: dex.StepTarget[QueryResult[VideoCategoriesPage]],
    not_found: dex.StepTarget[QueryResult[VideoCategoriesPage]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[VideoCategoriesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[VideoCategoriesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[VideoCategoriesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[VideoCategoriesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[VideoCategoriesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListVideoCategoriesInput, VideoCategoriesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_video_categories"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_video_categories_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_rate_video_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RateVideoInput],
    rated: dex.StepTarget[MutationResult[RatedVideo]],
    not_found: dex.StepTarget[MutationResult[RatedVideo]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[RatedVideo]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RatedVideo]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[RatedVideo]] | None = None,
    defect: dex.StepTarget[MutationResult[RatedVideo]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RatedVideo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RateVideoInput, RatedVideo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "rated": rated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "rate_video"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_rate_video_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_delete_video_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetVideoInput],
    deleted: dex.StepTarget[MutationResult[DeletedVideo]],
    not_found: dex.StepTarget[MutationResult[DeletedVideo]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[DeletedVideo]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedVideo]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedVideo]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedVideo]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedVideo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetVideoInput, DeletedVideo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_video"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_video_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_update_video_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateVideoInput],
    updated: dex.StepTarget[MutationResult[UpdatedVideo]],
    not_found: dex.StepTarget[MutationResult[UpdatedVideo]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[UpdatedVideo]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedVideo]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedVideo]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedVideo]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedVideo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateVideoInput, UpdatedVideo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_video"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_video_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_create_playlist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePlaylistInput],
    created: dex.StepTarget[MutationResult[Playlist]],
    quota_exhausted: dex.StepTarget[MutationResult[Playlist]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Playlist]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Playlist]] | None = None,
    defect: dex.StepTarget[MutationResult[Playlist]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Playlist]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePlaylistInput, Playlist]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_playlist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_playlist_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_get_playlist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PlaylistItemIDInput],
    found: dex.StepTarget[QueryResult[PlaylistItem]],
    not_found: dex.StepTarget[QueryResult[PlaylistItem]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[PlaylistItem]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistItem]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistItem]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistItem]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, PlaylistItemIDInput, PlaylistItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_playlist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_playlist_item_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_delete_playlist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PlaylistItemIDInput],
    deleted: dex.StepTarget[MutationResult[DeletedPlaylistItem]],
    not_found: dex.StepTarget[MutationResult[DeletedPlaylistItem]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[DeletedPlaylistItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedPlaylistItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedPlaylistItem]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedPlaylistItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedPlaylistItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PlaylistItemIDInput, DeletedPlaylistItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_playlist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_playlist_item_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_get_playlist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPlaylistInput],
    found: dex.StepTarget[QueryResult[Playlist]],
    not_found: dex.StepTarget[QueryResult[Playlist]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[Playlist]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Playlist]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Playlist]] | None = None,
    defect: dex.StepTarget[QueryResult[Playlist]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Playlist]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPlaylistInput, Playlist]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_playlist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_playlist_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_list_playlists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPlaylistsInput],
    listed: dex.StepTarget[QueryResult[PlaylistsPage]],
    not_found: dex.StepTarget[QueryResult[PlaylistsPage]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[PlaylistsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPlaylistsInput, PlaylistsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_playlists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_playlists_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_update_playlist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePlaylistInput],
    updated: dex.StepTarget[MutationResult[Playlist]],
    not_found: dex.StepTarget[MutationResult[Playlist]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[Playlist]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Playlist]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Playlist]] | None = None,
    defect: dex.StepTarget[MutationResult[Playlist]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Playlist]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePlaylistInput, Playlist]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_playlist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_playlist_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_delete_playlist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPlaylistInput],
    deleted: dex.StepTarget[MutationResult[DeletedPlaylist]],
    not_found: dex.StepTarget[MutationResult[DeletedPlaylist]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[DeletedPlaylist]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedPlaylist]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedPlaylist]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedPlaylist]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedPlaylist]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetPlaylistInput, DeletedPlaylist]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_playlist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_playlist_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_search_videos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchVideosInput],
    searched: dex.StepTarget[QueryResult[VideoSearchPage]],
    quota_exhausted: dex.StepTarget[QueryResult[VideoSearchPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[VideoSearchPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[VideoSearchPage]] | None = None,
    defect: dex.StepTarget[QueryResult[VideoSearchPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[VideoSearchPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchVideosInput, VideoSearchPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_videos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_videos_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_get_video_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetVideoInput],
    found: dex.StepTarget[QueryResult[Video]],
    not_found: dex.StepTarget[QueryResult[Video]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[Video]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Video]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Video]] | None = None,
    defect: dex.StepTarget[QueryResult[Video]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Video]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetVideoInput, Video]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_video"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_video_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_get_channel_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChannelInput],
    found: dex.StepTarget[QueryResult[Channel]],
    not_found: dex.StepTarget[QueryResult[Channel]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[Channel]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Channel]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Channel]] | None = None,
    defect: dex.StepTarget[QueryResult[Channel]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Channel]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetChannelInput, Channel]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_channel"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_channel_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_list_playlist_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPlaylistItemsInput],
    listed: dex.StepTarget[QueryResult[PlaylistItemPage]],
    not_found: dex.StepTarget[QueryResult[PlaylistItemPage]] | None = None,
    quota_exhausted: dex.StepTarget[QueryResult[PlaylistItemPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistItemPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistItemPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistItemPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistItemPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPlaylistItemsInput, PlaylistItemPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_playlist_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_playlist_items_step, '__module__', 'dex_connectors.google_youtube.steps')

def new_add_playlist_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddPlaylistItemInput],
    added: dex.StepTarget[MutationResult[AddedPlaylistItem]],
    not_found: dex.StepTarget[MutationResult[AddedPlaylistItem]] | None = None,
    quota_exhausted: dex.StepTarget[MutationResult[AddedPlaylistItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AddedPlaylistItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AddedPlaylistItem]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AddedPlaylistItem]] | None = None,
    defect: dex.StepTarget[MutationResult[AddedPlaylistItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AddedPlaylistItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddPlaylistItemInput, AddedPlaylistItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("YouTube Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("YouTube Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("YouTube Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if quota_exhausted is not None:
        branches["quotaExhausted"] = quota_exhausted
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "add_playlist_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_add_playlist_item_step, '__module__', 'dex_connectors.google_youtube.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
