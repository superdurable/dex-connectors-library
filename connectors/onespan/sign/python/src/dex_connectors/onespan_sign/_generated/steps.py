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
from ..models import AddSignerInput, CreateDraftPackageInput, CreatedPackage, DeletePackageInput, DeletedPackage, GetPackageInput, GetSignerRoleInput, ListPackagesInput, ListSignerRolesInput, PackageStatus, PackagesPage, RemoveSignerInput, SendPackageInput, SentPackage, SignerRoleID, SignerRoleIDsPage, TrashPackageInput, TrashedPackage, UpdatePackageNameInput, UpdateSignerInput, UpdatedPackage

StepInput = TypeVar("StepInput")

def new_get_package_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPackageInput],
    found: dex.StepTarget[QueryResult[PackageStatus]],
    not_found: dex.StepTarget[QueryResult[PackageStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PackageStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PackageStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[PackageStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PackageStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPackageInput, PackageStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_package"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_package_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_list_packages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPackagesInput],
    listed: dex.StepTarget[QueryResult[PackagesPage]],
    provider_rejected: dex.StepTarget[QueryResult[PackagesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PackagesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PackagesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PackagesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPackagesInput, PackagesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_packages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_packages_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_create_draft_package_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDraftPackageInput],
    created: dex.StepTarget[MutationResult[CreatedPackage]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedPackage]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedPackage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedPackage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedPackage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDraftPackageInput, CreatedPackage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_draft_package"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_draft_package_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_update_package_name_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePackageNameInput],
    updated: dex.StepTarget[MutationResult[UpdatedPackage]],
    not_found: dex.StepTarget[MutationResult[UpdatedPackage]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedPackage]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedPackage]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedPackage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedPackage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePackageNameInput, UpdatedPackage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_package_name"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_package_name_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_send_package_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendPackageInput],
    sent: dex.StepTarget[MutationResult[SentPackage]],
    not_found: dex.StepTarget[MutationResult[SentPackage]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SentPackage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentPackage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentPackage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentPackage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendPackageInput, SentPackage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_package"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_package_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_trash_package_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TrashPackageInput],
    trashed: dex.StepTarget[MutationResult[TrashedPackage]],
    not_found: dex.StepTarget[MutationResult[TrashedPackage]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TrashedPackage]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TrashedPackage]] | None = None,
    defect: dex.StepTarget[MutationResult[TrashedPackage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TrashedPackage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TrashPackageInput, TrashedPackage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "trashed": trashed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "trash_package"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_trash_package_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_delete_package_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeletePackageInput],
    deleted: dex.StepTarget[MutationResult[DeletedPackage]],
    not_found: dex.StepTarget[MutationResult[DeletedPackage]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedPackage]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedPackage]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedPackage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedPackage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeletePackageInput, DeletedPackage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_package"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_package_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_list_signer_roles_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSignerRolesInput],
    listed: dex.StepTarget[QueryResult[SignerRoleIDsPage]],
    provider_rejected: dex.StepTarget[QueryResult[SignerRoleIDsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SignerRoleIDsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SignerRoleIDsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SignerRoleIDsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSignerRolesInput, SignerRoleIDsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_signer_roles"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_signer_roles_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_get_signer_role_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSignerRoleInput],
    found: dex.StepTarget[QueryResult[SignerRoleID]],
    not_found: dex.StepTarget[QueryResult[SignerRoleID]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SignerRoleID]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SignerRoleID]] | None = None,
    defect: dex.StepTarget[QueryResult[SignerRoleID]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SignerRoleID]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSignerRoleInput, SignerRoleID]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_signer_role"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_signer_role_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_add_signer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddSignerInput],
    added: dex.StepTarget[MutationResult[SignerRoleID]],
    provider_rejected: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    defect: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SignerRoleID]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddSignerInput, SignerRoleID]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "add_signer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_add_signer_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_update_signer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSignerInput],
    updated: dex.StepTarget[MutationResult[SignerRoleID]],
    not_found: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    defect: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SignerRoleID]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSignerInput, SignerRoleID]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_signer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_signer_step, '__module__', 'dex_connectors.onespan_sign.steps')

def new_remove_signer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RemoveSignerInput],
    removed: dex.StepTarget[MutationResult[SignerRoleID]],
    not_found: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    defect: dex.StepTarget[MutationResult[SignerRoleID]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SignerRoleID]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RemoveSignerInput, SignerRoleID]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OneSpan Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OneSpan Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OneSpan Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "remove_signer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_signer_step, '__module__', 'dex_connectors.onespan_sign.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
