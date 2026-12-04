# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""NewsAPI provider call and Go-compatible Query classification."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, Generic, TypeVar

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
    MAX_ERROR_BODY_BYTES,
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    read_error_tokens,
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
from ._generated.definitions import FOUND, GET_TOP_HEADLINES_DEFINITION, LIST_SOURCES_DEFINITION, LISTED
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    SEARCH_ARTICLES_DEFINITION as SEARCH_ARTICLES_DEFINITION,
)
from ._generated.definitions import (
    SEARCH_ARTICLES_OPERATION_ID as SEARCH_ARTICLES_OPERATION_ID,
)
from ._generated.definitions import (
    SEARCHED as SEARCHED,
)
from .models import (
    Article,
    ArticlePage,
    ArticleSource,
    GetTopHeadlinesInput,
    ListSourcesInput,
    NewsSource,
    SearchArticlesInput,
    SourcesPage,
)

Request = TypeVar("Request")
Page = TypeVar("Page")
HEADLINE_CATEGORIES = ("business", "entertainment", "general", "health", "science", "sports", "technology")

SEARCH_IN_FIELDS = ("title", "description", "content")
LANGUAGES = ("ar", "de", "en", "es", "fr", "he", "it", "nl", "no", "pt", "ru", "sv", "ud", "zh")
SORT_ORDERS = ("publishedAt", "relevancy", "popularity")
_SOURCE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,99}$")
_DOMAIN = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")
_AUTHENTICATION_CODES = ("apiKeyDisabled", "apiKeyInvalid", "apiKeyMissing")
_PARAMETER_CODES = ("parameterInvalid", "parametersMissing", "sourcesTooMany", "sourceDoesNotExist")
_DOCUMENTED_CODES = (
    "apiKeyExhausted",
    "rateLimited",
    "unexpectedError",
    "maximumResultsReached",
    *_AUTHENTICATION_CODES,
    *_PARAMETER_CODES,
)


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("NewsAPI configuration is required")
        if credentials is None:
            raise ValueError("NewsAPI credential source is required")
        self.base_url = validate_base_url(config.base_url or "https://newsapi.org/v2")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("NewsAPI timeout and max response bytes must be positive")
        timeout_seconds = config.timeout_seconds or 15
        self.max_response_bytes = config.max_response_bytes or 2_097_152
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(timeout_seconds)

    def search_articles(self) -> "SearchArticlesOperation":
        """Bind the everything Query to this client."""
        return SearchArticlesOperation(self)

    def get_top_headlines(self) -> "GetTopHeadlinesOperation":
        """Bind the current-headlines Query to this client."""
        return GetTopHeadlinesOperation(self)

    def list_sources(self) -> "ListSourcesOperation":
        """Bind the publisher directory Query to this client."""
        return ListSourcesOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()


class _NewsAPIQuery(Generic[Request, Page]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        path: str,
        happy_branch: str,
        empty_page: Callable[[], Page],
        encode: Callable[[Request], dict[str, str]],
        decode: Callable[[bytes, Request], Page],
    ) -> None:
        if client is None:
            raise ValueError("NewsAPI client is required")
        self.client = client
        self._definition = definition
        self._path = path
        self._happy_branch = happy_branch
        self._empty_page = empty_page
        self._encode = encode
        self._decode = decode

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return self._definition

    async def invoke(self, call: Call, input: Request) -> QueryAttempt[Page]:
        """Validate filters, resolve credentials, and classify a single HTTP request."""
        try:
            parameters = self._encode(input)
        except (ValueError, TypeError, AttributeError) as error:
            message = str(error) if isinstance(error, ValueError) else "invalid NewsAPI filters"
            return self._failed_branch(DEFECT, FailureKind.VALIDATION, message)
        try:
            credentials = await self.client.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return self._failed_branch(
                DEFECT, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        key = credentials.api_key.reveal()
        if not is_header_safe_credential(key):
            return self._failed_branch(
                DEFECT, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        try:
            request = self.client.http_client.build_request(
                "GET",
                self.client.base_url + self._path,
                params=parameters,
                headers={
                    "X-Api-Key": key,
                    "Accept": "application/json",
                    "User-Agent": "superdurable-newsapi/0.21",
                },
            )
        except (httpx.HTTPError, ValueError):
            return self._failed_branch(DEFECT, FailureKind.LOCAL_DEFECT, "NewsAPI request could not be built")
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return QueryAttempt.retry(self._failure(FailureKind.AVAILABILITY, "NewsAPI request failed"))
        if response.status_code != 200:
            return await self._classify_error_response(response)
        try:
            body = await read_bounded_body(response, self.client.max_response_bytes)
        except BodyTooLargeError:
            return self._failed_branch(
                INVALID_RESPONSE,
                FailureKind.RESPONSE_TOO_LARGE,
                "NewsAPI response exceeded the configured limit",
            )
        except ProviderTransportError:
            return QueryAttempt.retry(
                self._failure(FailureKind.AVAILABILITY, "NewsAPI response was interrupted")
            )
        try:
            page = self._decode(body, input)
        except (ValueError, TypeError, KeyError, OverflowError):
            return self._failed_branch(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "NewsAPI response was malformed"
            )
        return QueryAttempt.branch_result(self._happy_branch, page, Receipt())

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, CONNECTOR_ID, self._definition.operation.operation_id, message)

    def _failed_branch(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[Page]:
        return QueryAttempt.branch_result(branch, self._empty_page(), Receipt(), self._failure(kind, message))

    async def _classify_error_response(self, response: httpx.Response) -> QueryAttempt[Page]:
        try:
            body = await read_bounded_body(response, MAX_ERROR_BODY_BYTES)
        except (BodyTooLargeError, ProviderTransportError):
            body = b""
        codes = read_error_tokens(body, ("/code",))
        code = codes[0] if len(codes) == 1 else ""
        described = code if code in _DOCUMENTED_CODES else "no documented error code"
        status = response.status_code
        if code == "apiKeyExhausted":
            return self._failed_branch(
                PROVIDER_REJECTED,
                FailureKind.QUOTA_EXHAUSTED,
                f"NewsAPI reports the API key's request allowance is exhausted ({described})",
            )
        if status == 429:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            return QueryAttempt.retry(
                self._failure(FailureKind.RATE_LIMIT, f"NewsAPI rate limited the request ({described})"),
                delay,
            )
        if status == 408 or status >= 500:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            return QueryAttempt.retry(
                self._failure(FailureKind.AVAILABILITY, f"NewsAPI is temporarily unavailable ({described})"),
                delay,
            )
        if status == 401 or code in _AUTHENTICATION_CODES:
            return self._failed_branch(
                PROVIDER_REJECTED, FailureKind.AUTHENTICATION, f"NewsAPI rejected the API key ({described})"
            )
        if status == 426:
            return self._failed_branch(
                PROVIDER_REJECTED,
                FailureKind.AUTHORIZATION,
                f"NewsAPI's plan does not permit this request ({described})",
            )
        if code in _PARAMETER_CODES:
            return self._failed_branch(
                PROVIDER_REJECTED,
                FailureKind.VALIDATION,
                f"NewsAPI rejected the request parameters ({described})",
            )
        return self._failed_branch(
            PROVIDER_REJECTED,
            FailureKind.PROVIDER_REJECTION,
            f"NewsAPI rejected the request with HTTP {status} ({described})",
        )


class SearchArticlesOperation(_NewsAPIQuery[SearchArticlesInput, ArticlePage]):
    """Search articles through NewsAPI's everything endpoint."""

    def __init__(self, client: Client) -> None:
        super().__init__(
            client,
            SEARCH_ARTICLES_DEFINITION,
            "/everything",
            SEARCHED,
            ArticlePage,
            _encode_search_query,
            _decode_search_page,
        )


class GetTopHeadlinesOperation(_NewsAPIQuery[GetTopHeadlinesInput, ArticlePage]):
    """Read one page of current headlines, defaulting to 20 articles per page."""

    def __init__(self, client: Client) -> None:
        super().__init__(
            client,
            GET_TOP_HEADLINES_DEFINITION,
            "/top-headlines",
            FOUND,
            ArticlePage,
            _encode_headline_query,
            _decode_headline_page,
        )


class ListSourcesOperation(_NewsAPIQuery[ListSourcesInput, SourcesPage]):
    """Read publishers matching the supplied filters. Blank filters include all publishers."""

    def __init__(self, client: Client) -> None:
        super().__init__(
            client,
            LIST_SOURCES_DEFINITION,
            "/top-headlines/sources",
            LISTED,
            SourcesPage,
            _encode_source_query,
            _decode_source_page,
        )


def _encode_search_query(input: SearchArticlesInput) -> dict[str, str]:
    if not isinstance(input, SearchArticlesInput):
        raise ValueError("search input is required")
    if any(
        not isinstance(value, str)
        for value in (
            input.query,
            input.from_time,
            input.to_time,
            input.language,
            input.sort_by,
        )
    ):
        raise ValueError("search input text fields must be strings")
    if any(
        not isinstance(values, (tuple, list)) or any(not isinstance(value, str) for value in values)
        for values in (input.search_in, input.sources, input.domains, input.exclude_domains)
    ):
        raise ValueError("search input selections must be strings")
    if type(input.page_size) is not int or type(input.page) is not int:
        raise ValueError("search input page fields must be integers")
    parameters: dict[str, str] = {}
    if len(input.query) > 500:
        raise ValueError("query must be at most 500 characters")
    if not input.query.strip() and not input.sources and not input.domains:
        raise ValueError("query, sources, or domains must be set")
    if input.query.strip():
        parameters["q"] = input.query
    if any(field not in SEARCH_IN_FIELDS for field in input.search_in):
        raise ValueError("searchIn accepts only title, description, and content")
    if input.search_in:
        parameters["searchIn"] = ",".join(input.search_in)
    if len(input.sources) > 20:
        raise ValueError("sources accepts at most 20 source IDs")
    for name, values, pattern in (
        ("sources", input.sources, _SOURCE_ID),
        ("domains", input.domains, _DOMAIN),
        ("excludeDomains", input.exclude_domains, _DOMAIN),
    ):
        if any(pattern.fullmatch(value) is None for value in values):
            raise ValueError(f"{name} contains an invalid entry")
        if values:
            parameters[name] = ",".join(values)
    from_time = _parse_time(input.from_time, "from")
    to_time = _parse_time(input.to_time, "to")
    if from_time and to_time and from_time > to_time:
        raise ValueError("from must not be after to")
    if input.from_time:
        parameters["from"] = input.from_time
    if input.to_time:
        parameters["to"] = input.to_time
    if input.language:
        if input.language not in LANGUAGES:
            raise ValueError("language must be one of " + ", ".join(LANGUAGES))
        parameters["language"] = input.language
    if input.sort_by:
        if input.sort_by not in SORT_ORDERS:
            raise ValueError("sortBy must be publishedAt, relevancy, or popularity")
        parameters["sortBy"] = input.sort_by
    if not 0 <= input.page_size <= 100:
        raise ValueError("pageSize must be from 1 through 100, or zero for NewsAPI's default")
    if input.page_size:
        parameters["pageSize"] = str(input.page_size)
    if input.page < 0:
        raise ValueError("page must be positive, or zero for the first page")
    if input.page:
        parameters["page"] = str(input.page)
    return parameters


def _parse_time(value: str, name: str) -> datetime | None:
    if not value:
        return None
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=UTC)
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value):
            return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
            raise ValueError
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        raise ValueError(f"{name} must be a date such as 2026-01-05 or an ISO 8601 time") from None


def _encode_source_query(input: ListSourcesInput) -> dict[str, str]:
    if not isinstance(input, ListSourcesInput):
        raise ValueError("source filters are required")
    parameters = _discovery_filters(input.country, input.category)
    if input.language != "":
        if input.language not in LANGUAGES:
            raise ValueError("invalid language")
        parameters["language"] = input.language
    return parameters


def _discovery_filters(country: str, category: str) -> dict[str, str]:
    parameters: dict[str, str] = {}
    if country != "":
        if len(country.encode("utf-8")) != 2 or country.lower() != country:
            raise ValueError("country must be a lowercase two-letter code")
        parameters["country"] = country
    if category != "":
        if category not in HEADLINE_CATEGORIES:
            raise ValueError("invalid category")
        parameters["category"] = category
    return parameters


def _encode_headline_query(input: GetTopHeadlinesInput) -> dict[str, str]:
    if not isinstance(input, GetTopHeadlinesInput):
        raise ValueError("headline filters are required")
    parameters = _discovery_filters(input.country, input.category)
    if not isinstance(input.sources, (tuple, list)):
        raise ValueError("sources must be a list of source IDs")
    if input.sources:
        if parameters or len(input.sources) > 20:
            raise ValueError("sources cannot accompany country or category and accepts at most 20 IDs")
        if any(not _SOURCE_ID.fullmatch(source) for source in input.sources):
            raise ValueError("sources contains an invalid ID")
        parameters["sources"] = ",".join(input.sources)
    if len(input.query.encode("utf-8")) > 500:
        raise ValueError("query exceeds 500 characters")
    if not parameters and not input.query.strip():
        raise ValueError("country, category, sources, or query is required")
    if input.query:
        parameters["q"] = input.query
    if type(input.page_size) is not int or not 0 <= input.page_size <= 100:
        raise ValueError("pageSize must be from 1 through 100, or zero for the default")
    if type(input.page) is not int or input.page < 0:
        raise ValueError("page must be positive, or zero for the first page")
    if input.page_size:
        parameters["pageSize"] = str(input.page_size)
    if input.page:
        parameters["page"] = str(input.page)
    return parameters


def _decode_source_page(body: bytes, input: ListSourcesInput) -> SourcesPage:
    document = json.loads(body)
    if not isinstance(document, dict) or document.get("status") != "ok":
        raise ValueError
    sources = document["sources"]
    if not isinstance(sources, list):
        raise ValueError
    return SourcesPage(tuple(_decode_source(source) for source in sources))


def _decode_source(source: Any) -> NewsSource:
    if source is None:
        return NewsSource()
    if not isinstance(source, dict):
        raise ValueError
    return NewsSource(
        *(
            _string_field(source, name)
            for name in ("id", "name", "description", "url", "category", "language", "country")
        )
    )


def _decode_headline_page(body: bytes, input: GetTopHeadlinesInput) -> ArticlePage:
    return _decode_article_page(body, input.page or 1, input.page_size or 20)


def _decode_search_page(body: bytes, input: SearchArticlesInput) -> ArticlePage:
    return _decode_article_page(body, input.page or 1, input.page_size or 100)


def _decode_article_page(body: bytes, page: int, page_size: int) -> ArticlePage:
    document = json.loads(body)
    if not isinstance(document, dict) or document.get("status") != "ok":
        raise ValueError
    total = document["totalResults"]
    articles_wire = document["articles"]
    if type(total) is not int or total < 0 or not isinstance(articles_wire, list):
        raise ValueError
    if len(articles_wire) > page_size:
        raise ValueError
    articles = tuple(_decode_article(article) for article in articles_wire)
    return ArticlePage(total, articles, page, page * page_size < total)


def _decode_article(value: Any) -> Article:
    if not isinstance(value, dict):
        raise ValueError
    source = value.get("source")
    if source is None:
        source = {}
    if not isinstance(source, dict):
        raise ValueError
    publication_text = _nullable_string_field(value, "publishedAt")
    if publication_text is None:
        publication = datetime.min.replace(tzinfo=UTC)
    else:
        if not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",
            publication_text,
        ):
            raise ValueError
        publication = datetime.fromisoformat(publication_text.replace("Z", "+00:00")).astimezone(UTC)
    return Article(
        ArticleSource(_nullable_string_field(source, "id"), _string_field(source, "name")),
        _nullable_string_field(value, "author"),
        _string_field(value, "title"),
        _nullable_string_field(value, "description"),
        _string_field(value, "url"),
        _nullable_string_field(value, "urlToImage"),
        publication,
        _nullable_string_field(value, "content"),
    )


def _string_field(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _nullable_string_field(document: dict[str, Any], name: str) -> str | None:
    value = document.get(name)
    if value is not None and not isinstance(value, str):
        raise ValueError
    return value


Config.__doc__ = "NewsAPI HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "NewsAPI API key, resolved anew for every provider attempt."
