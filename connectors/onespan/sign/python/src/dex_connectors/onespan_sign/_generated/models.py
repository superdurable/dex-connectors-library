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


# GetPackageInput selects a package by its non-secret ID.
@dataclass(frozen=True, slots=True)
class GetPackageInput:
    # PackageID is the ID returned by OneSpan Sign when a package is created.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})


setattr(GetPackageInput, '__module__', 'dex_connectors.onespan_sign.models')


# PackageStatus excludes signer identities and document contents.
@dataclass(frozen=True, slots=True)
class PackageStatus:
    # ID is the OneSpan Sign package ID.
    id: str = ''
    # Name is the package name.
    name: str = ''
    # Status is a OneSpan Sign package state such as COMPLETED.
    status: str = ''


setattr(PackageStatus, '__module__', 'dex_connectors.onespan_sign.models')


# ListPackagesInput selects an inclusive package page and status.
@dataclass(frozen=True, slots=True)
class ListPackagesInput:
    # From is the one-based first package position.
    from_: int = _dataclass_field(default=0, metadata={'dex_json_name': 'from'})
    # To is the inclusive last position, at most one hundred items after From.
    to: int = 0
    # Status is DRAFT, SENT, COMPLETED, DECLINED, EXPIRED, or ARCHIVED.
    status: str = ''


setattr(ListPackagesInput, '__module__', 'dex_connectors.onespan_sign.models')


# PackagesPage contains bounded transaction identities and the matching count.
@dataclass(frozen=True, slots=True)
class PackagesPage:
    # Packages omit signer identities and document contents.
    packages: tuple[PackageStatus, ...] = ()
    # Count is the provider's total count for the status query.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'packages', _replace_nil_slices(self.packages, 1))


PackagesPage.__annotations__['packages'] = tuple[PackageStatus, ...] | None
PackagesPage.__dataclass_fields__['packages'].type = tuple[PackageStatus, ...] | None
setattr(PackagesPage, '__module__', 'dex_connectors.onespan_sign.models')


# CreateDraftPackageInput names a new draft transaction.
@dataclass(frozen=True, slots=True)
class CreateDraftPackageInput:
    # Name is the non-empty transaction title.
    name: str = ''


setattr(CreateDraftPackageInput, '__module__', 'dex_connectors.onespan_sign.models')


# CreatedPackage identifies the new draft transaction.
@dataclass(frozen=True, slots=True)
class CreatedPackage:
    # ID is the returned package ID.
    id: str = ''


setattr(CreatedPackage, '__module__', 'dex_connectors.onespan_sign.models')


# UpdatePackageNameInput selects a draft and its new title.
@dataclass(frozen=True, slots=True)
class UpdatePackageNameInput:
    # PackageID is the package to update.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})
    # Name is the new non-empty title.
    name: str = ''


setattr(UpdatePackageNameInput, '__module__', 'dex_connectors.onespan_sign.models')


# UpdatedPackage identifies a package after a title update.
@dataclass(frozen=True, slots=True)
class UpdatedPackage:
    # ID is the package ID.
    id: str = ''
    # Name is the requested title.
    name: str = ''


setattr(UpdatedPackage, '__module__', 'dex_connectors.onespan_sign.models')


# SendPackageInput selects a prepared draft for delivery.
@dataclass(frozen=True, slots=True)
class SendPackageInput:
    # PackageID is the transaction to send.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})


setattr(SendPackageInput, '__module__', 'dex_connectors.onespan_sign.models')


# SentPackage identifies the transaction sent for signing.
@dataclass(frozen=True, slots=True)
class SentPackage:
    # ID is the package ID.
    id: str = ''
    # Status is SENT.
    status: str = ''


setattr(SentPackage, '__module__', 'dex_connectors.onespan_sign.models')


# TrashPackageInput selects a transaction to move to Trash.
@dataclass(frozen=True, slots=True)
class TrashPackageInput:
    # PackageID is the transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})


setattr(TrashPackageInput, '__module__', 'dex_connectors.onespan_sign.models')


# TrashedPackage identifies the transaction moved to Trash.
@dataclass(frozen=True, slots=True)
class TrashedPackage:
    # ID is the package ID.
    id: str = ''


setattr(TrashedPackage, '__module__', 'dex_connectors.onespan_sign.models')


# DeletePackageInput selects a transaction for permanent deletion.
@dataclass(frozen=True, slots=True)
class DeletePackageInput:
    # PackageID is the transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})


setattr(DeletePackageInput, '__module__', 'dex_connectors.onespan_sign.models')


# DeletedPackage identifies the permanently deleted transaction.
@dataclass(frozen=True, slots=True)
class DeletedPackage:
    # ID is the package ID.
    id: str = ''


setattr(DeletedPackage, '__module__', 'dex_connectors.onespan_sign.models')


# ListSignerRolesInput selects one transaction's roles.
@dataclass(frozen=True, slots=True)
class ListSignerRolesInput:
    # PackageID is the transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})


setattr(ListSignerRolesInput, '__module__', 'dex_connectors.onespan_sign.models')


# SignerRoleIDsPage lists signer roles without identity details.
@dataclass(frozen=True, slots=True)
class SignerRoleIDsPage:
    # RoleIDs are the package's signer role identifiers.
    role_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'roleIds'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'role_ids', _replace_nil_slices(self.role_ids, 1))


SignerRoleIDsPage.__annotations__['role_ids'] = tuple[str, ...] | None
SignerRoleIDsPage.__dataclass_fields__['role_ids'].type = tuple[str, ...] | None
setattr(SignerRoleIDsPage, '__module__', 'dex_connectors.onespan_sign.models')


# GetSignerRoleInput selects one role in a transaction.
@dataclass(frozen=True, slots=True)
class GetSignerRoleInput:
    # PackageID is the transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})
    # RoleID is the signer role ID.
    role_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'roleId'})


setattr(GetSignerRoleInput, '__module__', 'dex_connectors.onespan_sign.models')


# SignerRoleID identifies a signer role without exposing signer identity.
@dataclass(frozen=True, slots=True)
class SignerRoleID:
    # RoleID is the role identifier within one package.
    role_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'roleId'})


setattr(SignerRoleID, '__module__', 'dex_connectors.onespan_sign.models')


# AddSignerInput supplies one signer role for a draft transaction.
@dataclass(frozen=True, slots=True)
class AddSignerInput:
    # PackageID is the draft transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})
    # RoleID is a stable role identifier chosen by the application.
    role_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'roleId'})
    # Email is the signer's delivery address; it is not returned or logged.
    email: str = ''
    # FirstName is the signer's given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the signer's family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})


setattr(AddSignerInput, '__module__', 'dex_connectors.onespan_sign.models')


# UpdateSignerInput replaces one draft signer role's identity.
@dataclass(frozen=True, slots=True)
class UpdateSignerInput:
    # PackageID is the draft transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})
    # RoleID is the signer role ID.
    role_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'roleId'})
    # Email is the new delivery address.
    email: str = ''
    # FirstName is the new given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the new family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})


setattr(UpdateSignerInput, '__module__', 'dex_connectors.onespan_sign.models')


# RemoveSignerInput selects one draft signer role to remove.
@dataclass(frozen=True, slots=True)
class RemoveSignerInput:
    # PackageID is the draft transaction ID.
    package_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'packageId'})
    # RoleID is the signer role ID.
    role_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'roleId'})


setattr(RemoveSignerInput, '__module__', 'dex_connectors.onespan_sign.models')
