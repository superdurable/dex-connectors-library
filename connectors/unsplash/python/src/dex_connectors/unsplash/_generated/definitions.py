# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "unsplash"
PROVIDER = "unsplash"
SEARCH_PHOTOS_OPERATION_ID = "searchPhotos"
GET_PHOTO_OPERATION_ID = "getPhoto"
LIST_PHOTOS_OPERATION_ID = "listPhotos"
GET_RANDOM_PHOTO_OPERATION_ID = "getRandomPhoto"
SEARCH_COLLECTIONS_OPERATION_ID = "searchCollections"
LIST_COLLECTIONS_OPERATION_ID = "listCollections"
GET_COLLECTION_OPERATION_ID = "getCollection"
LIST_COLLECTION_PHOTOS_OPERATION_ID = "listCollectionPhotos"
GET_USER_OPERATION_ID = "getUser"
LIST_USER_PHOTOS_OPERATION_ID = "listUserPhotos"
SEARCH_USERS_OPERATION_ID = "searchUsers"
LIST_TOPICS_OPERATION_ID = "listTopics"
GET_TOPIC_OPERATION_ID = "getTopic"
LIST_TOPIC_PHOTOS_OPERATION_ID = "listTopicPhotos"
TRACK_PHOTO_DOWNLOAD_OPERATION_ID = "trackPhotoDownload"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"
TRACKED = "tracked"
UNCERTAIN = "uncertain"

SEARCH_PHOTOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_PHOTOS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Unsplash returned a page of photos, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the search or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PHOTO_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PHOTO_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Unsplash returned the photo.", False),
        BranchDefinition(NOT_FOUND, "No photo has that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PHOTOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PHOTOS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Unsplash returned the public listPhotos data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RANDOM_PHOTO_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RANDOM_PHOTO_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Unsplash returned the public getRandomPhoto data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_COLLECTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_COLLECTIONS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Unsplash returned the public searchCollections data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_COLLECTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COLLECTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Unsplash returned the public listCollections data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_COLLECTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COLLECTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Unsplash returned the public getCollection data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_COLLECTION_PHOTOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COLLECTION_PHOTOS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Unsplash returned the public listCollectionPhotos data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Unsplash returned the public getUser data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USER_PHOTOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USER_PHOTOS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Unsplash returned the public listUserPhotos data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_USERS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Unsplash returned the public searchUsers data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TOPICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TOPICS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Unsplash returned the public listTopics data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TOPIC_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TOPIC_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Unsplash returned the public getTopic data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TOPIC_PHOTOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TOPIC_PHOTOS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Unsplash returned the public listTopicPhotos data.", False),
        BranchDefinition(NOT_FOUND, "The requested public resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash rejected the request or application key.", True),
        BranchDefinition(INVALID_RESPONSE, "Unsplash returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

TRACK_PHOTO_DOWNLOAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRACK_PHOTO_DOWNLOAD_OPERATION_ID),
    (
        BranchDefinition(TRACKED, "Unsplash recorded the download event and returned an image URL.", False),
        BranchDefinition(NOT_FOUND, "The photo does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Unsplash conclusively rejected the event or application key.", True),
        BranchDefinition(UNCERTAIN, "The event may have been recorded but its outcome cannot be confirmed after bounded sends.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
