# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Collection, CollectionList, CollectionPage, GetCollectionInput, GetPhotoInput, GetRandomPhotoInput, GetTopicInput, GetUserInput, ListCollectionPhotosInput, ListCollectionsInput, ListPhotosInput, ListTopicPhotosInput, ListTopicsInput, ListUserPhotosInput, Photo, PhotoList, PhotoPage, SearchCollectionsInput, SearchPhotosInput, SearchUsersInput, Topic, TopicList, TrackPhotoDownloadInput, TrackedPhotoDownload, User, UserPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_COLLECTION_DEFINITION, GET_PHOTO_DEFINITION, GET_RANDOM_PHOTO_DEFINITION, GET_TOPIC_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COLLECTIONS_DEFINITION, LIST_COLLECTION_PHOTOS_DEFINITION, LIST_PHOTOS_DEFINITION, LIST_TOPICS_DEFINITION, LIST_TOPIC_PHOTOS_DEFINITION, LIST_USER_PHOTOS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCHED, SEARCH_COLLECTIONS_DEFINITION, SEARCH_PHOTOS_DEFINITION, SEARCH_USERS_DEFINITION, TRACKED, TRACK_PHOTO_DOWNLOAD_DEFINITION, UNCERTAIN

def search_photos_searched(value: PhotoPage, failure: Failure | None = None) -> Case[PhotoPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_photos_searched, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_photos_provider_rejected(value: PhotoPage, failure: Failure | None = None) -> Case[PhotoPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_photos_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_photos_invalid_response(value: PhotoPage, failure: Failure | None = None) -> Case[PhotoPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_photos_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_photos_defect(value: PhotoPage, failure: Failure | None = None) -> Case[PhotoPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_photos_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_photos_retry(failure: Failure, after_seconds: float = 0) -> Case[PhotoPage]:
    return Case.retry(failure, after_seconds)

setattr(search_photos_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_photos_searched_default_photos() -> Case[PhotoPage]:
    return Case.branch_result(SEARCHED, PhotoPage(total=1, total_pages=1, photos=(Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'),)))

setattr(search_photos_searched_default_photos, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_found(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_photo_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_not_found(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_photo_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_provider_rejected(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_photo_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_invalid_response(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_photo_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_defect(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_photo_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_retry(failure: Failure, after_seconds: float = 0) -> Case[Photo]:
    return Case.retry(failure, after_seconds)

setattr(get_photo_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_photo_found_default_photo() -> Case[Photo]:
    return Case.branch_result(FOUND, Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'))

setattr(get_photo_found_default_photo, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_listed(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_photos_listed, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_not_found(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_photos_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_provider_rejected(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_photos_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_invalid_response(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_photos_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_defect(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_photos_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_retry(failure: Failure, after_seconds: float = 0) -> Case[PhotoList]:
    return Case.retry(failure, after_seconds)

setattr(list_photos_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_photos_default() -> Case[PhotoList]:
    return Case.branch_result(LISTED, PhotoList(photos=(Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'),)))

setattr(list_photos_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_found(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_random_photo_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_not_found(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_random_photo_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_provider_rejected(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_random_photo_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_invalid_response(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_random_photo_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_defect(value: Photo, failure: Failure | None = None) -> Case[Photo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_random_photo_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_retry(failure: Failure, after_seconds: float = 0) -> Case[Photo]:
    return Case.retry(failure, after_seconds)

setattr(get_random_photo_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_random_photo_default() -> Case[Photo]:
    return Case.branch_result(FOUND, Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'))

setattr(get_random_photo_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_searched(value: CollectionPage, failure: Failure | None = None) -> Case[CollectionPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_collections_searched, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_not_found(value: CollectionPage, failure: Failure | None = None) -> Case[CollectionPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_collections_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_provider_rejected(value: CollectionPage, failure: Failure | None = None) -> Case[CollectionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_collections_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_invalid_response(value: CollectionPage, failure: Failure | None = None) -> Case[CollectionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_collections_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_defect(value: CollectionPage, failure: Failure | None = None) -> Case[CollectionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_collections_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectionPage]:
    return Case.retry(failure, after_seconds)

setattr(search_collections_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_collections_default() -> Case[CollectionPage]:
    return Case.branch_result(SEARCHED, CollectionPage(total=1, total_pages=1, collections=(Collection(id='206', title='Office', description='Workspaces', html_url='https://unsplash.com/collections/206/office', total_photos=12),)))

setattr(search_collections_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_listed(value: CollectionList, failure: Failure | None = None) -> Case[CollectionList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_collections_listed, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_not_found(value: CollectionList, failure: Failure | None = None) -> Case[CollectionList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_collections_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_provider_rejected(value: CollectionList, failure: Failure | None = None) -> Case[CollectionList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_collections_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_invalid_response(value: CollectionList, failure: Failure | None = None) -> Case[CollectionList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_collections_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_defect(value: CollectionList, failure: Failure | None = None) -> Case[CollectionList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_collections_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectionList]:
    return Case.retry(failure, after_seconds)

setattr(list_collections_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collections_default() -> Case[CollectionList]:
    return Case.branch_result(LISTED, CollectionList(collections=(Collection(id='206', title='Office', description='Workspaces', html_url='https://unsplash.com/collections/206/office', total_photos=12),)))

setattr(list_collections_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_found(value: Collection, failure: Failure | None = None) -> Case[Collection]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_collection_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_not_found(value: Collection, failure: Failure | None = None) -> Case[Collection]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_collection_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_provider_rejected(value: Collection, failure: Failure | None = None) -> Case[Collection]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_collection_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_invalid_response(value: Collection, failure: Failure | None = None) -> Case[Collection]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_collection_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_defect(value: Collection, failure: Failure | None = None) -> Case[Collection]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_collection_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_retry(failure: Failure, after_seconds: float = 0) -> Case[Collection]:
    return Case.retry(failure, after_seconds)

setattr(get_collection_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_collection_default() -> Case[Collection]:
    return Case.branch_result(FOUND, Collection(id='206', title='Office', description='Workspaces', html_url='https://unsplash.com/collections/206/office', total_photos=12))

setattr(get_collection_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_listed(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_collection_photos_listed, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_not_found(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_collection_photos_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_provider_rejected(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_collection_photos_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_invalid_response(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_collection_photos_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_defect(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_collection_photos_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_retry(failure: Failure, after_seconds: float = 0) -> Case[PhotoList]:
    return Case.retry(failure, after_seconds)

setattr(list_collection_photos_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_collection_photos_default() -> Case[PhotoList]:
    return Case.branch_result(LISTED, PhotoList(photos=(Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'),)))

setattr(list_collection_photos_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_not_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_provider_rejected(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_invalid_response(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_defect(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[User]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_user_default() -> Case[User]:
    return Case.branch_result(FOUND, User(id='user-1', username='photographer', name='A. Photographer', html_url='https://unsplash.com/@photographer'))

setattr(get_user_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_listed(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_user_photos_listed, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_not_found(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_user_photos_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_provider_rejected(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_user_photos_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_invalid_response(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_user_photos_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_defect(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_user_photos_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_retry(failure: Failure, after_seconds: float = 0) -> Case[PhotoList]:
    return Case.retry(failure, after_seconds)

setattr(list_user_photos_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_user_photos_default() -> Case[PhotoList]:
    return Case.branch_result(LISTED, PhotoList(photos=(Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'),)))

setattr(list_user_photos_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_searched(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_users_searched, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_not_found(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_users_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_provider_rejected(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_users_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_invalid_response(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_users_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_defect(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_users_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_retry(failure: Failure, after_seconds: float = 0) -> Case[UserPage]:
    return Case.retry(failure, after_seconds)

setattr(search_users_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def search_users_default() -> Case[UserPage]:
    return Case.branch_result(SEARCHED, UserPage(total=1, total_pages=1, users=(User(id='user-1', username='photographer', name='A. Photographer', html_url='https://unsplash.com/@photographer'),)))

setattr(search_users_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_listed(value: TopicList, failure: Failure | None = None) -> Case[TopicList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_topics_listed, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_not_found(value: TopicList, failure: Failure | None = None) -> Case[TopicList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_topics_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_provider_rejected(value: TopicList, failure: Failure | None = None) -> Case[TopicList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_topics_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_invalid_response(value: TopicList, failure: Failure | None = None) -> Case[TopicList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_topics_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_defect(value: TopicList, failure: Failure | None = None) -> Case[TopicList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_topics_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicList]:
    return Case.retry(failure, after_seconds)

setattr(list_topics_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topics_default() -> Case[TopicList]:
    return Case.branch_result(LISTED, TopicList(topics=(Topic(id='topic-1', slug='architecture', title='Architecture', html_url='https://unsplash.com/t/architecture'),)))

setattr(list_topics_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_topic_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_not_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_topic_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_provider_rejected(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_topic_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_invalid_response(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_topic_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_defect(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_topic_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[Topic]:
    return Case.retry(failure, after_seconds)

setattr(get_topic_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def get_topic_default() -> Case[Topic]:
    return Case.branch_result(FOUND, Topic(id='topic-1', slug='architecture', title='Architecture', html_url='https://unsplash.com/t/architecture'))

setattr(get_topic_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_listed(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_topic_photos_listed, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_not_found(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_topic_photos_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_provider_rejected(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_topic_photos_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_invalid_response(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_topic_photos_invalid_response, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_defect(value: PhotoList, failure: Failure | None = None) -> Case[PhotoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_topic_photos_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_retry(failure: Failure, after_seconds: float = 0) -> Case[PhotoList]:
    return Case.retry(failure, after_seconds)

setattr(list_topic_photos_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def list_topic_photos_default() -> Case[PhotoList]:
    return Case.branch_result(LISTED, PhotoList(photos=(Photo(id='office-1', description='A sunlit office', alt_description='sunlit office interior', html_url='https://unsplash.com/photos/office-1', regular_url='https://images.unsplash.com/photo-office-1', photographer_name='A. Photographer', photographer_url='https://unsplash.com/@photographer'),)))

setattr(list_topic_photos_default, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_tracked(value: TrackedPhotoDownload, failure: Failure | None = None) -> Case[TrackedPhotoDownload]:
    return Case.branch_result(TRACKED, value, failure)

setattr(track_photo_download_tracked, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_not_found(value: TrackedPhotoDownload, failure: Failure | None = None) -> Case[TrackedPhotoDownload]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(track_photo_download_not_found, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_provider_rejected(value: TrackedPhotoDownload, failure: Failure | None = None) -> Case[TrackedPhotoDownload]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(track_photo_download_provider_rejected, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_uncertain(value: TrackedPhotoDownload, failure: Failure) -> Case[TrackedPhotoDownload]:
    return Case.uncertain(value, failure)

setattr(track_photo_download_uncertain, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_defect(value: TrackedPhotoDownload, failure: Failure | None = None) -> Case[TrackedPhotoDownload]:
    return Case.branch_result(DEFECT, value, failure)

setattr(track_photo_download_defect, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_retry(failure: Failure, after_seconds: float = 0) -> Case[TrackedPhotoDownload]:
    return Case.retry(failure, after_seconds)

setattr(track_photo_download_retry, '__module__', "dex_connectors.unsplash.unsplashmock")

def track_photo_download_tracked_default_photo() -> Case[TrackedPhotoDownload]:
    return Case.branch_result(TRACKED, TrackedPhotoDownload(url='https://images.unsplash.com/photo-office-1'))

setattr(track_photo_download_tracked_default_photo, '__module__', "dex_connectors.unsplash.unsplashmock")


class Mock:

    def __init__(self, connection_name: str = "unsplash") -> None:
        self.search_photos_script: Query[SearchPhotosInput, PhotoPage] = Query(SEARCH_PHOTOS_DEFINITION)
        self.search_photos_script.default(search_photos_searched_default_photos())
        self.get_photo_script: Query[GetPhotoInput, Photo] = Query(GET_PHOTO_DEFINITION)
        self.get_photo_script.default(get_photo_found_default_photo())
        self.list_photos_script: Query[ListPhotosInput, PhotoList] = Query(LIST_PHOTOS_DEFINITION)
        self.list_photos_script.default(list_photos_default())
        self.get_random_photo_script: Query[GetRandomPhotoInput, Photo] = Query(GET_RANDOM_PHOTO_DEFINITION)
        self.get_random_photo_script.default(get_random_photo_default())
        self.search_collections_script: Query[SearchCollectionsInput, CollectionPage] = Query(SEARCH_COLLECTIONS_DEFINITION)
        self.search_collections_script.default(search_collections_default())
        self.list_collections_script: Query[ListCollectionsInput, CollectionList] = Query(LIST_COLLECTIONS_DEFINITION)
        self.list_collections_script.default(list_collections_default())
        self.get_collection_script: Query[GetCollectionInput, Collection] = Query(GET_COLLECTION_DEFINITION)
        self.get_collection_script.default(get_collection_default())
        self.list_collection_photos_script: Query[ListCollectionPhotosInput, PhotoList] = Query(LIST_COLLECTION_PHOTOS_DEFINITION)
        self.list_collection_photos_script.default(list_collection_photos_default())
        self.get_user_script: Query[GetUserInput, User] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_default())
        self.list_user_photos_script: Query[ListUserPhotosInput, PhotoList] = Query(LIST_USER_PHOTOS_DEFINITION)
        self.list_user_photos_script.default(list_user_photos_default())
        self.search_users_script: Query[SearchUsersInput, UserPage] = Query(SEARCH_USERS_DEFINITION)
        self.search_users_script.default(search_users_default())
        self.list_topics_script: Query[ListTopicsInput, TopicList] = Query(LIST_TOPICS_DEFINITION)
        self.list_topics_script.default(list_topics_default())
        self.get_topic_script: Query[GetTopicInput, Topic] = Query(GET_TOPIC_DEFINITION)
        self.get_topic_script.default(get_topic_default())
        self.list_topic_photos_script: Query[ListTopicPhotosInput, PhotoList] = Query(LIST_TOPIC_PHOTOS_DEFINITION)
        self.list_topic_photos_script.default(list_topic_photos_default())
        self.track_photo_download_script: Mutation[TrackPhotoDownloadInput, TrackedPhotoDownload] = Mutation(TRACK_PHOTO_DOWNLOAD_DEFINITION)
        self.track_photo_download_script.default(track_photo_download_tracked_default_photo())
        self._connection = new_connection_with_operations(
            search_photos=self.search_photos_script,
            get_photo=self.get_photo_script,
            list_photos=self.list_photos_script,
            get_random_photo=self.get_random_photo_script,
            search_collections=self.search_collections_script,
            list_collections=self.list_collections_script,
            get_collection=self.get_collection_script,
            list_collection_photos=self.list_collection_photos_script,
            get_user=self.get_user_script,
            list_user_photos=self.list_user_photos_script,
            search_users=self.search_users_script,
            list_topics=self.list_topics_script,
            get_topic=self.get_topic_script,
            list_topic_photos=self.list_topic_photos_script,
            track_photo_download=self.track_photo_download_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.unsplash.unsplashmock")

__all__ = [
    "Mock",
    "search_photos_searched",
    "search_photos_provider_rejected",
    "search_photos_invalid_response",
    "search_photos_defect",
    "search_photos_retry",
    "search_photos_searched_default_photos",
    "get_photo_found",
    "get_photo_not_found",
    "get_photo_provider_rejected",
    "get_photo_invalid_response",
    "get_photo_defect",
    "get_photo_retry",
    "get_photo_found_default_photo",
    "list_photos_listed",
    "list_photos_not_found",
    "list_photos_provider_rejected",
    "list_photos_invalid_response",
    "list_photos_defect",
    "list_photos_retry",
    "list_photos_default",
    "get_random_photo_found",
    "get_random_photo_not_found",
    "get_random_photo_provider_rejected",
    "get_random_photo_invalid_response",
    "get_random_photo_defect",
    "get_random_photo_retry",
    "get_random_photo_default",
    "search_collections_searched",
    "search_collections_not_found",
    "search_collections_provider_rejected",
    "search_collections_invalid_response",
    "search_collections_defect",
    "search_collections_retry",
    "search_collections_default",
    "list_collections_listed",
    "list_collections_not_found",
    "list_collections_provider_rejected",
    "list_collections_invalid_response",
    "list_collections_defect",
    "list_collections_retry",
    "list_collections_default",
    "get_collection_found",
    "get_collection_not_found",
    "get_collection_provider_rejected",
    "get_collection_invalid_response",
    "get_collection_defect",
    "get_collection_retry",
    "get_collection_default",
    "list_collection_photos_listed",
    "list_collection_photos_not_found",
    "list_collection_photos_provider_rejected",
    "list_collection_photos_invalid_response",
    "list_collection_photos_defect",
    "list_collection_photos_retry",
    "list_collection_photos_default",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_default",
    "list_user_photos_listed",
    "list_user_photos_not_found",
    "list_user_photos_provider_rejected",
    "list_user_photos_invalid_response",
    "list_user_photos_defect",
    "list_user_photos_retry",
    "list_user_photos_default",
    "search_users_searched",
    "search_users_not_found",
    "search_users_provider_rejected",
    "search_users_invalid_response",
    "search_users_defect",
    "search_users_retry",
    "search_users_default",
    "list_topics_listed",
    "list_topics_not_found",
    "list_topics_provider_rejected",
    "list_topics_invalid_response",
    "list_topics_defect",
    "list_topics_retry",
    "list_topics_default",
    "get_topic_found",
    "get_topic_not_found",
    "get_topic_provider_rejected",
    "get_topic_invalid_response",
    "get_topic_defect",
    "get_topic_retry",
    "get_topic_default",
    "list_topic_photos_listed",
    "list_topic_photos_not_found",
    "list_topic_photos_provider_rejected",
    "list_topic_photos_invalid_response",
    "list_topic_photos_defect",
    "list_topic_photos_retry",
    "list_topic_photos_default",
    "track_photo_download_tracked",
    "track_photo_download_not_found",
    "track_photo_download_provider_rejected",
    "track_photo_download_uncertain",
    "track_photo_download_defect",
    "track_photo_download_retry",
    "track_photo_download_tracked_default_photo",
]
