# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""TMDB provider calls and Go-compatible branch classification."""

import json
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_MOVIE_DEFINITION as GET_MOVIE_DEFINITION,
)
from ._generated.definitions import (
    GET_MOVIE_OPERATION_ID as GET_MOVIE_OPERATION_ID,
)
from ._generated.definitions import GET_PERSON_DEFINITION as GET_PERSON_DEFINITION
from ._generated.definitions import GET_TV_DEFINITION as GET_TV_DEFINITION
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    SEARCH_MOVIES_DEFINITION as SEARCH_MOVIES_DEFINITION,
)
from ._generated.definitions import (
    SEARCH_MOVIES_OPERATION_ID as SEARCH_MOVIES_OPERATION_ID,
)
from ._generated.definitions import SEARCH_PEOPLE_DEFINITION as SEARCH_PEOPLE_DEFINITION
from ._generated.definitions import SEARCH_TV_DEFINITION as SEARCH_TV_DEFINITION
from ._generated.definitions import (
    SEARCHED as SEARCHED,
)
from .models import (
    GetMovieInput,
    GetPersonInput,
    GetTVInput,
    Movie,
    MoviePage,
    PeoplePage,
    Person,
    SearchMoviesInput,
    SearchPeopleInput,
    SearchTVInput,
    TVPage,
    TVSeries,
)

_DEFAULT_BASE_URL = "https://api.themoviedb.org/3"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("TMDB configuration is required")
        if credentials is None:
            raise ValueError("TMDB credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("TMDB timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def search_movies(self) -> "SearchMoviesOperation":
        """Bind the movie search Query to this client."""
        return SearchMoviesOperation(self)

    def get_movie(self) -> "GetMovieOperation":
        """Bind the movie lookup Query to this client."""
        return GetMovieOperation(self)

    def search_tv(self) -> "SearchTVOperation":
        """Bind the TV series search Query."""
        return SearchTVOperation(self)

    def get_tv(self) -> "GetTVOperation":
        """Bind the TV series lookup Query."""
        return GetTVOperation(self)

    def search_people(self) -> "SearchPeopleOperation":
        """Bind the people search Query."""
        return SearchPeopleOperation(self)

    def get_person(self) -> "GetPersonOperation":
        """Bind the person lookup Query."""
        return GetPersonOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def _run_query(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        decode: Callable[[dict[str, Any]], Output],
        has_not_found_branch: bool = False,
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go runQuery helper."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _branch(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        token = credentials.api_key.reveal()
        if not token.strip() or not is_header_safe_credential(token):
            return _branch(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "User-Agent": "superdurable-tmdb/0.1",
        }
        try:
            request = self.http_client.build_request("GET", self.base_url + path, headers=headers)
        except (httpx.HTTPError, ValueError):
            return _branch(
                operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "TMDB request could not be built"
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return QueryAttempt.retry(
                _failure(operation, FailureKind.AVAILABILITY, "provider request failed")
            )
        try:
            status = response.status_code
            if status == 429:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.RATE_LIMIT, "provider rate limited the request"),
                    _retry_after_seconds(response),
                )
            if status == 408 or status >= 500:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.AVAILABILITY, "provider is temporarily unavailable"),
                    _retry_after_seconds(response),
                )
            if status == 404 and has_not_found_branch:
                return _branch(
                    operation, NOT_FOUND, empty, FailureKind.NOT_FOUND, "provider resource was not found"
                )
            if status != 200:
                return _branch(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected the request with HTTP {status}",
                )
            try:
                content = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _branch(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.AVAILABILITY, "provider response was interrupted")
                )
            try:
                document = json.loads(
                    content.decode("utf-8", errors="replace"),
                    object_pairs_hook=_provider_fields,
                    parse_constant=_invalid_constant,
                )
                if not isinstance(document, dict):
                    raise ValueError
                value = decode(document)
            except (ValueError, TypeError, UnicodeDecodeError):
                return _branch(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.PROTOCOL,
                    "provider response is incomplete or malformed",
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class SearchMoviesOperation:
    """Search TMDB movies."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TMDB client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return SEARCH_MOVIES_DEFINITION

    async def invoke(self, call: Call, input: SearchMoviesInput) -> QueryAttempt[MoviePage]:
        """Read one results page and classify the provider outcome."""
        return await _search(
            self.client,
            call,
            "searchMovies",
            "movie",
            input,
            SearchMoviesInput,
            MoviePage(),
            _decode_movie_page,
        )


class GetMovieOperation:
    """Look up TMDB movie."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TMDB client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return GET_MOVIE_DEFINITION

    async def invoke(self, call: Call, input: GetMovieInput) -> QueryAttempt[Movie]:
        """Read one matching record and classify the provider outcome."""
        return await _lookup(
            self.client, call, "getMovie", "movie", input, GetMovieInput, Movie(), _decode_movie
        )


class SearchTVOperation:
    """Search TMDB TV series."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TMDB client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return SEARCH_TV_DEFINITION

    async def invoke(self, call: Call, input: SearchTVInput) -> QueryAttempt[TVPage]:
        """Read one results page and classify the provider outcome."""
        return await _search(
            self.client, call, "searchTV", "tv", input, SearchTVInput, TVPage(), _decode_tv_page
        )


class GetTVOperation:
    """Look up TMDB TV series."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TMDB client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return GET_TV_DEFINITION

    async def invoke(self, call: Call, input: GetTVInput) -> QueryAttempt[TVSeries]:
        """Read one matching record and classify the provider outcome."""
        return await _lookup(self.client, call, "getTV", "tv", input, GetTVInput, TVSeries(), _decode_tv)


class SearchPeopleOperation:
    """Search TMDB people."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TMDB client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return SEARCH_PEOPLE_DEFINITION

    async def invoke(self, call: Call, input: SearchPeopleInput) -> QueryAttempt[PeoplePage]:
        """Read one results page and classify the provider outcome."""
        return await _search(
            self.client,
            call,
            "searchPeople",
            "person",
            input,
            SearchPeopleInput,
            PeoplePage(),
            _decode_people_page,
        )


class GetPersonOperation:
    """Look up TMDB person."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TMDB client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return GET_PERSON_DEFINITION

    async def invoke(self, call: Call, input: GetPersonInput) -> QueryAttempt[Person]:
        """Read one matching record and classify the provider outcome."""
        return await _lookup(
            self.client, call, "getPerson", "person", input, GetPersonInput, Person(), _decode_person
        )


async def _search(
    client: Client,
    call: Call,
    operation: str,
    resource: str,
    input: SearchMoviesInput | SearchTVInput | SearchPeopleInput,
    input_type: type[SearchMoviesInput | SearchTVInput | SearchPeopleInput],
    empty: Output,
    decode: Callable[[dict[str, Any]], Output],
) -> QueryAttempt[Output]:
    if (
        not isinstance(input, input_type)
        or not isinstance(input.query, str)
        or not input.query.strip()
        or type(input.page) is not int
        or not 0 <= input.page <= 500
    ):
        return _branch(
            operation, DEFECT, empty, FailureKind.VALIDATION, "query is required and page must be 1–500"
        )
    params = {"query": input.query}
    if input.page:
        params["page"] = str(input.page)
    path = f"/search/{resource}?" + urlencode(sorted(params.items()))
    return await client._run_query(call, operation, path, empty, SEARCHED, decode)


Record = TypeVar("Record", Movie, TVSeries, Person)


async def _lookup(
    client: Client,
    call: Call,
    operation: str,
    resource: str,
    input: GetMovieInput | GetTVInput | GetPersonInput,
    input_type: type[GetMovieInput | GetTVInput | GetPersonInput],
    empty: Record,
    decode: Callable[[dict[str, Any]], Record],
) -> QueryAttempt[Record]:
    if not isinstance(input, input_type) or type(input.id) is not int or not 0 < input.id < 2**63:
        return _branch(operation, DEFECT, empty, FailureKind.VALIDATION, "ID must be positive")

    def matching_record(document: dict[str, Any]) -> Record:
        record = decode(document)
        if record.id != input.id:
            raise ValueError("TMDB ID mismatch")
        return record

    return await client._run_query(
        call, operation, f"/{resource}/{input.id}", empty, FOUND, matching_record, True
    )


def _retry_after_seconds(response: httpx.Response) -> float:
    return parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _branch(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _page_results(document: dict[str, Any], decode: Callable[[Any], Record]) -> tuple[Record, ...]:
    results = document.get("results")
    if not isinstance(results, list) or _integer(document, "page") <= 0:
        raise ValueError("incomplete TMDB results page")
    return tuple(decode(item) for item in results)


def _decode_movie_page(document: dict[str, Any]) -> MoviePage:
    return MoviePage(
        _integer(document, "page"),
        _integer(document, "total_pages"),
        _integer(document, "total_results"),
        _page_results(document, _decode_movie),
    )


def _decode_tv_page(document: dict[str, Any]) -> TVPage:
    return TVPage(
        _integer(document, "page"),
        _integer(document, "total_pages"),
        _integer(document, "total_results"),
        _page_results(document, _decode_tv),
    )


def _decode_people_page(document: dict[str, Any]) -> PeoplePage:
    return PeoplePage(
        _integer(document, "page"),
        _integer(document, "total_pages"),
        _integer(document, "total_results"),
        _page_results(document, _decode_person),
    )


def _decode_movie(document: Any) -> Movie:
    if document is None:
        return Movie()
    if not isinstance(document, dict):
        raise ValueError("invalid TMDB record")
    return Movie(
        _integer(document, "id"),
        _string(document, "title"),
        _string(document, "overview"),
        _string(document, "release_date"),
    )


def _decode_tv(document: Any) -> TVSeries:
    if document is None:
        return TVSeries()
    if not isinstance(document, dict):
        raise ValueError("invalid TMDB record")
    return TVSeries(
        _integer(document, "id"),
        _string(document, "name"),
        _string(document, "overview"),
        _string(document, "first_air_date"),
    )


def _decode_person(document: Any) -> Person:
    if document is None:
        return Person()
    if not isinstance(document, dict):
        raise ValueError("invalid TMDB record")
    return Person(
        _integer(document, "id"),
        _string(document, "name"),
        _string(document, "known_for_department"),
        _string(document, "biography"),
    )


def _invalid_constant(token: str) -> None:
    raise ValueError(f"invalid JSON constant {token}")


def _provider_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    return {key.casefold(): value for key, value in pairs}


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _integer(document: dict[str, Any], name: str) -> int:
    value = document.get(name)
    if value is None:
        return 0
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise ValueError
    return value


Config.__doc__ = "TMDB HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "TMDB API Read Access Token, resolved anew for every provider attempt."
