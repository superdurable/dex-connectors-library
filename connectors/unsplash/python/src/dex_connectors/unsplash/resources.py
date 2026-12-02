# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public Unsplash resources and provider response decoding."""

import json
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Generic, TypeVar
from urllib.parse import quote, urlencode

from dex_connectors.sdk import Call, FailureKind, QueryAttempt, QueryDefinition

from ._generated.definitions import (
    GET_COLLECTION_DEFINITION,
    GET_RANDOM_PHOTO_DEFINITION,
    GET_TOPIC_DEFINITION,
    GET_USER_DEFINITION,
    LIST_COLLECTION_PHOTOS_DEFINITION,
    LIST_COLLECTIONS_DEFINITION,
    LIST_PHOTOS_DEFINITION,
    LIST_TOPIC_PHOTOS_DEFINITION,
    LIST_TOPICS_DEFINITION,
    LIST_USER_PHOTOS_DEFINITION,
    SEARCH_COLLECTIONS_DEFINITION,
    SEARCH_USERS_DEFINITION,
)
from .client import _decode_photo, _failed, _integer, _is_https, _object, _optional_string, _string
from .models import (
    Collection,
    CollectionList,
    CollectionPage,
    GetCollectionInput,
    GetRandomPhotoInput,
    GetTopicInput,
    GetUserInput,
    ListCollectionPhotosInput,
    ListCollectionsInput,
    ListPhotosInput,
    ListTopicPhotosInput,
    ListTopicsInput,
    ListUserPhotosInput,
    Photo,
    PhotoList,
    SearchCollectionsInput,
    SearchUsersInput,
    Topic,
    TopicList,
    User,
    UserPage,
)

if TYPE_CHECKING:
    from .client import Client

Input = TypeVar("Input")
Output = TypeVar("Output")


class _ResourceQuery(Generic[Input, Output]):
    _definition: QueryDefinition
    _happy: str
    _empty: Callable[[], Output]
    _path: Callable[[Input], str]
    _decode: Callable[[Any], Output]

    def __init__(self, client: "Client") -> None:
        if client is None:
            raise ValueError("Unsplash client is required")
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation contract."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Validate the input, send one GET, and classify the response."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            path = self._path(input)
        except ValueError:
            return _failed(
                operation, "defect", empty, FailureKind.VALIDATION, "Unsplash request input is invalid"
            )
        return await self._client.get(
            call,
            operation,
            path,
            empty,
            self._happy,
            "notFound",
            "Unsplash rejected the request with HTTP",
            self._decode,
            public_resource=True,
        )


def _path_id(value: str) -> str:
    if not value or value.strip() != value or any(character in value for character in "/?&#"):
        raise ValueError("invalid resource identity")
    return quote(value, safe="$&+:=@")


def _paging(page: int, per_page: int) -> dict[str, str]:
    if type(page) is not int or type(per_page) is not int or page < 0 or not 0 <= per_page <= 30:
        raise ValueError("invalid pagination")
    return {name: str(value) for name, value in (("page", page), ("per_page", per_page)) if value}


def _with_query(path: str, parameters: dict[str, str]) -> str:
    return path + "?" + urlencode(sorted(parameters.items())) if parameters else path


def _search_path(path: str, query: str, page: int, per_page: int) -> str:
    if not query.strip():
        raise ValueError("search phrase is required")
    return _with_query(path, {**_paging(page, per_page), "query": query})


def _ordered_photo_path(input: ListPhotosInput) -> str:
    if input.order_by not in ("", "latest", "oldest", "popular"):
        raise ValueError("invalid photo order")
    parameters = _paging(input.page, input.per_page)
    if input.order_by:
        parameters["order_by"] = input.order_by
    return _with_query("/photos", parameters)


def _random_photo_path(input: GetRandomPhotoInput) -> str:
    if input.orientation not in ("", "landscape", "portrait", "squarish"):
        raise ValueError("invalid orientation")
    return _with_query(
        "/photos/random",
        {
            name: value
            for name, value in (("query", input.query), ("orientation", input.orientation))
            if value
        },
    )


def _items(value: Any, decode: Callable[[Any], Output]) -> tuple[Output, ...]:
    if not isinstance(value, list):
        raise ValueError("expected a list")
    return tuple(decode(item) for item in value)


def _photo_list(value: Any) -> PhotoList:
    return PhotoList(_items(value, _decode_photo))


def _html_url(value: dict[str, Any]) -> str:
    url = _string(_object(value.get("links") or {}), "html")
    if not _is_https(url):
        raise ValueError("invalid attribution URL")
    return url


def _collection(value: Any) -> Collection:
    document = _object(value)
    identifier = document.get("id")
    if "id" in document and not isinstance(identifier, str):
        identifier = json.dumps(identifier, separators=(",", ":"), ensure_ascii=False)
    title = _string(document, "title")
    count = _integer(document, "total_photos")
    if not identifier or not title or count < 0:
        raise ValueError("invalid collection")
    return Collection(
        identifier, title, _optional_string(document, "description"), _html_url(document), count
    )


def _collection_list(value: Any) -> CollectionList:
    return CollectionList(_items(value, _collection))


def _counts(document: dict[str, Any]) -> tuple[int, int]:
    total = _integer(document, "total")
    total_pages = _integer(document, "total_pages")
    if total < 0 or total_pages < 0:
        raise ValueError("invalid search counts")
    return total, total_pages


def _collection_page(value: Any) -> CollectionPage:
    document = _object(value)
    return CollectionPage(*_counts(document), _items(document.get("results"), _collection))


def _user(value: Any) -> User:
    document = _object(value)
    identity = _string(document, "id")
    username = _string(document, "username")
    name = _string(document, "name")
    if not identity or not username or not name:
        raise ValueError("invalid profile")
    return User(identity, username, name, _html_url(document))


def _user_page(value: Any) -> UserPage:
    document = _object(value)
    return UserPage(*_counts(document), _items(document.get("results"), _user))


def _topic(value: Any) -> Topic:
    document = _object(value)
    identity = _string(document, "id")
    slug = _string(document, "slug")
    title = _string(document, "title")
    if not identity or not slug or not title:
        raise ValueError("invalid topic")
    return Topic(identity, slug, title, _html_url(document))


def _topic_list(value: Any) -> TopicList:
    return TopicList(_items(value, _topic))


class ListPhotosOperation(_ResourceQuery[ListPhotosInput, PhotoList]):
    """List photos from the public editorial feed."""

    _definition = LIST_PHOTOS_DEFINITION
    _happy = "listed"
    _empty = staticmethod(PhotoList)
    _path = staticmethod(_ordered_photo_path)
    _decode = staticmethod(_photo_list)


class GetRandomPhotoOperation(_ResourceQuery[GetRandomPhotoInput, Photo]):
    """Read one randomly selected public photo."""

    _definition = GET_RANDOM_PHOTO_DEFINITION
    _happy = "found"
    _empty = staticmethod(Photo)
    _path = staticmethod(_random_photo_path)
    _decode = staticmethod(_decode_photo)


class SearchCollectionsOperation(_ResourceQuery[SearchCollectionsInput, CollectionPage]):
    """Search public photo collections."""

    _definition = SEARCH_COLLECTIONS_DEFINITION
    _happy = "searched"
    _empty = staticmethod(CollectionPage)
    _path = staticmethod(
        lambda input: _search_path("/search/collections", input.query, input.page, input.per_page)
    )
    _decode = staticmethod(_collection_page)


class ListCollectionsOperation(_ResourceQuery[ListCollectionsInput, CollectionList]):
    """List public photo collections."""

    _definition = LIST_COLLECTIONS_DEFINITION
    _happy = "listed"
    _empty = staticmethod(CollectionList)
    _path = staticmethod(lambda input: _with_query("/collections", _paging(input.page, input.per_page)))
    _decode = staticmethod(_collection_list)


class GetCollectionOperation(_ResourceQuery[GetCollectionInput, Collection]):
    """Read one public photo collection."""

    _definition = GET_COLLECTION_DEFINITION
    _happy = "found"
    _empty = staticmethod(Collection)
    _path = staticmethod(lambda input: f"/collections/{_path_id(input.id)}")
    _decode = staticmethod(_collection)


class ListCollectionPhotosOperation(_ResourceQuery[ListCollectionPhotosInput, PhotoList]):
    """List photos in a public collection."""

    _definition = LIST_COLLECTION_PHOTOS_DEFINITION
    _happy = "listed"
    _empty = staticmethod(PhotoList)
    _path = staticmethod(
        lambda input: _with_query(
            f"/collections/{_path_id(input.id)}/photos", _paging(input.page, input.per_page)
        )
    )
    _decode = staticmethod(_photo_list)


class GetUserOperation(_ResourceQuery[GetUserInput, User]):
    """Read a public photographer profile."""

    _definition = GET_USER_DEFINITION
    _happy = "found"
    _empty = staticmethod(User)
    _path = staticmethod(lambda input: f"/users/{_path_id(input.username)}")
    _decode = staticmethod(_user)


class ListUserPhotosOperation(_ResourceQuery[ListUserPhotosInput, PhotoList]):
    """List a photographer's public photos."""

    _definition = LIST_USER_PHOTOS_DEFINITION
    _happy = "listed"
    _empty = staticmethod(PhotoList)
    _path = staticmethod(
        lambda input: _with_query(
            f"/users/{_path_id(input.username)}/photos", _paging(input.page, input.per_page)
        )
    )
    _decode = staticmethod(_photo_list)


class SearchUsersOperation(_ResourceQuery[SearchUsersInput, UserPage]):
    """Search public photographer profiles."""

    _definition = SEARCH_USERS_DEFINITION
    _happy = "searched"
    _empty = staticmethod(UserPage)
    _path = staticmethod(lambda input: _search_path("/search/users", input.query, input.page, input.per_page))
    _decode = staticmethod(_user_page)


class ListTopicsOperation(_ResourceQuery[ListTopicsInput, TopicList]):
    """List public Unsplash topics."""

    _definition = LIST_TOPICS_DEFINITION
    _happy = "listed"
    _empty = staticmethod(TopicList)
    _path = staticmethod(lambda input: _with_query("/topics", _paging(input.page, input.per_page)))
    _decode = staticmethod(_topic_list)


class GetTopicOperation(_ResourceQuery[GetTopicInput, Topic]):
    """Read a public topic by its ID or slug."""

    _definition = GET_TOPIC_DEFINITION
    _happy = "found"
    _empty = staticmethod(Topic)
    _path = staticmethod(lambda input: f"/topics/{_path_id(input.id)}")
    _decode = staticmethod(_topic)


class ListTopicPhotosOperation(_ResourceQuery[ListTopicPhotosInput, PhotoList]):
    """List public photos for one topic."""

    _definition = LIST_TOPIC_PHOTOS_DEFINITION
    _happy = "listed"
    _empty = staticmethod(PhotoList)
    _path = staticmethod(
        lambda input: _with_query(f"/topics/{_path_id(input.id)}/photos", _paging(input.page, input.per_page))
    )
    _decode = staticmethod(_photo_list)
