# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListBucketsInput selects one bounded page of bucket names.
@dataclass(frozen=True, slots=True)
class ListBucketsInput:
    # Prefix filters names by their leading characters; blank lists all names.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ContinuationToken is the opaque token from an earlier page; blank starts at the beginning.
    continuation_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'continuationToken', 'dex_json_omit_default': True})
    # MaxBuckets is the page size from 1 to 10000; zero uses 100.
    max_buckets: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxBuckets', 'dex_json_omit_default': True})


setattr(ListBucketsInput, '__module__', 'dex_connectors.amazon_s3.models')


# BucketSummary names a bucket owned by the connection's AWS account.
@dataclass(frozen=True, slots=True)
class BucketSummary:
    # Name is the bucket name.
    name: str = ''
    # CreationDate is the bucket creation time.
    creation_date: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'creationDate', 'dex_json_format': 'rfc3339'})
    # Region is the bucket's AWS Region when S3 includes it.
    region: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.creation_date, str):
            object.__setattr__(self, 'creation_date', parse_go_datetime(self.creation_date, 'creation_date'))
        elif self.creation_date is not None:
            validate_go_datetime(self.creation_date, 'creation_date')


setattr(BucketSummary, '__module__', 'dex_connectors.amazon_s3.models')


# ListBucketsOutput contains one page and its continuation token.
@dataclass(frozen=True, slots=True)
class ListBucketsOutput:
    # Buckets are the bucket summaries in the response.
    buckets: tuple[BucketSummary, ...] = ()
    # NextContinuationToken resumes the listing when S3 returned another page.
    next_continuation_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextContinuationToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'buckets', _replace_nil_slices(self.buckets, 1))


ListBucketsOutput.__annotations__['buckets'] = tuple[BucketSummary, ...] | None
ListBucketsOutput.__dataclass_fields__['buckets'].type = tuple[BucketSummary, ...] | None
setattr(ListBucketsOutput, '__module__', 'dex_connectors.amazon_s3.models')


# CreateBucketInput names a new general purpose bucket in the connection's Region.
@dataclass(frozen=True, slots=True)
class CreateBucketInput:
    # Bucket is a globally unique bucket name.
    bucket: str = ''


setattr(CreateBucketInput, '__module__', 'dex_connectors.amazon_s3.models')


# CreatedBucket identifies a bucket accepted by S3.
@dataclass(frozen=True, slots=True)
class CreatedBucket:
    # Bucket is the new bucket name.
    bucket: str = ''
    # Region is the Region selected by the connection.
    region: str = ''


setattr(CreatedBucket, '__module__', 'dex_connectors.amazon_s3.models')


# DeleteBucketInput names an empty bucket to delete.
@dataclass(frozen=True, slots=True)
class DeleteBucketInput:
    # Bucket is the bucket name; blank uses the connection default.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(DeleteBucketInput, '__module__', 'dex_connectors.amazon_s3.models')


# DeletedBucket names a bucket S3 accepted for deletion.
@dataclass(frozen=True, slots=True)
class DeletedBucket:
    # Bucket is the bucket name.
    bucket: str = ''


setattr(DeletedBucket, '__module__', 'dex_connectors.amazon_s3.models')


# CreateFolderInput names a zero-byte folder marker.
@dataclass(frozen=True, slots=True)
class CreateFolderInput:
    # Bucket is the bucket; blank uses the connection default.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Prefix is the folder path; the connector adds a trailing slash when absent.
    prefix: str = ''


setattr(CreateFolderInput, '__module__', 'dex_connectors.amazon_s3.models')


# CreatedFolder identifies a folder marker stored in S3.
@dataclass(frozen=True, slots=True)
class CreatedFolder:
    # Bucket is the bucket.
    bucket: str = ''
    # Prefix ends with a slash.
    prefix: str = ''


setattr(CreatedFolder, '__module__', 'dex_connectors.amazon_s3.models')


# DeleteFolderInput names a prefix whose current objects should be removed.
@dataclass(frozen=True, slots=True)
class DeleteFolderInput:
    # Bucket is the bucket; blank uses the connection default.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Prefix is the folder path; the connector adds a trailing slash when absent.
    prefix: str = ''


setattr(DeleteFolderInput, '__module__', 'dex_connectors.amazon_s3.models')


# DeletedFolder identifies a folder prefix after its current objects are absent.
@dataclass(frozen=True, slots=True)
class DeletedFolder:
    # Bucket is the bucket.
    bucket: str = ''
    # Prefix ends with a slash.
    prefix: str = ''


setattr(DeletedFolder, '__module__', 'dex_connectors.amazon_s3.models')


# ListFoldersInput selects one page of immediate child prefixes in a bucket.
@dataclass(frozen=True, slots=True)
class ListFoldersInput:
    # Bucket is the bucket; blank uses the connection default.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ParentPrefix is the parent folder path, ending in a slash; blank lists the root.
    parent_prefix: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentPrefix', 'dex_json_omit_default': True})
    # ContinuationToken resumes a prior page; blank begins at the start.
    continuation_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'continuationToken', 'dex_json_omit_default': True})
    # MaxKeys is 1 to 1000; zero uses the connection listPageSize.
    max_keys: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxKeys', 'dex_json_omit_default': True})


setattr(ListFoldersInput, '__module__', 'dex_connectors.amazon_s3.models')


# ListFoldersOutput contains immediate child folder prefixes and the next page token.
@dataclass(frozen=True, slots=True)
class ListFoldersOutput:
    # Bucket is the bucket.
    bucket: str = ''
    # ParentPrefix is the requested parent prefix.
    parent_prefix: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentPrefix', 'dex_json_omit_default': True})
    # Folders are complete child prefixes ending in a slash.
    folders: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # NextContinuationToken resumes a truncated page.
    next_continuation_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextContinuationToken', 'dex_json_omit_default': True})
    # IsTruncated reports that more pages remain.
    is_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isTruncated'})


setattr(ListFoldersOutput, '__module__', 'dex_connectors.amazon_s3.models')


# ListObjectsInput selects one page of a bucket listing. Keys are listed in UTF-8 binary order.
@dataclass(frozen=True, slots=True)
class ListObjectsInput:
    # Bucket is the bucket name; blank uses the connection's defaultBucket.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Prefix limits the page to keys that begin with it, such as reports/2026/; blank lists every key.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Delimiter groups keys that contain it after Prefix into CommonPrefixes, usually "/" to list one
    # folder level; blank lists every key under Prefix.
    delimiter: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # StartAfter lists only keys after this key; blank starts at the first key.
    start_after: str = _dataclass_field(default='', metadata={'dex_json_name': 'startAfter', 'dex_json_omit_default': True})
    # ContinuationToken is the NextContinuationToken of the previous page; blank reads the first page.
    continuation_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'continuationToken', 'dex_json_omit_default': True})
    # MaxKeys bounds the objects plus common prefixes on the page, from 1 to 1000; zero uses the
    # connection's listPageSize.
    max_keys: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxKeys', 'dex_json_omit_default': True})


setattr(ListObjectsInput, '__module__', 'dex_connectors.amazon_s3.models')


# ObjectSummary is one object on a listObjects page.
@dataclass(frozen=True, slots=True)
class ObjectSummary:
    # Key is the object key.
    key: str = ''
    # SizeBytes is the object size.
    size_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sizeBytes'})
    # ETag is the entity tag exactly as S3 reports it, including its double quotes.
    e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'eTag', 'dex_json_omit_default': True})
    # LastModified is when the object was last written.
    last_modified: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # StorageClass is the S3 storage class, such as STANDARD.
    storage_class: str = _dataclass_field(default='', metadata={'dex_json_name': 'storageClass', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.last_modified, str):
            object.__setattr__(self, 'last_modified', parse_go_datetime(self.last_modified, 'last_modified'))
        elif self.last_modified is not None:
            validate_go_datetime(self.last_modified, 'last_modified')


setattr(ObjectSummary, '__module__', 'dex_connectors.amazon_s3.models')


# ListObjectsOutput is one page of a bucket listing.
@dataclass(frozen=True, slots=True)
class ListObjectsOutput:
    # Bucket is the listed bucket.
    bucket: str = ''
    # Prefix is the requested key prefix.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Delimiter is the requested delimiter.
    delimiter: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Objects lists the page's objects in key order.
    objects: tuple[ObjectSummary, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # CommonPrefixes lists the folder-like key prefixes the delimiter rolled up, each ending in Delimiter.
    common_prefixes: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'commonPrefixes', 'dex_json_omit_default': True})
    # IsTruncated reports that more keys remain after this page.
    is_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isTruncated'})
    # NextContinuationToken continues the listing when IsTruncated is true; pass it as ContinuationToken.
    next_continuation_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextContinuationToken', 'dex_json_omit_default': True})


setattr(ListObjectsOutput, '__module__', 'dex_connectors.amazon_s3.models')


# HeadObjectInput identifies the object whose metadata is read.
@dataclass(frozen=True, slots=True)
class HeadObjectInput:
    # Bucket is the bucket name; blank uses the connection's defaultBucket.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Key is the object key, such as reports/2026-09.md.
    key: str = ''


setattr(HeadObjectInput, '__module__', 'dex_connectors.amazon_s3.models')


# ObjectMetadata is the metadata S3 reports for one object, without its content.
@dataclass(frozen=True, slots=True)
class ObjectMetadata:
    # Bucket is the object's bucket.
    bucket: str = ''
    # Key is the object key.
    key: str = ''
    # SizeBytes is the object size.
    size_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sizeBytes'})
    # ETag is the entity tag exactly as S3 reports it, including its double quotes. For a single-request
    # upload without SSE-KMS or SSE-C encryption it is the hex MD5 of the content.
    e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'eTag', 'dex_json_omit_default': True})
    # ContentType is the stored Content-Type, such as text/markdown; charset=utf-8.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType', 'dex_json_omit_default': True})
    # ContentEncoding is the stored Content-Encoding, such as gzip; empty means none.
    content_encoding: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentEncoding', 'dex_json_omit_default': True})
    # ContentLanguage is the stored Content-Language.
    content_language: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentLanguage', 'dex_json_omit_default': True})
    # ContentDisposition is the stored Content-Disposition.
    content_disposition: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentDisposition', 'dex_json_omit_default': True})
    # CacheControl is the stored Cache-Control.
    cache_control: str = _dataclass_field(default='', metadata={'dex_json_name': 'cacheControl', 'dex_json_omit_default': True})
    # LastModified is when the object was last written.
    last_modified: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # VersionID is the object version in a versioning-enabled bucket; empty otherwise.
    version_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'versionId', 'dex_json_omit_default': True})
    # StorageClass is the storage class; Amazon S3 reports none for STANDARD.
    storage_class: str = _dataclass_field(default='', metadata={'dex_json_name': 'storageClass', 'dex_json_omit_default': True})
    # ServerSideEncryption is the server-side encryption algorithm, such as AES256 or aws:kms.
    server_side_encryption: str = _dataclass_field(default='', metadata={'dex_json_name': 'serverSideEncryption', 'dex_json_omit_default': True})
    # Metadata is the user-defined metadata, keyed by lowercase name without the x-amz-meta- prefix. S3
    # returns a non-ASCII value RFC 2047-encoded, and the value is kept as S3 returns it.
    metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})
    # MissingMetadataCount is the number of metadata entries S3 could not return as HTTP headers.
    missing_metadata_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'missingMetadataCount', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.last_modified, str):
            object.__setattr__(self, 'last_modified', parse_go_datetime(self.last_modified, 'last_modified'))
        elif self.last_modified is not None:
            validate_go_datetime(self.last_modified, 'last_modified')


setattr(ObjectMetadata, '__module__', 'dex_connectors.amazon_s3.models')


# GetObjectTextInput identifies the object whose text is read.
@dataclass(frozen=True, slots=True)
class GetObjectTextInput:
    # Bucket is the bucket name; blank uses the connection's defaultBucket.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Key is the object key, such as reports/2026-09.md.
    key: str = ''


setattr(GetObjectTextInput, '__module__', 'dex_connectors.amazon_s3.models')


# ObjectText is the bounded text of one object. The unsupportedContent and tooLarge branches return the
# object's identity, content type, and size without Text.
@dataclass(frozen=True, slots=True)
class ObjectText:
    # Bucket is the object's bucket.
    bucket: str = ''
    # Key is the object key.
    key: str = ''
    # ContentType is the stored Content-Type.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType', 'dex_json_omit_default': True})
    # ETag is the entity tag exactly as S3 reports it, including its double quotes.
    e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'eTag', 'dex_json_omit_default': True})
    # VersionID is the object version in a versioning-enabled bucket; empty otherwise.
    version_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'versionId', 'dex_json_omit_default': True})
    # LastModified is when the object was last written.
    last_modified: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # SizeBytes is the object size, which equals the UTF-8 byte length of Text when Text is returned.
    size_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sizeBytes'})
    # Text is the complete object content, unchanged, including any byte order mark.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.last_modified, str):
            object.__setattr__(self, 'last_modified', parse_go_datetime(self.last_modified, 'last_modified'))
        elif self.last_modified is not None:
            validate_go_datetime(self.last_modified, 'last_modified')


setattr(ObjectText, '__module__', 'dex_connectors.amazon_s3.models')


# GetObjectBytesInput identifies an object whose complete bytes fit the connection response limit.
@dataclass(frozen=True, slots=True)
class GetObjectBytesInput:
    # Bucket is the bucket; blank uses the connection default.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Key is the object key.
    key: str = ''


setattr(GetObjectBytesInput, '__module__', 'dex_connectors.amazon_s3.models')


# ObjectBytes contains one bounded binary object, encoded as base64 in Flow JSON state.
@dataclass(frozen=True, slots=True)
class ObjectBytes:
    # Bucket is the object's bucket.
    bucket: str = ''
    # Key is the object key.
    key: str = ''
    # ContentType is the stored media type.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType', 'dex_json_omit_default': True})
    # ETag is S3's quoted entity tag.
    e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'eTag', 'dex_json_omit_default': True})
    # VersionID is set for a versioned object.
    version_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'versionId', 'dex_json_omit_default': True})
    # LastModified is the last modification time when supplied.
    last_modified: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # SizeBytes is the full object size.
    size_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sizeBytes'})
    # Bytes are the complete object content; nil on non-success branches.
    bytes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.last_modified, str):
            object.__setattr__(self, 'last_modified', parse_go_datetime(self.last_modified, 'last_modified'))
        elif self.last_modified is not None:
            validate_go_datetime(self.last_modified, 'last_modified')


setattr(ObjectBytes, '__module__', 'dex_connectors.amazon_s3.models')


# PutObjectInput describes one object to store. Set at most one of TextContent and ByteContent; leaving
# both empty stores an empty object.
@dataclass(frozen=True, slots=True)
class PutObjectInput:
    # Bucket is the bucket name; blank uses the connection's defaultBucket.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Key is the object key, such as reports/2026-09.md.
    key: str = ''
    # ContentType is the media type S3 stores and returns, such as text/markdown; charset=utf-8.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})
    # TextContent is UTF-8 text content.
    text_content: str = _dataclass_field(default='', metadata={'dex_json_name': 'textContent', 'dex_json_omit_default': True})
    # ByteContent is binary content, encoded as base64 in JSON.
    byte_content: str = _dataclass_field(default='', metadata={'dex_json_name': 'byteContent', 'dex_json_omit_default': True})
    # Metadata is user-defined metadata, keyed by lowercase name without the x-amz-meta- prefix, such as
    # report-id. Values are printable ASCII. The dex-idempotency-key name is reserved.
    metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})
    # IsCreateOnly stores the object only when no current object exists at the key, by sending
    # If-None-Match: *; an object that this Step execution did not write selects alreadyExists.
    is_create_only: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isCreateOnly', 'dex_json_omit_default': True})


setattr(PutObjectInput, '__module__', 'dex_connectors.amazon_s3.models')


# StoredObject identifies the object at the key after putObject. On alreadyExists it describes the
# existing object, which this Step execution did not write.
@dataclass(frozen=True, slots=True)
class StoredObject:
    # Bucket is the object's bucket.
    bucket: str = ''
    # Key is the object key.
    key: str = ''
    # ETag is the entity tag exactly as S3 reports it, including its double quotes.
    e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'eTag', 'dex_json_omit_default': True})
    # VersionID is the version S3 created in a versioning-enabled bucket; empty otherwise.
    version_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'versionId', 'dex_json_omit_default': True})
    # SizeBytes is the object size.
    size_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sizeBytes'})
    # ContentType is the object's content type.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType', 'dex_json_omit_default': True})
    # LastModified is when the object was written, set when the connector read the object back.
    last_modified: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # IsFromEarlierAttempt reports that a create-only write found the object an earlier attempt of the same
    # Step execution stored, so this attempt wrote nothing.
    is_from_earlier_attempt: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isFromEarlierAttempt', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.last_modified, str):
            object.__setattr__(self, 'last_modified', parse_go_datetime(self.last_modified, 'last_modified'))
        elif self.last_modified is not None:
            validate_go_datetime(self.last_modified, 'last_modified')


setattr(StoredObject, '__module__', 'dex_connectors.amazon_s3.models')


# CopyObjectInput copies one source object to a destination key, replacing its metadata.
@dataclass(frozen=True, slots=True)
class CopyObjectInput:
    # SourceBucket is the source bucket; blank uses the connection default.
    source_bucket: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceBucket', 'dex_json_omit_default': True})
    # SourceKey is the source object key.
    source_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceKey'})
    # DestinationBucket is the destination bucket; blank uses the connection default.
    destination_bucket: str = _dataclass_field(default='', metadata={'dex_json_name': 'destinationBucket', 'dex_json_omit_default': True})
    # DestinationKey is the key that receives the copy.
    destination_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'destinationKey'})
    # ContentType is the media type of the copied object; other source metadata is not retained.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})
    # SourceETag, when set, makes S3 copy only the source version with that ETag.
    source_e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceETag', 'dex_json_omit_default': True})
    # Metadata replaces source user metadata; the connector also adds its idempotency marker.
    metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CopyObjectInput, '__module__', 'dex_connectors.amazon_s3.models')


# CopiedObject identifies the destination after S3 accepted or a read-back confirmed the copy.
@dataclass(frozen=True, slots=True)
class CopiedObject:
    # SourceBucket is the source bucket.
    source_bucket: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceBucket'})
    # SourceKey is the source key.
    source_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceKey'})
    # DestinationBucket is the destination bucket.
    destination_bucket: str = _dataclass_field(default='', metadata={'dex_json_name': 'destinationBucket'})
    # DestinationKey is the destination key.
    destination_key: str = _dataclass_field(default='', metadata={'dex_json_name': 'destinationKey'})
    # ETag is the destination ETag, including quotes when supplied.
    e_tag: str = _dataclass_field(default='', metadata={'dex_json_name': 'eTag', 'dex_json_omit_default': True})
    # VersionID is the destination version when versioning is enabled.
    version_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'versionId', 'dex_json_omit_default': True})
    # IsFromEarlierAttempt reports that a destination marker confirmed an earlier send.
    is_from_earlier_attempt: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isFromEarlierAttempt', 'dex_json_omit_default': True})


setattr(CopiedObject, '__module__', 'dex_connectors.amazon_s3.models')


# DeleteObjectInput identifies the current object to remove.
@dataclass(frozen=True, slots=True)
class DeleteObjectInput:
    # Bucket is the bucket name; blank uses the connection's defaultBucket.
    bucket: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Key is the object key to remove.
    key: str = ''


setattr(DeleteObjectInput, '__module__', 'dex_connectors.amazon_s3.models')


# DeletedObject identifies the key whose deletion S3 accepted.
@dataclass(frozen=True, slots=True)
class DeletedObject:
    # Bucket is the bucket containing the key.
    bucket: str = ''
    # Key is the removed object's key.
    key: str = ''


setattr(DeletedObject, '__module__', 'dex_connectors.amazon_s3.models')
