# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""TMDB connection and project credential binding."""

from collections.abc import Callable
from typing import Any as Any
from typing import Generic, TypedDict, TypeVar, Unpack

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import QueryAttempt, QueryDefinition
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from . import models
from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import _decode_config, _ProjectCredentialSource
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import GET_MOVIE_DEFINITION as GET_MOVIE_DEFINITION
from .client import SEARCH_MOVIES_DEFINITION as SEARCH_MOVIES_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import GetMovieInput as GetMovieInput
from .models import Movie as Movie
from .models import MoviePage as MoviePage
from .models import SearchMoviesInput as SearchMoviesInput

Input = TypeVar("Input")
Output = TypeVar("Output")


class _AdditionalQueries(TypedDict, total=False):
    search_tv: Query[models.SearchTVInput, models.TVPage]
    get_tv: Query[models.GetTVInput, models.TVSeries]
    search_people: Query[models.SearchPeopleInput, models.PeoplePage]
    get_person: Query[models.GetPersonInput, models.Person]


class _UnboundQuery(Generic[Input, Output]):
    def __init__(self, definition: QueryDefinition) -> None:
        self._definition = definition

    def definition(self) -> QueryDefinition:
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        raise ValueError(f"TMDB query {self._definition.operation.operation_id} was not bound")


def _query(
    override: Query[Input, Output] | None,
    client: Client | None,
    factory: Callable[[Client], Query[Input, Output]],
    definition: QueryDefinition,
) -> Query[Input, Output]:
    if override is not None:
        return override
    if client is not None:
        return factory(client)
    return _UnboundQuery(definition)


class Connection(_GeneratedConnection):
    """Bind TMDB queries. A supplied client resolves operations omitted by the application."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        search_movies: Query[SearchMoviesInput, MoviePage],
        get_movie: Query[GetMovieInput, Movie],
        client: Client | None = None,
        **queries: Unpack[_AdditionalQueries],
    ) -> None:
        super().__init__(
            reference,
            search_movies,
            get_movie,
            _query(queries.get("search_tv"), client, Client.search_tv, definitions.SEARCH_TV_DEFINITION),
            _query(queries.get("get_tv"), client, Client.get_tv, definitions.GET_TV_DEFINITION),
            _query(
                queries.get("search_people"),
                client,
                Client.search_people,
                definitions.SEARCH_PEOPLE_DEFINITION,
            ),
            _query(queries.get("get_person"), client, Client.get_person, definitions.GET_PERSON_DEFINITION),
            client,
        )


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all six TMDB queries to a client and project connection name."""
    if client is None:
        raise ValueError("TMDB client is required")
    return Connection(reference, client.search_movies(), client.get_movie(), client)


def new_connection_with_operations(
    search_movies: Query[SearchMoviesInput, MoviePage],
    get_movie: Query[GetMovieInput, Movie],
    reference: ConnectionRef,
    **queries: Unpack[_AdditionalQueries],
) -> Connection:
    """Bind the movie pair and any named TV and person queries supplied by the application."""
    return Connection(reference, search_movies, get_movie, **queries)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind project configuration and resolve credentials on every provider attempt."""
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
