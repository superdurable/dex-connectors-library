# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Independent Flows for agreement listing and test agreement management."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.adobe_acrobat_sign import (
    AgreementPage,
    AgreementVisibility,
    CancelAgreementInput,
    CancelledAgreement,
    Connection,
    CreateAgreementReminderInput,
    CreatedAgreementReminder,
    ListAgreementsInput,
    UpdateAgreementVisibilityInput,
    new_cancel_agreement_step,
    new_create_agreement_reminder_step,
    new_list_agreements_step,
    new_update_agreement_visibility_step,
)

CONNECTION_NAME = "adobe-acrobat-sign"


# dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
# dex:explanation text:"Return the agreementlisting result."
class _CompleteAgreementListing(dex.Step[QueryResult[AgreementPage]]):
    def execute(self, context: dex.Context, input: QueryResult[AgreementPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AgreementListingFlow(dex.Flow[ListAgreementsInput]):
    """Read a bounded agreement page."""

    def __init__(self, connection: Connection) -> None:
        """Bind the operation to the static Acrobat Sign connection."""
        self.complete = _CompleteAgreementListing()
        self.operation = new_list_agreements_step(
            step_type="AcrobatSignAgreementListingRequest",
            step_input_type=ListAgreementsInput,
            annotations={
                "groupId": "acrobat-agreements",
                "groupLabel": "Acrobat Sign agreements",
                "explanation": "Read a bounded agreement page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return this example's stable Flow identity."""
        return "AcrobatSignAgreementListing"

    def get_steps(self) -> dex.StepList[ListAgreementsInput]:
        """Register the operation and its completion Step."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)


# dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
# dex:explanation text:"Return the agreementvisibility result."
class _CompleteAgreementVisibility(dex.Step[MutationResult[AgreementVisibility]]):
    def execute(self, context: dex.Context, input: MutationResult[AgreementVisibility]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AgreementVisibilityFlow(dex.Flow[UpdateAgreementVisibilityInput]):
    """Set the caller’s agreement visibility."""

    def __init__(self, connection: Connection) -> None:
        """Bind the operation to the static Acrobat Sign connection."""
        self.complete = _CompleteAgreementVisibility()
        self.operation = new_update_agreement_visibility_step(
            step_type="AcrobatSignAgreementVisibilityRequest",
            step_input_type=UpdateAgreementVisibilityInput,
            annotations={
                "groupId": "acrobat-agreements",
                "groupLabel": "Acrobat Sign agreements",
                "explanation": "Set the caller’s agreement visibility.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return this example's stable Flow identity."""
        return "AcrobatSignAgreementVisibility"

    def get_steps(self) -> dex.StepList[UpdateAgreementVisibilityInput]:
        """Register the operation and its completion Step."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)


# dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
# dex:explanation text:"Return the signingreminder result."
class _CompleteSigningReminder(dex.Step[MutationResult[CreatedAgreementReminder]]):
    def execute(
        self, context: dex.Context, input: MutationResult[CreatedAgreementReminder]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SigningReminderFlow(dex.Flow[CreateAgreementReminderInput]):
    """Schedule a reminder for the test participants."""

    def __init__(self, connection: Connection) -> None:
        """Bind the operation to the static Acrobat Sign connection."""
        self.complete = _CompleteSigningReminder()
        self.operation = new_create_agreement_reminder_step(
            step_type="AcrobatSignSigningReminderRequest",
            step_input_type=CreateAgreementReminderInput,
            annotations={
                "groupId": "acrobat-agreements",
                "groupLabel": "Acrobat Sign agreements",
                "explanation": "Schedule a reminder for the test participants.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return this example's stable Flow identity."""
        return "AcrobatSignSigningReminder"

    def get_steps(self) -> dex.StepList[CreateAgreementReminderInput]:
        """Register the operation and its completion Step."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)


# dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
# dex:explanation text:"Return the agreementcancellation result."
class _CompleteAgreementCancellation(dex.Step[MutationResult[CancelledAgreement]]):
    def execute(self, context: dex.Context, input: MutationResult[CancelledAgreement]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AgreementCancellationFlow(dex.Flow[CancelAgreementInput]):
    """Cancel the specified disposable agreement."""

    def __init__(self, connection: Connection) -> None:
        """Bind the operation to the static Acrobat Sign connection."""
        self.complete = _CompleteAgreementCancellation()
        self.operation = new_cancel_agreement_step(
            step_type="AcrobatSignAgreementCancellationRequest",
            step_input_type=CancelAgreementInput,
            annotations={
                "groupId": "acrobat-agreements",
                "groupLabel": "Acrobat Sign agreements",
                "explanation": "Cancel the specified disposable agreement.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            cancelled=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return this example's stable Flow identity."""
        return "AcrobatSignAgreementCancellation"

    def get_steps(self) -> dex.StepList[CancelAgreementInput]:
        """Register the operation and its completion Step."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)
