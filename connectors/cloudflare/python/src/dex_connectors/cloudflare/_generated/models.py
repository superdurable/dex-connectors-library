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


# PurgeCacheByURLsInput names one zone and up to 30 absolute URLs.
@dataclass(frozen=True, slots=True)
class PurgeCacheByURLsInput:
    # ZoneID identifies the zone whose cache is purged.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})
    # URLs lists absolute HTTP or HTTPS URLs to purge.
    urls: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'urls', _replace_nil_slices(self.urls, 1))


PurgeCacheByURLsInput.__annotations__['urls'] = tuple[str, ...] | None
PurgeCacheByURLsInput.__dataclass_fields__['urls'].type = tuple[str, ...] | None
setattr(PurgeCacheByURLsInput, '__module__', 'dex_connectors.cloudflare.models')


@dataclass(frozen=True, slots=True)
class CachePurgeResult:
    id: str = ''


setattr(CachePurgeResult, '__module__', 'dex_connectors.cloudflare.models')


# CachePurge records Cloudflare's acceptance, not a cache miss guarantee.
@dataclass(frozen=True, slots=True)
class CachePurge:
    # Success reports that Cloudflare accepted the purge request.
    success: bool = False
    # Result contains Cloudflare's purge request ID.
    result: CachePurgeResult = _dataclass_field(default_factory=CachePurgeResult)


setattr(CachePurge, '__module__', 'dex_connectors.cloudflare.models')


# ListZonesInput requests the default Cloudflare zone page.
@dataclass(frozen=True, slots=True)
class ListZonesInput:
    pass


setattr(ListZonesInput, '__module__', 'dex_connectors.cloudflare.models')


# Zone identifies a Cloudflare zone.
@dataclass(frozen=True, slots=True)
class Zone:
    # ID is the zone identifier used by cache operations.
    id: str = ''
    # Name is the zone's DNS name.
    name: str = ''
    # Status is the provider-reported zone status.
    status: str = ''


setattr(Zone, '__module__', 'dex_connectors.cloudflare.models')


# ZonesPage contains Cloudflare zones and success metadata.
@dataclass(frozen=True, slots=True)
class ZonesPage:
    # Success reports whether Cloudflare accepted the list request.
    success: bool = False
    # Result contains one zone page, possibly empty.
    result: tuple[Zone, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'result', _replace_nil_slices(self.result, 1))


ZonesPage.__annotations__['result'] = tuple[Zone, ...] | None
ZonesPage.__dataclass_fields__['result'].type = tuple[Zone, ...] | None
setattr(ZonesPage, '__module__', 'dex_connectors.cloudflare.models')


# CreateDNSRecordInput supplies a new DNS record and its zone.
@dataclass(frozen=True, slots=True)
class CreateDNSRecordInput:
    # ZoneID identifies the zone.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})
    # Type is A, AAAA, CNAME, or TXT.
    type: str = ''
    # Name is the full DNS name.
    name: str = ''
    # Content is the address, target, or text value.
    content: str = ''
    # TTL is seconds, or one for Cloudflare automatic TTL.
    ttl: int = 0
    # Proxied enables Cloudflare proxying for eligible records.
    proxied: bool = False


setattr(CreateDNSRecordInput, '__module__', 'dex_connectors.cloudflare.models')


# DNSRecord is the public part of one Cloudflare DNS record.
@dataclass(frozen=True, slots=True)
class DNSRecord:
    # ID identifies the record within its zone.
    id: str = ''
    # Type is the DNS record type.
    type: str = ''
    # Name is the full DNS name.
    name: str = ''
    # Content is the record value.
    content: str = ''
    # TTL is the provider TTL in seconds; one means automatic.
    ttl: int = 0
    # Proxied indicates whether Cloudflare proxies the record.
    proxied: bool = False


setattr(DNSRecord, '__module__', 'dex_connectors.cloudflare.models')


# PurgeEntireCacheInput identifies one zone whose complete cache should be purged.
@dataclass(frozen=True, slots=True)
class PurgeEntireCacheInput:
    # ZoneID is the Cloudflare zone identifier.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})


setattr(PurgeEntireCacheInput, '__module__', 'dex_connectors.cloudflare.models')


# ListDNSRecordsInput selects one bounded DNS record page.
@dataclass(frozen=True, slots=True)
class ListDNSRecordsInput:
    # ZoneID is the Cloudflare zone identifier.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})
    # Page is the one-based page number; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage limits records per page; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListDNSRecordsInput, '__module__', 'dex_connectors.cloudflare.models')


# DNSRecordsPage contains a bounded record page and provider pagination.
@dataclass(frozen=True, slots=True)
class DNSRecordsPage:
    # Records contains the DNS records on this page.
    records: tuple[DNSRecord, ...] = ()
    # Page is the one-based current page.
    page: int = 0
    # TotalPages is the provider page count.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'records', _replace_nil_slices(self.records, 1))


DNSRecordsPage.__annotations__['records'] = tuple[DNSRecord, ...] | None
DNSRecordsPage.__dataclass_fields__['records'].type = tuple[DNSRecord, ...] | None
setattr(DNSRecordsPage, '__module__', 'dex_connectors.cloudflare.models')


# GetDNSRecordInput identifies one DNS record.
@dataclass(frozen=True, slots=True)
class GetDNSRecordInput:
    # ZoneID identifies the zone.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})
    # RecordID identifies the DNS record.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})


setattr(GetDNSRecordInput, '__module__', 'dex_connectors.cloudflare.models')


# UpdateDNSRecordInput overwrites one record with an absolute value.
@dataclass(frozen=True, slots=True)
class UpdateDNSRecordInput:
    # ZoneID identifies the zone.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})
    # RecordID identifies the DNS record.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})
    # Type is A, AAAA, CNAME, or TXT.
    type: str = ''
    # Name is the full DNS name.
    name: str = ''
    # Content is the address, target, or text value.
    content: str = ''
    # TTL is seconds, or one for Cloudflare automatic TTL.
    ttl: int = 0
    # Proxied enables Cloudflare proxying for eligible records.
    proxied: bool = False


setattr(UpdateDNSRecordInput, '__module__', 'dex_connectors.cloudflare.models')


# DeleteDNSRecordInput identifies one record to remove.
@dataclass(frozen=True, slots=True)
class DeleteDNSRecordInput:
    # ZoneID identifies the zone.
    zone_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'zoneId'})
    # RecordID identifies the DNS record.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})


setattr(DeleteDNSRecordInput, '__module__', 'dex_connectors.cloudflare.models')


# DeletedDNSRecord identifies the record Cloudflare deleted.
@dataclass(frozen=True, slots=True)
class DeletedDNSRecord:
    # ID is the deleted record identifier.
    id: str = ''


setattr(DeletedDNSRecord, '__module__', 'dex_connectors.cloudflare.models')
