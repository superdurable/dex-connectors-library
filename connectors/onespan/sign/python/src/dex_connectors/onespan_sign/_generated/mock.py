# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AddSignerInput, CreateDraftPackageInput, CreatedPackage, DeletePackageInput, DeletedPackage, GetPackageInput, GetSignerRoleInput, ListPackagesInput, ListSignerRolesInput, PackageStatus, PackagesPage, RemoveSignerInput, SendPackageInput, SentPackage, SignerRoleID, SignerRoleIDsPage, TrashPackageInput, TrashedPackage, UpdatePackageNameInput, UpdateSignerInput, UpdatedPackage
from .definitions import CONNECTOR_ID, ADDED, ADD_SIGNER_DEFINITION, CREATED, CREATE_DRAFT_PACKAGE_DEFINITION, DEFECT, DELETED, DELETE_PACKAGE_DEFINITION, FOUND, GET_PACKAGE_DEFINITION, GET_SIGNER_ROLE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_PACKAGES_DEFINITION, LIST_SIGNER_ROLES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_SIGNER_DEFINITION, SEND_PACKAGE_DEFINITION, SENT, TRASHED, TRASH_PACKAGE_DEFINITION, UNCERTAIN, UPDATED, UPDATE_PACKAGE_NAME_DEFINITION, UPDATE_SIGNER_DEFINITION

def get_package_found(value: PackageStatus, failure: Failure | None = None) -> Case[PackageStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_package_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_package_not_found(value: PackageStatus, failure: Failure | None = None) -> Case[PackageStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_package_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_package_provider_rejected(value: PackageStatus, failure: Failure | None = None) -> Case[PackageStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_package_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_package_invalid_response(value: PackageStatus, failure: Failure | None = None) -> Case[PackageStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_package_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_package_defect(value: PackageStatus, failure: Failure | None = None) -> Case[PackageStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_package_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_package_retry(failure: Failure, after_seconds: float = 0) -> Case[PackageStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_package_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_package_found_default() -> Case[PackageStatus]:
    return Case.branch_result(FOUND, PackageStatus(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI=', name='Example agreement', status='COMPLETED'))

setattr(get_package_found_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_packages_listed(value: PackagesPage, failure: Failure | None = None) -> Case[PackagesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_packages_listed, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_packages_provider_rejected(value: PackagesPage, failure: Failure | None = None) -> Case[PackagesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_packages_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_packages_invalid_response(value: PackagesPage, failure: Failure | None = None) -> Case[PackagesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_packages_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_packages_defect(value: PackagesPage, failure: Failure | None = None) -> Case[PackagesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_packages_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_packages_retry(failure: Failure, after_seconds: float = 0) -> Case[PackagesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_packages_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_packages_listed_default() -> Case[PackagesPage]:
    return Case.branch_result(LISTED, PackagesPage(packages=(PackageStatus(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI=', name='Example agreement', status='DRAFT'),), count=1))

setattr(list_packages_listed_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def create_draft_package_created(value: CreatedPackage, failure: Failure | None = None) -> Case[CreatedPackage]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_draft_package_created, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def create_draft_package_provider_rejected(value: CreatedPackage, failure: Failure | None = None) -> Case[CreatedPackage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_draft_package_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def create_draft_package_defect(value: CreatedPackage, failure: Failure | None = None) -> Case[CreatedPackage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_draft_package_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def create_draft_package_uncertain(value: CreatedPackage, failure: Failure) -> Case[CreatedPackage]:
    return Case.uncertain(value, failure)

setattr(create_draft_package_uncertain, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def create_draft_package_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedPackage]:
    return Case.retry(failure, after_seconds)

setattr(create_draft_package_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def create_draft_package_created_default() -> Case[CreatedPackage]:
    return Case.branch_result(CREATED, CreatedPackage(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI='))

setattr(create_draft_package_created_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_updated(value: UpdatedPackage, failure: Failure | None = None) -> Case[UpdatedPackage]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_package_name_updated, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_not_found(value: UpdatedPackage, failure: Failure | None = None) -> Case[UpdatedPackage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_package_name_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_provider_rejected(value: UpdatedPackage, failure: Failure | None = None) -> Case[UpdatedPackage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_package_name_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_invalid_response(value: UpdatedPackage, failure: Failure | None = None) -> Case[UpdatedPackage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_package_name_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_defect(value: UpdatedPackage, failure: Failure | None = None) -> Case[UpdatedPackage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_package_name_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedPackage]:
    return Case.retry(failure, after_seconds)

setattr(update_package_name_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_package_name_updated_default() -> Case[UpdatedPackage]:
    return Case.branch_result(UPDATED, UpdatedPackage(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI=', name='Example agreement'))

setattr(update_package_name_updated_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_sent(value: SentPackage, failure: Failure | None = None) -> Case[SentPackage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_package_sent, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_not_found(value: SentPackage, failure: Failure | None = None) -> Case[SentPackage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(send_package_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_provider_rejected(value: SentPackage, failure: Failure | None = None) -> Case[SentPackage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_package_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_defect(value: SentPackage, failure: Failure | None = None) -> Case[SentPackage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_package_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_uncertain(value: SentPackage, failure: Failure) -> Case[SentPackage]:
    return Case.uncertain(value, failure)

setattr(send_package_uncertain, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_retry(failure: Failure, after_seconds: float = 0) -> Case[SentPackage]:
    return Case.retry(failure, after_seconds)

setattr(send_package_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def send_package_sent_default() -> Case[SentPackage]:
    return Case.branch_result(SENT, SentPackage(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI=', status='SENT'))

setattr(send_package_sent_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_trashed(value: TrashedPackage, failure: Failure | None = None) -> Case[TrashedPackage]:
    return Case.branch_result(TRASHED, value, failure)

setattr(trash_package_trashed, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_not_found(value: TrashedPackage, failure: Failure | None = None) -> Case[TrashedPackage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(trash_package_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_provider_rejected(value: TrashedPackage, failure: Failure | None = None) -> Case[TrashedPackage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trash_package_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_invalid_response(value: TrashedPackage, failure: Failure | None = None) -> Case[TrashedPackage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(trash_package_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_defect(value: TrashedPackage, failure: Failure | None = None) -> Case[TrashedPackage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trash_package_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_retry(failure: Failure, after_seconds: float = 0) -> Case[TrashedPackage]:
    return Case.retry(failure, after_seconds)

setattr(trash_package_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def trash_package_trashed_default() -> Case[TrashedPackage]:
    return Case.branch_result(TRASHED, TrashedPackage(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI='))

setattr(trash_package_trashed_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_deleted(value: DeletedPackage, failure: Failure | None = None) -> Case[DeletedPackage]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_package_deleted, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_not_found(value: DeletedPackage, failure: Failure | None = None) -> Case[DeletedPackage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_package_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_provider_rejected(value: DeletedPackage, failure: Failure | None = None) -> Case[DeletedPackage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_package_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_invalid_response(value: DeletedPackage, failure: Failure | None = None) -> Case[DeletedPackage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_package_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_defect(value: DeletedPackage, failure: Failure | None = None) -> Case[DeletedPackage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_package_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedPackage]:
    return Case.retry(failure, after_seconds)

setattr(delete_package_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def delete_package_deleted_default() -> Case[DeletedPackage]:
    return Case.branch_result(DELETED, DeletedPackage(id='9sKhW-h-qS9m6Ho3zRv3n2a-rkI='))

setattr(delete_package_deleted_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_signer_roles_listed(value: SignerRoleIDsPage, failure: Failure | None = None) -> Case[SignerRoleIDsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_signer_roles_listed, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_signer_roles_provider_rejected(value: SignerRoleIDsPage, failure: Failure | None = None) -> Case[SignerRoleIDsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_signer_roles_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_signer_roles_invalid_response(value: SignerRoleIDsPage, failure: Failure | None = None) -> Case[SignerRoleIDsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_signer_roles_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_signer_roles_defect(value: SignerRoleIDsPage, failure: Failure | None = None) -> Case[SignerRoleIDsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_signer_roles_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_signer_roles_retry(failure: Failure, after_seconds: float = 0) -> Case[SignerRoleIDsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_signer_roles_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def list_signer_roles_listed_default() -> Case[SignerRoleIDsPage]:
    return Case.branch_result(LISTED, SignerRoleIDsPage(role_ids=('Signer1',)))

setattr(list_signer_roles_listed_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_found(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_signer_role_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_not_found(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_signer_role_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_provider_rejected(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_signer_role_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_invalid_response(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_signer_role_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_defect(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_signer_role_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_retry(failure: Failure, after_seconds: float = 0) -> Case[SignerRoleID]:
    return Case.retry(failure, after_seconds)

setattr(get_signer_role_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def get_signer_role_found_default() -> Case[SignerRoleID]:
    return Case.branch_result(FOUND, SignerRoleID(role_id='Signer1'))

setattr(get_signer_role_found_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def add_signer_added(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_signer_added, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def add_signer_provider_rejected(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_signer_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def add_signer_defect(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_signer_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def add_signer_uncertain(value: SignerRoleID, failure: Failure) -> Case[SignerRoleID]:
    return Case.uncertain(value, failure)

setattr(add_signer_uncertain, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def add_signer_retry(failure: Failure, after_seconds: float = 0) -> Case[SignerRoleID]:
    return Case.retry(failure, after_seconds)

setattr(add_signer_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def add_signer_added_default() -> Case[SignerRoleID]:
    return Case.branch_result(ADDED, SignerRoleID(role_id='Signer1'))

setattr(add_signer_added_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_updated(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_signer_updated, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_not_found(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_signer_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_provider_rejected(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_signer_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_invalid_response(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_signer_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_defect(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_signer_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_retry(failure: Failure, after_seconds: float = 0) -> Case[SignerRoleID]:
    return Case.retry(failure, after_seconds)

setattr(update_signer_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def update_signer_updated_default() -> Case[SignerRoleID]:
    return Case.branch_result(UPDATED, SignerRoleID(role_id='Signer1'))

setattr(update_signer_updated_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_removed(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_signer_removed, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_not_found(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_signer_not_found, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_provider_rejected(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_signer_provider_rejected, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_invalid_response(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_signer_invalid_response, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_defect(value: SignerRoleID, failure: Failure | None = None) -> Case[SignerRoleID]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_signer_defect, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_retry(failure: Failure, after_seconds: float = 0) -> Case[SignerRoleID]:
    return Case.retry(failure, after_seconds)

setattr(remove_signer_retry, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

def remove_signer_removed_default() -> Case[SignerRoleID]:
    return Case.branch_result(REMOVED, SignerRoleID(role_id='Signer1'))

setattr(remove_signer_removed_default, '__module__', "dex_connectors.onespan_sign.onespan_signmock")


class Mock:

    def __init__(self, connection_name: str = "onespan-sign") -> None:
        self.get_package_script: Query[GetPackageInput, PackageStatus] = Query(GET_PACKAGE_DEFINITION)
        self.get_package_script.default(get_package_found_default())
        self.list_packages_script: Query[ListPackagesInput, PackagesPage] = Query(LIST_PACKAGES_DEFINITION)
        self.list_packages_script.default(list_packages_listed_default())
        self.create_draft_package_script: Mutation[CreateDraftPackageInput, CreatedPackage] = Mutation(CREATE_DRAFT_PACKAGE_DEFINITION)
        self.create_draft_package_script.default(create_draft_package_created_default())
        self.update_package_name_script: Mutation[UpdatePackageNameInput, UpdatedPackage] = Mutation(UPDATE_PACKAGE_NAME_DEFINITION)
        self.update_package_name_script.default(update_package_name_updated_default())
        self.send_package_script: Mutation[SendPackageInput, SentPackage] = Mutation(SEND_PACKAGE_DEFINITION)
        self.send_package_script.default(send_package_sent_default())
        self.trash_package_script: Mutation[TrashPackageInput, TrashedPackage] = Mutation(TRASH_PACKAGE_DEFINITION)
        self.trash_package_script.default(trash_package_trashed_default())
        self.delete_package_script: Mutation[DeletePackageInput, DeletedPackage] = Mutation(DELETE_PACKAGE_DEFINITION)
        self.delete_package_script.default(delete_package_deleted_default())
        self.list_signer_roles_script: Query[ListSignerRolesInput, SignerRoleIDsPage] = Query(LIST_SIGNER_ROLES_DEFINITION)
        self.list_signer_roles_script.default(list_signer_roles_listed_default())
        self.get_signer_role_script: Query[GetSignerRoleInput, SignerRoleID] = Query(GET_SIGNER_ROLE_DEFINITION)
        self.get_signer_role_script.default(get_signer_role_found_default())
        self.add_signer_script: Mutation[AddSignerInput, SignerRoleID] = Mutation(ADD_SIGNER_DEFINITION)
        self.add_signer_script.default(add_signer_added_default())
        self.update_signer_script: Mutation[UpdateSignerInput, SignerRoleID] = Mutation(UPDATE_SIGNER_DEFINITION)
        self.update_signer_script.default(update_signer_updated_default())
        self.remove_signer_script: Mutation[RemoveSignerInput, SignerRoleID] = Mutation(REMOVE_SIGNER_DEFINITION)
        self.remove_signer_script.default(remove_signer_removed_default())
        self._connection = new_connection_with_operations(
            get_package=self.get_package_script,
            list_packages=self.list_packages_script,
            create_draft_package=self.create_draft_package_script,
            update_package_name=self.update_package_name_script,
            send_package=self.send_package_script,
            trash_package=self.trash_package_script,
            delete_package=self.delete_package_script,
            list_signer_roles=self.list_signer_roles_script,
            get_signer_role=self.get_signer_role_script,
            add_signer=self.add_signer_script,
            update_signer=self.update_signer_script,
            remove_signer=self.remove_signer_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.onespan_sign.onespan_signmock")

__all__ = [
    "Mock",
    "get_package_found",
    "get_package_not_found",
    "get_package_provider_rejected",
    "get_package_invalid_response",
    "get_package_defect",
    "get_package_retry",
    "get_package_found_default",
    "list_packages_listed",
    "list_packages_provider_rejected",
    "list_packages_invalid_response",
    "list_packages_defect",
    "list_packages_retry",
    "list_packages_listed_default",
    "create_draft_package_created",
    "create_draft_package_provider_rejected",
    "create_draft_package_defect",
    "create_draft_package_uncertain",
    "create_draft_package_retry",
    "create_draft_package_created_default",
    "update_package_name_updated",
    "update_package_name_not_found",
    "update_package_name_provider_rejected",
    "update_package_name_invalid_response",
    "update_package_name_defect",
    "update_package_name_retry",
    "update_package_name_updated_default",
    "send_package_sent",
    "send_package_not_found",
    "send_package_provider_rejected",
    "send_package_defect",
    "send_package_uncertain",
    "send_package_retry",
    "send_package_sent_default",
    "trash_package_trashed",
    "trash_package_not_found",
    "trash_package_provider_rejected",
    "trash_package_invalid_response",
    "trash_package_defect",
    "trash_package_retry",
    "trash_package_trashed_default",
    "delete_package_deleted",
    "delete_package_not_found",
    "delete_package_provider_rejected",
    "delete_package_invalid_response",
    "delete_package_defect",
    "delete_package_retry",
    "delete_package_deleted_default",
    "list_signer_roles_listed",
    "list_signer_roles_provider_rejected",
    "list_signer_roles_invalid_response",
    "list_signer_roles_defect",
    "list_signer_roles_retry",
    "list_signer_roles_listed_default",
    "get_signer_role_found",
    "get_signer_role_not_found",
    "get_signer_role_provider_rejected",
    "get_signer_role_invalid_response",
    "get_signer_role_defect",
    "get_signer_role_retry",
    "get_signer_role_found_default",
    "add_signer_added",
    "add_signer_provider_rejected",
    "add_signer_defect",
    "add_signer_uncertain",
    "add_signer_retry",
    "add_signer_added_default",
    "update_signer_updated",
    "update_signer_not_found",
    "update_signer_provider_rejected",
    "update_signer_invalid_response",
    "update_signer_defect",
    "update_signer_retry",
    "update_signer_updated_default",
    "remove_signer_removed",
    "remove_signer_not_found",
    "remove_signer_provider_rejected",
    "remove_signer_invalid_response",
    "remove_signer_defect",
    "remove_signer_retry",
    "remove_signer_removed_default",
]
