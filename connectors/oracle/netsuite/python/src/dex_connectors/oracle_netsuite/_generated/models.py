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


# ListCustomersInput selects one page of customer records.
@dataclass(frozen=True, slots=True)
class ListCustomersInput:
    # Limit is the page size from 1 to 1000.
    limit: int = 0
    # Offset is the zero-based result offset.
    offset: int = 0


setattr(ListCustomersInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# CustomerListItem identifies one customer in a list page.
@dataclass(frozen=True, slots=True)
class CustomerListItem:
    # ID is the numeric internal customer ID.
    id: str = ''


setattr(CustomerListItem, '__module__', 'dex_connectors.oracle_netsuite.models')


# CustomerList is a page of customer identities.
@dataclass(frozen=True, slots=True)
class CustomerList:
    # Items contains the identities returned on this page.
    items: tuple[CustomerListItem, ...] = ()
    # TotalResults is the provider's total count.
    total_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalResults'})
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


CustomerList.__annotations__['items'] = tuple[CustomerListItem, ...] | None
CustomerList.__dataclass_fields__['items'].type = tuple[CustomerListItem, ...] | None
setattr(CustomerList, '__module__', 'dex_connectors.oracle_netsuite.models')


# GetCustomerInput identifies a customer by its internal NetSuite ID.
@dataclass(frozen=True, slots=True)
class GetCustomerInput:
    # CustomerID is the non-secret numeric internal ID shown on the customer record.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(GetCustomerInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# CustomerSummary contains the customer's internal and entity IDs.
@dataclass(frozen=True, slots=True)
class CustomerSummary:
    # ID is the customer's internal ID.
    id: str = ''
    # EntityID is the customer ID displayed by NetSuite.
    entity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entityId'})


setattr(CustomerSummary, '__module__', 'dex_connectors.oracle_netsuite.models')


# CreateCustomerInput supplies a company customer and its subsidiary.
@dataclass(frozen=True, slots=True)
class CreateCustomerInput:
    # EntityID is the non-secret displayed customer identifier.
    entity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entityId'})
    # CompanyName is the customer's company name.
    company_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyName'})
    # SubsidiaryID is the numeric internal ID of the subsidiary.
    subsidiary_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subsidiaryId'})


setattr(CreateCustomerInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# UpdateCustomerInput replaces one customer's displayed ID.
@dataclass(frozen=True, slots=True)
class UpdateCustomerInput:
    # CustomerID is the numeric internal customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # EntityID is the new displayed customer identifier.
    entity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entityId'})


setattr(UpdateCustomerInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# ListVendorsInput selects one page of vendor records.
@dataclass(frozen=True, slots=True)
class ListVendorsInput:
    # Limit is the page size from 1 to 1000.
    limit: int = 0
    # Offset is the zero-based result offset.
    offset: int = 0


setattr(ListVendorsInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# VendorListItem identifies one vendor in a list page.
@dataclass(frozen=True, slots=True)
class VendorListItem:
    # ID is the numeric internal vendor ID.
    id: str = ''


setattr(VendorListItem, '__module__', 'dex_connectors.oracle_netsuite.models')


# VendorList is a page of vendor identities.
@dataclass(frozen=True, slots=True)
class VendorList:
    # Items contains the identities returned on this page.
    items: tuple[VendorListItem, ...] = ()
    # TotalResults is the provider's total count.
    total_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalResults'})
    # HasMore reports whether another page follows.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


VendorList.__annotations__['items'] = tuple[VendorListItem, ...] | None
VendorList.__dataclass_fields__['items'].type = tuple[VendorListItem, ...] | None
setattr(VendorList, '__module__', 'dex_connectors.oracle_netsuite.models')


# GetVendorInput identifies a vendor by its internal NetSuite ID.
@dataclass(frozen=True, slots=True)
class GetVendorInput:
    # VendorID is the non-secret numeric internal ID shown on the vendor record.
    vendor_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'vendorId'})


setattr(GetVendorInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# VendorSummary contains the vendor's internal and entity IDs.
@dataclass(frozen=True, slots=True)
class VendorSummary:
    # ID is the vendor's internal ID.
    id: str = ''
    # EntityID is the vendor ID displayed by NetSuite.
    entity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entityId'})


setattr(VendorSummary, '__module__', 'dex_connectors.oracle_netsuite.models')


# CreateVendorInput supplies a company vendor and its subsidiary.
@dataclass(frozen=True, slots=True)
class CreateVendorInput:
    # EntityID is the non-secret displayed vendor identifier.
    entity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entityId'})
    # CompanyName is the vendor's company name.
    company_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyName'})
    # SubsidiaryID is the optional numeric subsidiary ID for OneWorld accounts.
    subsidiary_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subsidiaryId'})


setattr(CreateVendorInput, '__module__', 'dex_connectors.oracle_netsuite.models')


# UpdateVendorInput replaces one vendor's displayed ID.
@dataclass(frozen=True, slots=True)
class UpdateVendorInput:
    # VendorID is the numeric internal vendor ID.
    vendor_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'vendorId'})
    # EntityID is the new displayed vendor identifier.
    entity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entityId'})


setattr(UpdateVendorInput, '__module__', 'dex_connectors.oracle_netsuite.models')
