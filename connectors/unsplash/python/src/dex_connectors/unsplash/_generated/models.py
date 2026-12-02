# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any
from .._compatibility_models import Photo as _PublicPhoto

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# SearchPhotosInput selects one page of public photos.
@dataclass(frozen=True, slots=True)
class SearchPhotosInput:
    # Query is the nonblank search phrase.
    query: str = ''
    # Page is the 1-based page; zero uses Unsplash's first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size; zero uses Unsplash's default of ten.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(SearchPhotosInput, '__module__', 'dex_connectors.unsplash.models')


# Photo contains hotlink and attribution fields for one Unsplash image.
@dataclass(frozen=True, slots=True)
class Photo:
    # ID is the stable Unsplash photo ID.
    id: str = ''
    # Description is the photographer's description, when present.
    description: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # AltDescription is Unsplash's suggested alternative text, when present.
    alt_description: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'altDescription', 'dex_json_omit_default': True})
    # HTMLURL is the photo's Unsplash page for attribution.
    html_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlUrl'})
    # RegularURL is the Unsplash hosted image URL to hotlink.
    regular_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'regularUrl'})
    # PhotographerName is the credited photographer.
    photographer_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'photographerName'})
    # PhotographerURL is the photographer's Unsplash profile for attribution.
    photographer_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'photographerURL'})


setattr(Photo, '__module__', 'dex_connectors.unsplash.models')


# PhotoPage is one search page and its provider counts.
@dataclass(frozen=True, slots=True)
class PhotoPage:
    # Total is the number of matching photos.
    total: int = 0
    # TotalPages is the number of available pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # Photos holds this page's photos.
    photos: tuple[_PublicPhoto, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'photos', _replace_nil_slices(self.photos, 1))


PhotoPage.__annotations__['photos'] = tuple[_PublicPhoto, ...] | None
PhotoPage.__dataclass_fields__['photos'].type = tuple[_PublicPhoto, ...] | None
setattr(PhotoPage, '__module__', 'dex_connectors.unsplash.models')


# GetPhotoInput identifies a public photo.
@dataclass(frozen=True, slots=True)
class GetPhotoInput:
    # ID is the Unsplash photo ID.
    id: str = ''


setattr(GetPhotoInput, '__module__', 'dex_connectors.unsplash.models')


# ListPhotosInput selects a page of the public editorial feed.
@dataclass(frozen=True, slots=True)
class ListPhotosInput:
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # OrderBy sorts the editorial feed by latest, oldest, or popular; blank uses the provider default.
    order_by: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderBy', 'dex_json_omit_default': True})


setattr(ListPhotosInput, '__module__', 'dex_connectors.unsplash.models')


# PhotoList contains one page of public photos.
@dataclass(frozen=True, slots=True)
class PhotoList:
    # Photos contains the public photos in this page.
    photos: tuple[_PublicPhoto, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'photos', _replace_nil_slices(self.photos, 1))


PhotoList.__annotations__['photos'] = tuple[_PublicPhoto, ...] | None
PhotoList.__dataclass_fields__['photos'].type = tuple[_PublicPhoto, ...] | None
setattr(PhotoList, '__module__', 'dex_connectors.unsplash.models')


# GetRandomPhotoInput narrows the public pool for one random photo.
@dataclass(frozen=True, slots=True)
class GetRandomPhotoInput:
    # Query is the search text; required for searches and optional for a random photo.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Orientation filters the random photo to landscape, portrait, or squarish; blank allows any.
    orientation: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(GetRandomPhotoInput, '__module__', 'dex_connectors.unsplash.models')


# SearchCollectionsInput searches public collections.
@dataclass(frozen=True, slots=True)
class SearchCollectionsInput:
    # Query is the search text; required for searches and optional for a random photo.
    query: str = ''
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(SearchCollectionsInput, '__module__', 'dex_connectors.unsplash.models')


# Collection describes one public Unsplash photo collection.
@dataclass(frozen=True, slots=True)
class Collection:
    # ID identifies the public resource.
    id: str = ''
    # Title is the public collection or topic title.
    title: str = ''
    # Description is the optional public collection description.
    description: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # HTMLURL is the Unsplash page used for attribution.
    html_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlUrl'})
    # TotalPhotos is the provider's count of collection photos.
    total_photos: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPhotos'})


setattr(Collection, '__module__', 'dex_connectors.unsplash.models')


# CollectionPage contains a search page and its provider counts.
@dataclass(frozen=True, slots=True)
class CollectionPage:
    # Total is the total number of search matches.
    total: int = 0
    # TotalPages is the total number of search pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # Collections contains the public collections in this page.
    collections: tuple[Collection, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'collections', _replace_nil_slices(self.collections, 1))


CollectionPage.__annotations__['collections'] = tuple[Collection, ...] | None
CollectionPage.__dataclass_fields__['collections'].type = tuple[Collection, ...] | None
setattr(CollectionPage, '__module__', 'dex_connectors.unsplash.models')


# ListCollectionsInput selects a page of public collections.
@dataclass(frozen=True, slots=True)
class ListCollectionsInput:
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListCollectionsInput, '__module__', 'dex_connectors.unsplash.models')


# CollectionList contains one page of public collections.
@dataclass(frozen=True, slots=True)
class CollectionList:
    # Collections contains the public collections in this page.
    collections: tuple[Collection, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'collections', _replace_nil_slices(self.collections, 1))


CollectionList.__annotations__['collections'] = tuple[Collection, ...] | None
CollectionList.__dataclass_fields__['collections'].type = tuple[Collection, ...] | None
setattr(CollectionList, '__module__', 'dex_connectors.unsplash.models')


# GetCollectionInput identifies one public collection.
@dataclass(frozen=True, slots=True)
class GetCollectionInput:
    # ID identifies the public resource.
    id: str = ''


setattr(GetCollectionInput, '__module__', 'dex_connectors.unsplash.models')


# ListCollectionPhotosInput selects a page of photos in a public collection.
@dataclass(frozen=True, slots=True)
class ListCollectionPhotosInput:
    # ID identifies the public resource.
    id: str = ''
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListCollectionPhotosInput, '__module__', 'dex_connectors.unsplash.models')


# GetUserInput identifies a public Unsplash profile.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # Username identifies the public Unsplash profile.
    username: str = ''


setattr(GetUserInput, '__module__', 'dex_connectors.unsplash.models')


# User describes one public Unsplash profile.
@dataclass(frozen=True, slots=True)
class User:
    # ID identifies the public resource.
    id: str = ''
    # Username identifies the public Unsplash profile.
    username: str = ''
    # Name is the user's public display name.
    name: str = ''
    # HTMLURL is the Unsplash page used for attribution.
    html_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlUrl'})


setattr(User, '__module__', 'dex_connectors.unsplash.models')


# ListUserPhotosInput selects a page of a user's public photos.
@dataclass(frozen=True, slots=True)
class ListUserPhotosInput:
    # Username identifies the public Unsplash profile.
    username: str = ''
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListUserPhotosInput, '__module__', 'dex_connectors.unsplash.models')


# SearchUsersInput searches public Unsplash profiles.
@dataclass(frozen=True, slots=True)
class SearchUsersInput:
    # Query is the search text; required for searches and optional for a random photo.
    query: str = ''
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(SearchUsersInput, '__module__', 'dex_connectors.unsplash.models')


# UserPage contains a profile search page and its provider counts.
@dataclass(frozen=True, slots=True)
class UserPage:
    # Total is the total number of search matches.
    total: int = 0
    # TotalPages is the total number of search pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # Users contains the public profiles in this page.
    users: tuple[User, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


UserPage.__annotations__['users'] = tuple[User, ...] | None
UserPage.__dataclass_fields__['users'].type = tuple[User, ...] | None
setattr(UserPage, '__module__', 'dex_connectors.unsplash.models')


# ListTopicsInput selects a page of public topics.
@dataclass(frozen=True, slots=True)
class ListTopicsInput:
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListTopicsInput, '__module__', 'dex_connectors.unsplash.models')


# Topic describes one public Unsplash topic.
@dataclass(frozen=True, slots=True)
class Topic:
    # ID identifies the public resource.
    id: str = ''
    # Slug is the topic's readable URL identifier.
    slug: str = ''
    # Title is the public collection or topic title.
    title: str = ''
    # HTMLURL is the Unsplash page used for attribution.
    html_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlUrl'})


setattr(Topic, '__module__', 'dex_connectors.unsplash.models')


# TopicList contains one page of public topics.
@dataclass(frozen=True, slots=True)
class TopicList:
    # Topics contains the public topics in this page.
    topics: tuple[Topic, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'topics', _replace_nil_slices(self.topics, 1))


TopicList.__annotations__['topics'] = tuple[Topic, ...] | None
TopicList.__dataclass_fields__['topics'].type = tuple[Topic, ...] | None
setattr(TopicList, '__module__', 'dex_connectors.unsplash.models')


# GetTopicInput identifies one public topic by ID or slug.
@dataclass(frozen=True, slots=True)
class GetTopicInput:
    # ID identifies the public resource.
    id: str = ''


setattr(GetTopicInput, '__module__', 'dex_connectors.unsplash.models')


# ListTopicPhotosInput selects a page of a topic's photos.
@dataclass(frozen=True, slots=True)
class ListTopicPhotosInput:
    # ID identifies the public resource.
    id: str = ''
    # Page is the 1-based page; zero uses the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the page size from 1 to 30; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListTopicPhotosInput, '__module__', 'dex_connectors.unsplash.models')


# TrackPhotoDownloadInput identifies a photo chosen for a download-like action.
@dataclass(frozen=True, slots=True)
class TrackPhotoDownloadInput:
    # ID is the public photo ID returned by Unsplash.
    id: str = ''


setattr(TrackPhotoDownloadInput, '__module__', 'dex_connectors.unsplash.models')


# TrackedPhotoDownload carries Unsplash's response URL for the chosen photo.
@dataclass(frozen=True, slots=True)
class TrackedPhotoDownload:
    # URL is the provider's image URL returned after recording the download.
    url: str = ''


setattr(TrackedPhotoDownload, '__module__', 'dex_connectors.unsplash.models')
