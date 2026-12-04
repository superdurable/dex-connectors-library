# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_COLLECTION_DEFINITION, GET_PHOTO_DEFINITION, GET_RANDOM_PHOTO_DEFINITION, GET_TOPIC_DEFINITION, GET_USER_DEFINITION, LIST_COLLECTIONS_DEFINITION, LIST_COLLECTION_PHOTOS_DEFINITION, LIST_PHOTOS_DEFINITION, LIST_TOPICS_DEFINITION, LIST_TOPIC_PHOTOS_DEFINITION, LIST_USER_PHOTOS_DEFINITION, SEARCH_COLLECTIONS_DEFINITION, SEARCH_PHOTOS_DEFINITION, SEARCH_USERS_DEFINITION, TRACK_PHOTO_DOWNLOAD_DEFINITION
from ..models import Collection, CollectionList, CollectionPage, GetCollectionInput, GetPhotoInput, GetRandomPhotoInput, GetTopicInput, GetUserInput, ListCollectionPhotosInput, ListCollectionsInput, ListPhotosInput, ListTopicPhotosInput, ListTopicsInput, ListUserPhotosInput, Photo, PhotoList, PhotoPage, SearchCollectionsInput, SearchPhotosInput, SearchUsersInput, Topic, TopicList, TrackPhotoDownloadInput, TrackedPhotoDownload, User, UserPage

class Connection:

    __slots__ = ('_search_photos', '_get_photo', '_list_photos', '_get_random_photo', '_search_collections', '_list_collections', '_get_collection', '_list_collection_photos', '_get_user', '_list_user_photos', '_search_users', '_list_topics', '_get_topic', '_list_topic_photos', '_track_photo_download', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        search_photos: Query[SearchPhotosInput, PhotoPage],
        get_photo: Query[GetPhotoInput, Photo],
        list_photos: Query[ListPhotosInput, PhotoList],
        get_random_photo: Query[GetRandomPhotoInput, Photo],
        search_collections: Query[SearchCollectionsInput, CollectionPage],
        list_collections: Query[ListCollectionsInput, CollectionList],
        get_collection: Query[GetCollectionInput, Collection],
        list_collection_photos: Query[ListCollectionPhotosInput, PhotoList],
        get_user: Query[GetUserInput, User],
        list_user_photos: Query[ListUserPhotosInput, PhotoList],
        search_users: Query[SearchUsersInput, UserPage],
        list_topics: Query[ListTopicsInput, TopicList],
        get_topic: Query[GetTopicInput, Topic],
        list_topic_photos: Query[ListTopicPhotosInput, PhotoList],
        track_photo_download: Mutation[TrackPhotoDownloadInput, TrackedPhotoDownload],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or search_photos is None or get_photo is None or list_photos is None or get_random_photo is None or search_collections is None or list_collections is None or get_collection is None or list_collection_photos is None or get_user is None or list_user_photos is None or search_users is None or list_topics is None or get_topic is None or list_topic_photos is None or track_photo_download is None:
            raise ValueError("Unsplash connection provider and operations are required")
        if search_photos.definition().operation != SEARCH_PHOTOS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if get_photo.definition().operation != GET_PHOTO_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if list_photos.definition().operation != LIST_PHOTOS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if get_random_photo.definition().operation != GET_RANDOM_PHOTO_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if search_collections.definition().operation != SEARCH_COLLECTIONS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if list_collections.definition().operation != LIST_COLLECTIONS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if get_collection.definition().operation != GET_COLLECTION_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if list_collection_photos.definition().operation != LIST_COLLECTION_PHOTOS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if list_user_photos.definition().operation != LIST_USER_PHOTOS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if search_users.definition().operation != SEARCH_USERS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if list_topics.definition().operation != LIST_TOPICS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if get_topic.definition().operation != GET_TOPIC_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if list_topic_photos.definition().operation != LIST_TOPIC_PHOTOS_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        if track_photo_download.definition().operation != TRACK_PHOTO_DOWNLOAD_DEFINITION.operation:
            raise ValueError("Unsplash connection operation identity differs")
        self.reference = reference
        self._search_photos = search_photos
        self._get_photo = get_photo
        self._list_photos = list_photos
        self._get_random_photo = get_random_photo
        self._search_collections = search_collections
        self._list_collections = list_collections
        self._get_collection = get_collection
        self._list_collection_photos = list_collection_photos
        self._get_user = get_user
        self._list_user_photos = list_user_photos
        self._search_users = search_users
        self._list_topics = list_topics
        self._get_topic = get_topic
        self._list_topic_photos = list_topic_photos
        self._track_photo_download = track_photo_download
        self._client = client

    def search_photos(self) -> Query[SearchPhotosInput, PhotoPage]:
        return self._search_photos

    def get_photo(self) -> Query[GetPhotoInput, Photo]:
        return self._get_photo

    def list_photos(self) -> Query[ListPhotosInput, PhotoList]:
        return self._list_photos

    def get_random_photo(self) -> Query[GetRandomPhotoInput, Photo]:
        return self._get_random_photo

    def search_collections(self) -> Query[SearchCollectionsInput, CollectionPage]:
        return self._search_collections

    def list_collections(self) -> Query[ListCollectionsInput, CollectionList]:
        return self._list_collections

    def get_collection(self) -> Query[GetCollectionInput, Collection]:
        return self._get_collection

    def list_collection_photos(self) -> Query[ListCollectionPhotosInput, PhotoList]:
        return self._list_collection_photos

    def get_user(self) -> Query[GetUserInput, User]:
        return self._get_user

    def list_user_photos(self) -> Query[ListUserPhotosInput, PhotoList]:
        return self._list_user_photos

    def search_users(self) -> Query[SearchUsersInput, UserPage]:
        return self._search_users

    def list_topics(self) -> Query[ListTopicsInput, TopicList]:
        return self._list_topics

    def get_topic(self) -> Query[GetTopicInput, Topic]:
        return self._get_topic

    def list_topic_photos(self) -> Query[ListTopicPhotosInput, PhotoList]:
        return self._list_topic_photos

    def track_photo_download(self) -> Mutation[TrackPhotoDownloadInput, TrackedPhotoDownload]:
        return self._track_photo_download

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "unsplash.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Unsplash connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.unsplash.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Unsplash client is required")
    return Connection(reference, client.search_photos(), client.get_photo(), client.list_photos(), client.get_random_photo(), client.search_collections(), client.list_collections(), client.get_collection(), client.list_collection_photos(), client.get_user(), client.list_user_photos(), client.search_users(), client.list_topics(), client.get_topic(), client.list_topic_photos(), client.track_photo_download(), client)

setattr(new_connection, '__module__', 'dex_connectors.unsplash.connection')


def new_connection_with_operations(
    search_photos: Query[SearchPhotosInput, PhotoPage],
    get_photo: Query[GetPhotoInput, Photo],
    list_photos: Query[ListPhotosInput, PhotoList],
    get_random_photo: Query[GetRandomPhotoInput, Photo],
    search_collections: Query[SearchCollectionsInput, CollectionPage],
    list_collections: Query[ListCollectionsInput, CollectionList],
    get_collection: Query[GetCollectionInput, Collection],
    list_collection_photos: Query[ListCollectionPhotosInput, PhotoList],
    get_user: Query[GetUserInput, User],
    list_user_photos: Query[ListUserPhotosInput, PhotoList],
    search_users: Query[SearchUsersInput, UserPage],
    list_topics: Query[ListTopicsInput, TopicList],
    get_topic: Query[GetTopicInput, Topic],
    list_topic_photos: Query[ListTopicPhotosInput, PhotoList],
    track_photo_download: Mutation[TrackPhotoDownloadInput, TrackedPhotoDownload],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, search_photos, get_photo, list_photos, get_random_photo, search_collections, list_collections, get_collection, list_collection_photos, get_user, list_user_photos, search_users, list_topics, get_topic, list_topic_photos, track_photo_download)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.unsplash.connection')


class CredentialMaterialError(ValueError):
    "Stored Unsplash credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Unsplash stored credential does not match the connector credential fields")
        if set(material) - set(('access_key',)):
            raise CredentialMaterialError("Unsplash stored credential does not match the connector credential fields")
        access_key = material.get("access_key")
        if access_key is not None and not (isinstance(access_key, str)):
            raise CredentialMaterialError("Unsplash credential access_key has an invalid type")
        if not access_key:
            raise CredentialMaterialError("Unsplash credential access_key is required")
        return Credentials(SecretString(access_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Unsplash connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Unsplash project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Unsplash project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.unsplash.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Unsplash configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Unsplash configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Unsplash configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Unsplash configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
