# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one Spotify catalog resource or one page of search results."""

from dataclasses import dataclass
from typing import Any

import dex
from dex_connectors.sdk import QueryResult

import dex_connectors.spotify as spotify

CONNECTION_NAME = "spotify-playlist-reader"


@dataclass(frozen=True, slots=True)
class CatalogRequest:
    """Select a catalog query by name, resource ID, search text, and page bounds."""

    operation: str
    resource_id: str = ""
    query: str = ""
    market: str = ""
    limit: int = 0
    offset: int = 0
    include_groups: tuple[str, ...] = ()


# dex:group group-id:spotify-catalog group-label:"Spotify catalog"
# dex:explanation text:"Select the requested Spotify catalog query."
class SelectCatalogQuery(dex.Step[CatalogRequest]):
    def execute(self, context: dex.Context, input: CatalogRequest) -> dex.StepDecision:
        if input.operation == "getTrack":
            return dex.go_to(dex.StepRef("GetTrack"), input)
        if input.operation == "searchTracks":
            return dex.go_to(dex.StepRef("SearchTracks"), input)
        if input.operation == "getArtist":
            return dex.go_to(dex.StepRef("GetArtist"), input)
        if input.operation == "searchArtists":
            return dex.go_to(dex.StepRef("SearchArtists"), input)
        if input.operation == "getAlbum":
            return dex.go_to(dex.StepRef("GetAlbum"), input)
        if input.operation == "searchAlbums":
            return dex.go_to(dex.StepRef("SearchAlbums"), input)
        if input.operation == "getPlaylist":
            return dex.go_to(dex.StepRef("GetPlaylist"), input)
        if input.operation == "searchPlaylists":
            return dex.go_to(dex.StepRef("SearchPlaylists"), input)
        if input.operation == "listArtistAlbums":
            return dex.go_to(dex.StepRef("ListArtistAlbums"), input)
        if input.operation == "listAlbumTracks":
            return dex.go_to(dex.StepRef("ListAlbumTracks"), input)
        if input.operation == "listUserPlaylists":
            return dex.go_to(dex.StepRef("ListUserPlaylists"), input)
        return dex.force_fail("Unknown Spotify catalog query")


# dex:group group-id:spotify-catalog group-label:"Spotify catalog"
# dex:explanation text:"Return the selected public catalog metadata."
class ReturnCatalogResult(dex.Step[QueryResult[Any]]):
    def execute(self, context: dex.Context, input: QueryResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SpotifyCatalogFlow(dex.Flow[CatalogRequest]):
    """Run a selected catalog Query through the named Spotify connection."""

    def __init__(self, connection: spotify.Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Spotify catalog requires the spotify-playlist-reader connection")
        self.connection = connection

    def get_flow_type(self) -> str:
        return "SpotifyCatalogPython"

    def get_steps(self) -> dex.StepList[CatalogRequest]:
        complete = ReturnCatalogResult()
        return dex.StepList.start_step(SelectCatalogQuery()).other_steps(
            spotify.new_get_track_step(
                step_type="GetTrack",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Read the selected track.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.GetTrackInput(
                    track_id=input.resource_id, market=input.market
                ),
                found=complete,
            ),
            spotify.new_search_tracks_step(
                step_type="SearchTracks",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Search one page of tracks.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.SearchTracksInput(
                    query=input.query, market=input.market, limit=input.limit, offset=input.offset
                ),
                listed=complete,
            ),
            spotify.new_get_artist_step(
                step_type="GetArtist",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Read the selected artist.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.GetArtistInput(artist_id=input.resource_id),
                found=complete,
            ),
            spotify.new_search_artists_step(
                step_type="SearchArtists",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Search one page of artists.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.SearchArtistsInput(
                    query=input.query, market=input.market, limit=input.limit, offset=input.offset
                ),
                listed=complete,
            ),
            spotify.new_get_album_step(
                step_type="GetAlbum",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Read the selected album.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.GetAlbumInput(
                    album_id=input.resource_id, market=input.market
                ),
                found=complete,
            ),
            spotify.new_search_albums_step(
                step_type="SearchAlbums",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Search one page of albums.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.SearchAlbumsInput(
                    query=input.query, market=input.market, limit=input.limit, offset=input.offset
                ),
                listed=complete,
            ),
            spotify.new_get_playlist_step(
                step_type="GetPlaylist",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Read the selected playlist.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.GetPlaylistInput(playlist_id=input.resource_id),
                found=complete,
            ),
            spotify.new_search_playlists_step(
                step_type="SearchPlaylists",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "Search one page of playlists.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.SearchPlaylistsInput(
                    query=input.query, market=input.market, limit=input.limit, offset=input.offset
                ),
                listed=complete,
            ),
            spotify.new_list_artist_albums_step(
                step_type="ListArtistAlbums",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "List albums for the selected artist.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.ListArtistAlbumsInput(
                    artist_id=input.resource_id,
                    include_groups=input.include_groups,
                    market=input.market,
                    limit=input.limit,
                    offset=input.offset,
                ),
                listed=complete,
            ),
            spotify.new_list_album_tracks_step(
                step_type="ListAlbumTracks",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "List tracks from the selected album.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.ListAlbumTracksInput(
                    album_id=input.resource_id, market=input.market, limit=input.limit, offset=input.offset
                ),
                listed=complete,
            ),
            spotify.new_list_user_playlists_step(
                step_type="ListUserPlaylists",
                step_input_type=CatalogRequest,
                annotations={
                    "groupId": "spotify-catalog",
                    "groupLabel": "Spotify catalog",
                    "explanation": "List playlists for the authorized user.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: spotify.ListUserPlaylistsInput(
                    limit=input.limit, offset=input.offset
                ),
                listed=complete,
            ),
            complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
