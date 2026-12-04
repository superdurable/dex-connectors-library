# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Unsplash resource and download tracking Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.unsplash import (
    Collection,
    CollectionList,
    CollectionPage,
    Connection,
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
    TrackedPhotoDownload,
    TrackPhotoDownloadInput,
    User,
    UserPage,
    new_get_collection_step,
    new_get_random_photo_step,
    new_get_topic_step,
    new_get_user_step,
    new_list_collection_photos_step,
    new_list_collections_step,
    new_list_photos_step,
    new_list_topic_photos_step,
    new_list_topics_step,
    new_list_user_photos_step,
    new_search_collections_step,
    new_search_users_step,
    new_track_photo_download_step,
)

CONNECTION_NAME = "unsplash"


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the listed result."
class _ListPhotosCompleted(dex.Step[QueryResult[PhotoList]]):
    def get_step_type(self) -> str:
        return "UnsplashListPhotosCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PhotoList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPhotosFlow(dex.Flow[ListPhotosInput]):
    """List photos from the public editorial feed."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPhotosCompleted()
        self._operation = new_list_photos_step(
            step_type="UnsplashListPhotos",
            step_input_type=ListPhotosInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "List photos from the public editorial feed.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashListPhotosPython"

    def get_steps(self) -> dex.StepList[ListPhotosInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the found result."
class _GetRandomPhotoCompleted(dex.Step[QueryResult[Photo]]):
    def get_step_type(self) -> str:
        return "UnsplashGetRandomPhotoCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Photo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRandomPhotoFlow(dex.Flow[GetRandomPhotoInput]):
    """Read one randomly selected public photo."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRandomPhotoCompleted()
        self._operation = new_get_random_photo_step(
            step_type="UnsplashGetRandomPhoto",
            step_input_type=GetRandomPhotoInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Read one randomly selected public photo.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashGetRandomPhotoPython"

    def get_steps(self) -> dex.StepList[GetRandomPhotoInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the searched result."
class _SearchCollectionsCompleted(dex.Step[QueryResult[CollectionPage]]):
    def get_step_type(self) -> str:
        return "UnsplashSearchCollectionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CollectionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchCollectionsFlow(dex.Flow[SearchCollectionsInput]):
    """Search public photo collections."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchCollectionsCompleted()
        self._operation = new_search_collections_step(
            step_type="UnsplashSearchCollections",
            step_input_type=SearchCollectionsInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Search public photo collections.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashSearchCollectionsPython"

    def get_steps(self) -> dex.StepList[SearchCollectionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the listed result."
class _ListCollectionsCompleted(dex.Step[QueryResult[CollectionList]]):
    def get_step_type(self) -> str:
        return "UnsplashListCollectionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CollectionList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCollectionsFlow(dex.Flow[ListCollectionsInput]):
    """List public photo collections."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCollectionsCompleted()
        self._operation = new_list_collections_step(
            step_type="UnsplashListCollections",
            step_input_type=ListCollectionsInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "List public photo collections.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashListCollectionsPython"

    def get_steps(self) -> dex.StepList[ListCollectionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the found result."
class _GetCollectionCompleted(dex.Step[QueryResult[Collection]]):
    def get_step_type(self) -> str:
        return "UnsplashGetCollectionCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Collection]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCollectionFlow(dex.Flow[GetCollectionInput]):
    """Read one public photo collection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCollectionCompleted()
        self._operation = new_get_collection_step(
            step_type="UnsplashGetCollection",
            step_input_type=GetCollectionInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Read one public photo collection.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashGetCollectionPython"

    def get_steps(self) -> dex.StepList[GetCollectionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the listed result."
class _ListCollectionPhotosCompleted(dex.Step[QueryResult[PhotoList]]):
    def get_step_type(self) -> str:
        return "UnsplashListCollectionPhotosCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PhotoList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCollectionPhotosFlow(dex.Flow[ListCollectionPhotosInput]):
    """List photos in a public collection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCollectionPhotosCompleted()
        self._operation = new_list_collection_photos_step(
            step_type="UnsplashListCollectionPhotos",
            step_input_type=ListCollectionPhotosInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "List photos in a public collection.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashListCollectionPhotosPython"

    def get_steps(self) -> dex.StepList[ListCollectionPhotosInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the found result."
class _GetUserCompleted(dex.Step[QueryResult[User]]):
    def get_step_type(self) -> str:
        return "UnsplashGetUserCompleted"

    def execute(self, context: dex.Context, input: QueryResult[User]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserFlow(dex.Flow[GetUserInput]):
    """Read a public photographer profile."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserCompleted()
        self._operation = new_get_user_step(
            step_type="UnsplashGetUser",
            step_input_type=GetUserInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Read a public photographer profile.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashGetUserPython"

    def get_steps(self) -> dex.StepList[GetUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the listed result."
class _ListUserPhotosCompleted(dex.Step[QueryResult[PhotoList]]):
    def get_step_type(self) -> str:
        return "UnsplashListUserPhotosCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PhotoList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUserPhotosFlow(dex.Flow[ListUserPhotosInput]):
    """List a photographer's public photos."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUserPhotosCompleted()
        self._operation = new_list_user_photos_step(
            step_type="UnsplashListUserPhotos",
            step_input_type=ListUserPhotosInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "List a photographer's public photos.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashListUserPhotosPython"

    def get_steps(self) -> dex.StepList[ListUserPhotosInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the searched result."
class _SearchUsersCompleted(dex.Step[QueryResult[UserPage]]):
    def get_step_type(self) -> str:
        return "UnsplashSearchUsersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchUsersFlow(dex.Flow[SearchUsersInput]):
    """Search public photographer profiles."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchUsersCompleted()
        self._operation = new_search_users_step(
            step_type="UnsplashSearchUsers",
            step_input_type=SearchUsersInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Search public photographer profiles.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashSearchUsersPython"

    def get_steps(self) -> dex.StepList[SearchUsersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the listed result."
class _ListTopicsCompleted(dex.Step[QueryResult[TopicList]]):
    def get_step_type(self) -> str:
        return "UnsplashListTopicsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TopicList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTopicsFlow(dex.Flow[ListTopicsInput]):
    """List public Unsplash topics."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTopicsCompleted()
        self._operation = new_list_topics_step(
            step_type="UnsplashListTopics",
            step_input_type=ListTopicsInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "List public Unsplash topics.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashListTopicsPython"

    def get_steps(self) -> dex.StepList[ListTopicsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the found result."
class _GetTopicCompleted(dex.Step[QueryResult[Topic]]):
    def get_step_type(self) -> str:
        return "UnsplashGetTopicCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Topic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTopicFlow(dex.Flow[GetTopicInput]):
    """Read a public topic by its ID or slug."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTopicCompleted()
        self._operation = new_get_topic_step(
            step_type="UnsplashGetTopic",
            step_input_type=GetTopicInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Read a public topic by its ID or slug.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashGetTopicPython"

    def get_steps(self) -> dex.StepList[GetTopicInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the listed result."
class _ListTopicPhotosCompleted(dex.Step[QueryResult[PhotoList]]):
    def get_step_type(self) -> str:
        return "UnsplashListTopicPhotosCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PhotoList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTopicPhotosFlow(dex.Flow[ListTopicPhotosInput]):
    """List public photos for one topic."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTopicPhotosCompleted()
        self._operation = new_list_topic_photos_step(
            step_type="UnsplashListTopicPhotos",
            step_input_type=ListTopicPhotosInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "List public photos for one topic.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashListTopicPhotosPython"

    def get_steps(self) -> dex.StepList[ListTopicPhotosInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:unsplash group-label:"Unsplash"
# dex:explanation text:"Return the tracked result."
class _TrackPhotoDownloadCompleted(dex.Step[MutationResult[TrackedPhotoDownload]]):
    def get_step_type(self) -> str:
        return "UnsplashTrackPhotoDownloadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TrackedPhotoDownload]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TrackPhotoDownloadFlow(dex.Flow[TrackPhotoDownloadInput]):
    """Track a download-like action in Unsplash."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TrackPhotoDownloadCompleted()
        self._operation = new_track_photo_download_step(
            step_type="UnsplashTrackPhotoDownload",
            step_input_type=TrackPhotoDownloadInput,
            annotations={
                "groupId": "unsplash",
                "groupLabel": "Unsplash",
                "explanation": "Track a download-like action in Unsplash.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            tracked=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UnsplashTrackPhotoDownloadPython"

    def get_steps(self) -> dex.StepList[TrackPhotoDownloadInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
