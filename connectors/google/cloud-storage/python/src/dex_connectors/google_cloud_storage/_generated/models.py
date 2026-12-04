# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListBucketsInput selects a page of buckets from one project.
@dataclass(frozen=True, slots=True)
class ListBucketsInput:
    # Project is the Google Cloud project ID or number from the console project selector.
    project: str = ''
    # Prefix optionally restricts the bucket names returned.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is 1 through 1000; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is an opaque cursor from a prior page; blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListBucketsInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# Bucket identifies a Google Cloud Storage bucket without exposing its policy or ACL.
@dataclass(frozen=True, slots=True)
class Bucket:
    # Name is the globally unique bucket name.
    name: str = ''
    # Location is the Google Cloud storage location.
    location: str = ''
    # ProjectNumber is the numeric owner project when Google includes it.
    project_number: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectNumber', 'dex_json_omit_default': True})


setattr(Bucket, '__module__', 'dex_connectors.google_cloud_storage.models')


# BucketsPage contains one page of buckets and its next cursor.
@dataclass(frozen=True, slots=True)
class BucketsPage:
    # Buckets are the returned bucket identities.
    buckets: tuple[Bucket, ...] = ()
    # NextPageToken is blank after the last page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'buckets', _replace_nil_slices(self.buckets, 1))


BucketsPage.__annotations__['buckets'] = tuple[Bucket, ...] | None
BucketsPage.__dataclass_fields__['buckets'].type = tuple[Bucket, ...] | None
setattr(BucketsPage, '__module__', 'dex_connectors.google_cloud_storage.models')


# GetBucketInput selects a bucket by its globally unique name.
@dataclass(frozen=True, slots=True)
class GetBucketInput:
    # Name is the bucket name shown under Cloud Storage Buckets.
    name: str = ''


setattr(GetBucketInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# CreateBucketInput specifies a globally unique bucket in one project.
@dataclass(frozen=True, slots=True)
class CreateBucketInput:
    # ProjectNumber is the numeric project number from Cloud Console Project Settings.
    project_number: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectNumber'})
    # Name is a globally unique bucket name selected under Cloud Storage Buckets.
    name: str = ''
    # Location is a Google Cloud location such as US; blank uses Google's location default.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateBucketInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# UpdateBucketLabelsInput sets label values on one bucket.
@dataclass(frozen=True, slots=True)
class UpdateBucketLabelsInput:
    # Name is the bucket name shown under Cloud Storage Buckets.
    name: str = ''
    # Labels maps Google Cloud label keys to new non-secret values.
    labels: dict[str, str] | None = None


setattr(UpdateBucketLabelsInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# DeleteBucketInput selects an empty bucket to delete.
@dataclass(frozen=True, slots=True)
class DeleteBucketInput:
    # Name is the bucket name shown under Cloud Storage Buckets.
    name: str = ''


setattr(DeleteBucketInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# DeletedBucket reports the bucket name after a successful or already-complete deletion.
@dataclass(frozen=True, slots=True)
class DeletedBucket:
    # Name is the now-absent bucket name.
    name: str = ''


setattr(DeletedBucket, '__module__', 'dex_connectors.google_cloud_storage.models')


# ListObjectsInput selects one page from a named bucket.
@dataclass(frozen=True, slots=True)
class ListObjectsInput:
    # Bucket is the non-secret bucket name shown in Cloud Storage Buckets.
    bucket: str = ''
    # Prefix limits names to this optional object name prefix.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is 1 through 1000; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is Google's opaque cursor; blank selects the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListObjectsInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# Object describes one object identity and immutable generation.
@dataclass(frozen=True, slots=True)
class Object:
    # Name is the exact object name returned by Google.
    name: str = ''
    # Generation selects a specific immutable object version.
    generation: str = ''


setattr(Object, '__module__', 'dex_connectors.google_cloud_storage.models')


# ObjectsPage contains one bounded page and its next cursor.
@dataclass(frozen=True, slots=True)
class ObjectsPage:
    # Objects are projected object identities.
    objects: tuple[Object, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'objects', _replace_nil_slices(self.objects, 1))


ObjectsPage.__annotations__['objects'] = tuple[Object, ...] | None
ObjectsPage.__dataclass_fields__['objects'].type = tuple[Object, ...] | None
setattr(ObjectsPage, '__module__', 'dex_connectors.google_cloud_storage.models')


# DownloadObjectInput selects one bounded object body.
@dataclass(frozen=True, slots=True)
class DownloadObjectInput:
    # Bucket is the non-secret bucket name shown in Cloud Storage Buckets.
    bucket: str = ''
    # Name is the exact object name returned by listObjects.
    name: str = ''
    # Generation optionally pins an immutable generation returned by listObjects.
    generation: str = ''


setattr(DownloadObjectInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# DownloadedObject carries bounded bytes encoded for a JSON Flow result.
@dataclass(frozen=True, slots=True)
class DownloadedObject:
    # ContentBase64 is the downloaded object data; decode before use.
    content_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentBase64'})
    # ContentType is the HTTP media type supplied by Google.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})


setattr(DownloadedObject, '__module__', 'dex_connectors.google_cloud_storage.models')


# UploadObjectInput supplies a destination and bounded Base64 content.
@dataclass(frozen=True, slots=True)
class UploadObjectInput:
    # Bucket is the destination bucket name shown in Cloud Storage Buckets.
    bucket: str = ''
    # Name is the exact destination object name to create if absent.
    name: str = ''
    # ContentBase64 is the complete object content encoded as Base64.
    content_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentBase64'})
    # ContentType is a valid HTTP media type, such as text/plain.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})


setattr(UploadObjectInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# UpdateObjectMetadataInput supplies absolute object metadata values.
@dataclass(frozen=True, slots=True)
class UpdateObjectMetadataInput:
    # Bucket is the bucket name shown in Cloud Storage Buckets.
    bucket: str = ''
    # Name is the object name returned by listObjects.
    name: str = ''
    # ContentType is an optional HTTP media type to set; blank preserves the current type.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType', 'dex_json_omit_default': True})
    # Metadata supplies non-secret custom metadata key-value pairs to set.
    metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(UpdateObjectMetadataInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# DeleteObjectInput selects an object to delete.
@dataclass(frozen=True, slots=True)
class DeleteObjectInput:
    # Bucket is the bucket name shown in Cloud Storage Buckets.
    bucket: str = ''
    # Name is the object name returned by listObjects.
    name: str = ''
    # Generation optionally restricts deletion to this immutable object version.
    generation: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(DeleteObjectInput, '__module__', 'dex_connectors.google_cloud_storage.models')


# DeletedObject identifies an object that is absent after deletion.
@dataclass(frozen=True, slots=True)
class DeletedObject:
    # Bucket is the bucket name.
    bucket: str = ''
    # Name is the object name.
    name: str = ''


setattr(DeletedObject, '__module__', 'dex_connectors.google_cloud_storage.models')
