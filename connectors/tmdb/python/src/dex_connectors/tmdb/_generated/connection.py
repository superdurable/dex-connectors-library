# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_MOVIE_DEFINITION, GET_PERSON_DEFINITION, GET_TV_DEFINITION, SEARCH_MOVIES_DEFINITION, SEARCH_PEOPLE_DEFINITION, SEARCH_TV_DEFINITION
from ..models import GetMovieInput, GetPersonInput, GetTVInput, Movie, MoviePage, PeoplePage, Person, SearchMoviesInput, SearchPeopleInput, SearchTVInput, TVPage, TVSeries

class Connection:

    __slots__ = ('_search_movies', '_get_movie', '_search_tv', '_get_tv', '_search_people', '_get_person', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        search_movies: Query[SearchMoviesInput, MoviePage],
        get_movie: Query[GetMovieInput, Movie],
        search_tv: Query[SearchTVInput, TVPage],
        get_tv: Query[GetTVInput, TVSeries],
        search_people: Query[SearchPeopleInput, PeoplePage],
        get_person: Query[GetPersonInput, Person],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or search_movies is None or get_movie is None or search_tv is None or get_tv is None or search_people is None or get_person is None:
            raise ValueError("TMDB connection provider and operations are required")
        if search_movies.definition().operation != SEARCH_MOVIES_DEFINITION.operation:
            raise ValueError("TMDB connection operation identity differs")
        if get_movie.definition().operation != GET_MOVIE_DEFINITION.operation:
            raise ValueError("TMDB connection operation identity differs")
        if search_tv.definition().operation != SEARCH_TV_DEFINITION.operation:
            raise ValueError("TMDB connection operation identity differs")
        if get_tv.definition().operation != GET_TV_DEFINITION.operation:
            raise ValueError("TMDB connection operation identity differs")
        if search_people.definition().operation != SEARCH_PEOPLE_DEFINITION.operation:
            raise ValueError("TMDB connection operation identity differs")
        if get_person.definition().operation != GET_PERSON_DEFINITION.operation:
            raise ValueError("TMDB connection operation identity differs")
        self.reference = reference
        self._search_movies = search_movies
        self._get_movie = get_movie
        self._search_tv = search_tv
        self._get_tv = get_tv
        self._search_people = search_people
        self._get_person = get_person
        self._client = client

    def search_movies(self) -> Query[SearchMoviesInput, MoviePage]:
        return self._search_movies

    def get_movie(self) -> Query[GetMovieInput, Movie]:
        return self._get_movie

    def search_tv(self) -> Query[SearchTVInput, TVPage]:
        return self._search_tv

    def get_tv(self) -> Query[GetTVInput, TVSeries]:
        return self._get_tv

    def search_people(self) -> Query[SearchPeopleInput, PeoplePage]:
        return self._search_people

    def get_person(self) -> Query[GetPersonInput, Person]:
        return self._get_person

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "tmdb.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("TMDB connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.tmdb.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("TMDB client is required")
    return Connection(reference, client.search_movies(), client.get_movie(), client.search_tv(), client.get_tv(), client.search_people(), client.get_person(), client)

setattr(new_connection, '__module__', 'dex_connectors.tmdb.connection')


def new_connection_with_operations(
    search_movies: Query[SearchMoviesInput, MoviePage],
    get_movie: Query[GetMovieInput, Movie],
    search_tv: Query[SearchTVInput, TVPage],
    get_tv: Query[GetTVInput, TVSeries],
    search_people: Query[SearchPeopleInput, PeoplePage],
    get_person: Query[GetPersonInput, Person],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, search_movies, get_movie, search_tv, get_tv, search_people, get_person)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.tmdb.connection')


class CredentialMaterialError(ValueError):
    "Stored TMDB credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("TMDB stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("TMDB stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("TMDB credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("TMDB credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("TMDB connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("TMDB project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("TMDB project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.tmdb.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("TMDB configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("TMDB configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("TMDB configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("TMDB configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
