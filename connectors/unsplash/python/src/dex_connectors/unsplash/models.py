# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed Unsplash photo searches and photos."""

from ._compatibility_models import Photo as Photo
from ._compatibility_models import PhotoPage as PhotoPage
from ._generated.models import Collection as Collection
from ._generated.models import CollectionList as CollectionList
from ._generated.models import CollectionPage as CollectionPage
from ._generated.models import GetCollectionInput as GetCollectionInput
from ._generated.models import GetPhotoInput as GetPhotoInput
from ._generated.models import GetRandomPhotoInput as GetRandomPhotoInput
from ._generated.models import GetTopicInput as GetTopicInput
from ._generated.models import GetUserInput as GetUserInput
from ._generated.models import ListCollectionPhotosInput as ListCollectionPhotosInput
from ._generated.models import ListCollectionsInput as ListCollectionsInput
from ._generated.models import ListPhotosInput as ListPhotosInput
from ._generated.models import ListTopicPhotosInput as ListTopicPhotosInput
from ._generated.models import ListTopicsInput as ListTopicsInput
from ._generated.models import ListUserPhotosInput as ListUserPhotosInput
from ._generated.models import PhotoList as PhotoList
from ._generated.models import SearchCollectionsInput as SearchCollectionsInput
from ._generated.models import SearchPhotosInput as SearchPhotosInput
from ._generated.models import SearchUsersInput as SearchUsersInput
from ._generated.models import Topic as Topic
from ._generated.models import TopicList as TopicList
from ._generated.models import TrackedPhotoDownload as TrackedPhotoDownload
from ._generated.models import TrackPhotoDownloadInput as TrackPhotoDownloadInput
from ._generated.models import User as User
from ._generated.models import UserPage as UserPage

Photo.__module__ = __name__
PhotoPage.__module__ = __name__

SearchPhotosInput.__doc__ = (
    "Search phrase; zero page and per_page use Unsplash defaults, per_page at most 30."
)
GetPhotoInput.__doc__ = "Unsplash photo ID; it must not contain /, ?, &, or #."
