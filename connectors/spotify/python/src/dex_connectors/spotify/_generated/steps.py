# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AlbumSummary, AlbumSummaryPage, AlbumTrackPage, ArtistSummary, ArtistSummaryPage, GetAlbumInput, GetArtistInput, GetPlaylistInput, GetTrackInput, ListAlbumTracksInput, ListArtistAlbumsInput, ListPlaylistTracksInput, ListUserPlaylistsInput, PlaylistSummary, PlaylistSummaryPage, PlaylistTrackPage, SearchAlbumsInput, SearchArtistsInput, SearchPlaylistsInput, SearchTracksInput, TrackSummary, TrackSummaryPage

StepInput = TypeVar("StepInput")

def new_list_playlist_tracks_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPlaylistTracksInput],
    listed: dex.StepTarget[QueryResult[PlaylistTrackPage]],
    authorization_revoked: dex.StepTarget[QueryResult[PlaylistTrackPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[PlaylistTrackPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[PlaylistTrackPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistTrackPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistTrackPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistTrackPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistTrackPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPlaylistTracksInput, PlaylistTrackPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "list_playlist_tracks"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_playlist_tracks_step, '__module__', 'dex_connectors.spotify.steps')

def new_get_track_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTrackInput],
    found: dex.StepTarget[QueryResult[TrackSummary]],
    authorization_revoked: dex.StepTarget[QueryResult[TrackSummary]] | None = None,
    access_denied: dex.StepTarget[QueryResult[TrackSummary]] | None = None,
    not_found: dex.StepTarget[QueryResult[TrackSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TrackSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TrackSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[TrackSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TrackSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTrackInput, TrackSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "get_track"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_track_step, '__module__', 'dex_connectors.spotify.steps')

def new_search_tracks_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchTracksInput],
    listed: dex.StepTarget[QueryResult[TrackSummaryPage]],
    authorization_revoked: dex.StepTarget[QueryResult[TrackSummaryPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[TrackSummaryPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[TrackSummaryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TrackSummaryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TrackSummaryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TrackSummaryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TrackSummaryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchTracksInput, TrackSummaryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "search_tracks"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_tracks_step, '__module__', 'dex_connectors.spotify.steps')

def new_get_artist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetArtistInput],
    found: dex.StepTarget[QueryResult[ArtistSummary]],
    authorization_revoked: dex.StepTarget[QueryResult[ArtistSummary]] | None = None,
    access_denied: dex.StepTarget[QueryResult[ArtistSummary]] | None = None,
    not_found: dex.StepTarget[QueryResult[ArtistSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ArtistSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ArtistSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ArtistSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ArtistSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetArtistInput, ArtistSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "get_artist"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_artist_step, '__module__', 'dex_connectors.spotify.steps')

def new_list_artist_albums_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListArtistAlbumsInput],
    listed: dex.StepTarget[QueryResult[AlbumSummaryPage]],
    authorization_revoked: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AlbumSummaryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListArtistAlbumsInput, AlbumSummaryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "list_artist_albums"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_artist_albums_step, '__module__', 'dex_connectors.spotify.steps')

def new_search_artists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchArtistsInput],
    listed: dex.StepTarget[QueryResult[ArtistSummaryPage]],
    authorization_revoked: dex.StepTarget[QueryResult[ArtistSummaryPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[ArtistSummaryPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[ArtistSummaryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ArtistSummaryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ArtistSummaryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ArtistSummaryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ArtistSummaryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchArtistsInput, ArtistSummaryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "search_artists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_artists_step, '__module__', 'dex_connectors.spotify.steps')

def new_get_album_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAlbumInput],
    found: dex.StepTarget[QueryResult[AlbumSummary]],
    authorization_revoked: dex.StepTarget[QueryResult[AlbumSummary]] | None = None,
    access_denied: dex.StepTarget[QueryResult[AlbumSummary]] | None = None,
    not_found: dex.StepTarget[QueryResult[AlbumSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AlbumSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AlbumSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[AlbumSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AlbumSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAlbumInput, AlbumSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "get_album"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_album_step, '__module__', 'dex_connectors.spotify.steps')

def new_list_album_tracks_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAlbumTracksInput],
    listed: dex.StepTarget[QueryResult[AlbumTrackPage]],
    authorization_revoked: dex.StepTarget[QueryResult[AlbumTrackPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[AlbumTrackPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[AlbumTrackPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AlbumTrackPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AlbumTrackPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AlbumTrackPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AlbumTrackPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAlbumTracksInput, AlbumTrackPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "list_album_tracks"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_album_tracks_step, '__module__', 'dex_connectors.spotify.steps')

def new_search_albums_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchAlbumsInput],
    listed: dex.StepTarget[QueryResult[AlbumSummaryPage]],
    authorization_revoked: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AlbumSummaryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AlbumSummaryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchAlbumsInput, AlbumSummaryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "search_albums"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_albums_step, '__module__', 'dex_connectors.spotify.steps')

def new_list_user_playlists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListUserPlaylistsInput],
    listed: dex.StepTarget[QueryResult[PlaylistSummaryPage]],
    authorization_revoked: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistSummaryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListUserPlaylistsInput, PlaylistSummaryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "list_user_playlists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_user_playlists_step, '__module__', 'dex_connectors.spotify.steps')

def new_search_playlists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchPlaylistsInput],
    listed: dex.StepTarget[QueryResult[PlaylistSummaryPage]],
    authorization_revoked: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    access_denied: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistSummaryPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistSummaryPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchPlaylistsInput, PlaylistSummaryPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "search_playlists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_playlists_step, '__module__', 'dex_connectors.spotify.steps')

def new_get_playlist_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPlaylistInput],
    found: dex.StepTarget[QueryResult[PlaylistSummary]],
    authorization_revoked: dex.StepTarget[QueryResult[PlaylistSummary]] | None = None,
    access_denied: dex.StepTarget[QueryResult[PlaylistSummary]] | None = None,
    not_found: dex.StepTarget[QueryResult[PlaylistSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PlaylistSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PlaylistSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[PlaylistSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PlaylistSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPlaylistInput, PlaylistSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Spotify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Spotify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Spotify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if authorization_revoked is not None:
        branches["authorizationRevoked"] = authorization_revoked
    if access_denied is not None:
        branches["accessDenied"] = access_denied
    if not_found is not None:
        branches["notFound"] = not_found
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

setattr(new_get_playlist_step, '__module__', 'dex_connectors.spotify.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
