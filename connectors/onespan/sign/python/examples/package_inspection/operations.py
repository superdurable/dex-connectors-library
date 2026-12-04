# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable OneSpan Sign package and signer Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.onespan_sign import (
    AddSignerInput,
    Connection,
    CreatedPackage,
    CreateDraftPackageInput,
    DeletedPackage,
    DeletePackageInput,
    GetSignerRoleInput,
    ListPackagesInput,
    ListSignerRolesInput,
    PackagesPage,
    RemoveSignerInput,
    SendPackageInput,
    SentPackage,
    SignerRoleID,
    SignerRoleIDsPage,
    TrashedPackage,
    TrashPackageInput,
    UpdatedPackage,
    UpdatePackageNameInput,
    UpdateSignerInput,
    new_add_signer_step,
    new_create_draft_package_step,
    new_delete_package_step,
    new_get_signer_role_step,
    new_list_packages_step,
    new_list_signer_roles_step,
    new_remove_signer_step,
    new_send_package_step,
    new_trash_package_step,
    new_update_package_name_step,
    new_update_signer_step,
)

CONNECTION_NAME = "onespan-sign"


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the listed result."
class _ListPackagesCompleted(dex.Step[QueryResult[PackagesPage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignListPackagesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PackagesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPackagesFlow(dex.Flow[ListPackagesInput]):
    """List transaction packages by status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPackagesCompleted()
        self._operation = new_list_packages_step(
            step_type="OneSpanSignListPackages",
            step_input_type=ListPackagesInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "List transaction packages by status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignListPackagesPython"

    def get_steps(self) -> dex.StepList[ListPackagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the created result."
class _CreateDraftPackageCompleted(dex.Step[MutationResult[CreatedPackage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignCreateDraftPackageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedPackage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDraftPackageFlow(dex.Flow[CreateDraftPackageInput]):
    """Create a draft transaction package without documents."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDraftPackageCompleted()
        self._operation = new_create_draft_package_step(
            step_type="OneSpanSignCreateDraftPackage",
            step_input_type=CreateDraftPackageInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Create a draft transaction package without documents.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignCreateDraftPackagePython"

    def get_steps(self) -> dex.StepList[CreateDraftPackageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the provider result."
class _UpdatePackageNameCompleted(dex.Step[MutationResult[UpdatedPackage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignUpdatePackageNameCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedPackage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePackageNameFlow(dex.Flow[UpdatePackageNameInput]):
    """Set the name of a draft transaction package."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePackageNameCompleted()
        self._operation = new_update_package_name_step(
            step_type="OneSpanSignUpdatePackageName",
            step_input_type=UpdatePackageNameInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Set the name of a draft transaction package.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignUpdatePackageNamePython"

    def get_steps(self) -> dex.StepList[UpdatePackageNameInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the sent result."
class _SendPackageCompleted(dex.Step[MutationResult[SentPackage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignSendPackageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentPackage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendPackageFlow(dex.Flow[SendPackageInput]):
    """Send a prepared transaction for signing."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendPackageCompleted()
        self._operation = new_send_package_step(
            step_type="OneSpanSignSendPackage",
            step_input_type=SendPackageInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Send a prepared transaction for signing.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignSendPackagePython"

    def get_steps(self) -> dex.StepList[SendPackageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the trashed result."
class _TrashPackageCompleted(dex.Step[MutationResult[TrashedPackage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignTrashPackageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TrashedPackage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TrashPackageFlow(dex.Flow[TrashPackageInput]):
    """Move a transaction to Trash."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TrashPackageCompleted()
        self._operation = new_trash_package_step(
            step_type="OneSpanSignTrashPackage",
            step_input_type=TrashPackageInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Move a transaction to Trash.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            trashed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignTrashPackagePython"

    def get_steps(self) -> dex.StepList[TrashPackageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the deleted result."
class _DeletePackageCompleted(dex.Step[MutationResult[DeletedPackage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignDeletePackageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedPackage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePackageFlow(dex.Flow[DeletePackageInput]):
    """Permanently delete a transaction package."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePackageCompleted()
        self._operation = new_delete_package_step(
            step_type="OneSpanSignDeletePackage",
            step_input_type=DeletePackageInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Permanently delete a transaction package.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignDeletePackagePython"

    def get_steps(self) -> dex.StepList[DeletePackageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the listed result."
class _ListSignerRolesCompleted(dex.Step[QueryResult[SignerRoleIDsPage]]):
    def get_step_type(self) -> str:
        return "OneSpanSignListSignerRolesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SignerRoleIDsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSignerRolesFlow(dex.Flow[ListSignerRolesInput]):
    """List signer role IDs in a transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSignerRolesCompleted()
        self._operation = new_list_signer_roles_step(
            step_type="OneSpanSignListSignerRoles",
            step_input_type=ListSignerRolesInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "List signer role IDs in a transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignListSignerRolesPython"

    def get_steps(self) -> dex.StepList[ListSignerRolesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the found result."
class _GetSignerRoleCompleted(dex.Step[QueryResult[SignerRoleID]]):
    def get_step_type(self) -> str:
        return "OneSpanSignGetSignerRoleCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SignerRoleID]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSignerRoleFlow(dex.Flow[GetSignerRoleInput]):
    """Check one signer role without returning identity details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSignerRoleCompleted()
        self._operation = new_get_signer_role_step(
            step_type="OneSpanSignGetSignerRole",
            step_input_type=GetSignerRoleInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Check one signer role without returning identity details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignGetSignerRolePython"

    def get_steps(self) -> dex.StepList[GetSignerRoleInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the added result."
class _AddSignerCompleted(dex.Step[MutationResult[SignerRoleID]]):
    def get_step_type(self) -> str:
        return "OneSpanSignAddSignerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SignerRoleID]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddSignerFlow(dex.Flow[AddSignerInput]):
    """Add one named signer role to a draft package."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddSignerCompleted()
        self._operation = new_add_signer_step(
            step_type="OneSpanSignAddSigner",
            step_input_type=AddSignerInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Add one named signer role to a draft package.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignAddSignerPython"

    def get_steps(self) -> dex.StepList[AddSignerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the provider result."
class _UpdateSignerCompleted(dex.Step[MutationResult[SignerRoleID]]):
    def get_step_type(self) -> str:
        return "OneSpanSignUpdateSignerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SignerRoleID]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSignerFlow(dex.Flow[UpdateSignerInput]):
    """Set a draft signer role's identity fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSignerCompleted()
        self._operation = new_update_signer_step(
            step_type="OneSpanSignUpdateSigner",
            step_input_type=UpdateSignerInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Set a draft signer role's identity fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignUpdateSignerPython"

    def get_steps(self) -> dex.StepList[UpdateSignerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:onespan-sign group-label:"OneSpan Sign"
# dex:explanation text:"Return the removed result."
class _RemoveSignerCompleted(dex.Step[MutationResult[SignerRoleID]]):
    def get_step_type(self) -> str:
        return "OneSpanSignRemoveSignerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SignerRoleID]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveSignerFlow(dex.Flow[RemoveSignerInput]):
    """Remove one signer role from a draft package."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveSignerCompleted()
        self._operation = new_remove_signer_step(
            step_type="OneSpanSignRemoveSigner",
            step_input_type=RemoveSignerInput,
            annotations={
                "groupId": "onespan-sign",
                "groupLabel": "OneSpan Sign",
                "explanation": "Remove one signer role from a draft package.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OneSpanSignRemoveSignerPython"

    def get_steps(self) -> dex.StepList[RemoveSignerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
