# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import Collection, CollectionList, CollectionPage, GetCollectionInput, GetPhotoInput, GetRandomPhotoInput, GetTopicInput, GetUserInput, ListCollectionPhotosInput, ListCollectionsInput, ListPhotosInput, ListTopicPhotosInput, ListTopicsInput, ListUserPhotosInput, Photo, PhotoList, PhotoPage, SearchCollectionsInput, SearchPhotosInput, SearchUsersInput, Topic, TopicList, TrackPhotoDownloadInput, TrackedPhotoDownload, User, UserPage

StepInput = TypeVar("StepInput")

def new_search_photos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchPhotosInput],
    searched: dex.StepTarget[QueryResult[PhotoPage]],
    provider_rejected: dex.StepTarget[QueryResult[PhotoPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PhotoPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PhotoPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PhotoPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchPhotosInput, PhotoPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_photos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_photos_step, '__module__', 'dex_connectors.unsplash.steps')

def new_get_photo_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPhotoInput],
    found: dex.StepTarget[QueryResult[Photo]],
    not_found: dex.StepTarget[QueryResult[Photo]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Photo]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Photo]] | None = None,
    defect: dex.StepTarget[QueryResult[Photo]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Photo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPhotoInput, Photo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_photo"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_photo_step, '__module__', 'dex_connectors.unsplash.steps')

def new_list_photos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPhotosInput],
    listed: dex.StepTarget[QueryResult[PhotoList]],
    not_found: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    defect: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PhotoList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPhotosInput, PhotoList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_photos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_photos_step, '__module__', 'dex_connectors.unsplash.steps')

def new_get_random_photo_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetRandomPhotoInput],
    found: dex.StepTarget[QueryResult[Photo]],
    not_found: dex.StepTarget[QueryResult[Photo]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Photo]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Photo]] | None = None,
    defect: dex.StepTarget[QueryResult[Photo]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Photo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetRandomPhotoInput, Photo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_random_photo"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_random_photo_step, '__module__', 'dex_connectors.unsplash.steps')

def new_search_collections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchCollectionsInput],
    searched: dex.StepTarget[QueryResult[CollectionPage]],
    not_found: dex.StepTarget[QueryResult[CollectionPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CollectionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CollectionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CollectionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CollectionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchCollectionsInput, CollectionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_collections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_collections_step, '__module__', 'dex_connectors.unsplash.steps')

def new_list_collections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCollectionsInput],
    listed: dex.StepTarget[QueryResult[CollectionList]],
    not_found: dex.StepTarget[QueryResult[CollectionList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CollectionList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CollectionList]] | None = None,
    defect: dex.StepTarget[QueryResult[CollectionList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CollectionList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCollectionsInput, CollectionList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_collections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_collections_step, '__module__', 'dex_connectors.unsplash.steps')

def new_get_collection_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCollectionInput],
    found: dex.StepTarget[QueryResult[Collection]],
    not_found: dex.StepTarget[QueryResult[Collection]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Collection]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Collection]] | None = None,
    defect: dex.StepTarget[QueryResult[Collection]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Collection]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCollectionInput, Collection]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_collection"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_collection_step, '__module__', 'dex_connectors.unsplash.steps')

def new_list_collection_photos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCollectionPhotosInput],
    listed: dex.StepTarget[QueryResult[PhotoList]],
    not_found: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    defect: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PhotoList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCollectionPhotosInput, PhotoList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_collection_photos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_collection_photos_step, '__module__', 'dex_connectors.unsplash.steps')

def new_get_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserInput],
    found: dex.StepTarget[QueryResult[User]],
    not_found: dex.StepTarget[QueryResult[User]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[User]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[User]] | None = None,
    defect: dex.StepTarget[QueryResult[User]] | None = None,
    result_attribute: dex.Attribute[QueryResult[User]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserInput, User]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_step, '__module__', 'dex_connectors.unsplash.steps')

def new_list_user_photos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListUserPhotosInput],
    listed: dex.StepTarget[QueryResult[PhotoList]],
    not_found: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    defect: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PhotoList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListUserPhotosInput, PhotoList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_user_photos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_user_photos_step, '__module__', 'dex_connectors.unsplash.steps')

def new_search_users_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchUsersInput],
    searched: dex.StepTarget[QueryResult[UserPage]],
    not_found: dex.StepTarget[QueryResult[UserPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserPage]] | None = None,
    defect: dex.StepTarget[QueryResult[UserPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchUsersInput, UserPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_users"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_users_step, '__module__', 'dex_connectors.unsplash.steps')

def new_list_topics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTopicsInput],
    listed: dex.StepTarget[QueryResult[TopicList]],
    not_found: dex.StepTarget[QueryResult[TopicList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TopicList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TopicList]] | None = None,
    defect: dex.StepTarget[QueryResult[TopicList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TopicList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTopicsInput, TopicList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_topics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_topics_step, '__module__', 'dex_connectors.unsplash.steps')

def new_get_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTopicInput],
    found: dex.StepTarget[QueryResult[Topic]],
    not_found: dex.StepTarget[QueryResult[Topic]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Topic]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Topic]] | None = None,
    defect: dex.StepTarget[QueryResult[Topic]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Topic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTopicInput, Topic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_topic_step, '__module__', 'dex_connectors.unsplash.steps')

def new_list_topic_photos_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTopicPhotosInput],
    listed: dex.StepTarget[QueryResult[PhotoList]],
    not_found: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    defect: dex.StepTarget[QueryResult[PhotoList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PhotoList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTopicPhotosInput, PhotoList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_topic_photos"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_topic_photos_step, '__module__', 'dex_connectors.unsplash.steps')

def new_track_photo_download_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TrackPhotoDownloadInput],
    tracked: dex.StepTarget[MutationResult[TrackedPhotoDownload]],
    not_found: dex.StepTarget[MutationResult[TrackedPhotoDownload]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TrackedPhotoDownload]] | None = None,
    uncertain: dex.StepTarget[MutationResult[TrackedPhotoDownload]] | None = None,
    defect: dex.StepTarget[MutationResult[TrackedPhotoDownload]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TrackedPhotoDownload]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TrackPhotoDownloadInput, TrackedPhotoDownload]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Unsplash Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Unsplash Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Unsplash Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "tracked": tracked,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "track_photo_download"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_track_photo_download_step, '__module__', 'dex_connectors.unsplash.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
