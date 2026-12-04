# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AgreementPage, AgreementStatus, AgreementVisibility, CancelAgreementInput, CancelledAgreement, CreateAgreementReminderInput, CreatedAgreementReminder, GetAgreementInput, ListAgreementsInput, UpdateAgreementVisibilityInput
from .definitions import CONNECTOR_ID, CANCELLED, CANCEL_AGREEMENT_DEFINITION, CREATED, CREATE_AGREEMENT_REMINDER_DEFINITION, DEFECT, FOUND, GET_AGREEMENT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_AGREEMENTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_AGREEMENT_VISIBILITY_DEFINITION

def cancel_agreement_cancelled(value: CancelledAgreement, failure: Failure | None = None) -> Case[CancelledAgreement]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_agreement_cancelled, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def cancel_agreement_not_found(value: CancelledAgreement, failure: Failure | None = None) -> Case[CancelledAgreement]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_agreement_not_found, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def cancel_agreement_provider_rejected(value: CancelledAgreement, failure: Failure | None = None) -> Case[CancelledAgreement]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_agreement_provider_rejected, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def cancel_agreement_invalid_response(value: CancelledAgreement, failure: Failure | None = None) -> Case[CancelledAgreement]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_agreement_invalid_response, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def cancel_agreement_defect(value: CancelledAgreement, failure: Failure | None = None) -> Case[CancelledAgreement]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_agreement_defect, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def cancel_agreement_retry(failure: Failure, after_seconds: float = 0) -> Case[CancelledAgreement]:
    return Case.retry(failure, after_seconds)

setattr(cancel_agreement_retry, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def cancel_agreement_cancelled_default() -> Case[CancelledAgreement]:
    return Case.branch_result(CANCELLED, CancelledAgreement(agreement_id='3AAABLblqZNOTREALAGREEMENTID5_BjiH', status='CANCELLED'))

setattr(cancel_agreement_cancelled_default, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def create_agreement_reminder_created(value: CreatedAgreementReminder, failure: Failure | None = None) -> Case[CreatedAgreementReminder]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_agreement_reminder_created, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def create_agreement_reminder_provider_rejected(value: CreatedAgreementReminder, failure: Failure | None = None) -> Case[CreatedAgreementReminder]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_agreement_reminder_provider_rejected, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def create_agreement_reminder_uncertain(value: CreatedAgreementReminder, failure: Failure) -> Case[CreatedAgreementReminder]:
    return Case.uncertain(value, failure)

setattr(create_agreement_reminder_uncertain, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def create_agreement_reminder_defect(value: CreatedAgreementReminder, failure: Failure | None = None) -> Case[CreatedAgreementReminder]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_agreement_reminder_defect, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def create_agreement_reminder_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedAgreementReminder]:
    return Case.retry(failure, after_seconds)

setattr(create_agreement_reminder_retry, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def create_agreement_reminder_created_default() -> Case[CreatedAgreementReminder]:
    return Case.branch_result(CREATED, CreatedAgreementReminder(reminder_id='SAMPLE_REMINDER_ID'))

setattr(create_agreement_reminder_created_default, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_found(value: AgreementStatus, failure: Failure | None = None) -> Case[AgreementStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_agreement_found, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_not_found(value: AgreementStatus, failure: Failure | None = None) -> Case[AgreementStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_agreement_not_found, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_provider_rejected(value: AgreementStatus, failure: Failure | None = None) -> Case[AgreementStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_agreement_provider_rejected, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_invalid_response(value: AgreementStatus, failure: Failure | None = None) -> Case[AgreementStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_agreement_invalid_response, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_defect(value: AgreementStatus, failure: Failure | None = None) -> Case[AgreementStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_agreement_defect, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_retry(failure: Failure, after_seconds: float = 0) -> Case[AgreementStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_agreement_retry, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def get_agreement_found_default() -> Case[AgreementStatus]:
    return Case.branch_result(FOUND, AgreementStatus(id='3AAABLblqZNOTREALAGREEMENTID5_BjiH', name='Example agreement', status='SIGNED'))

setattr(get_agreement_found_default, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def list_agreements_listed(value: AgreementPage, failure: Failure | None = None) -> Case[AgreementPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_agreements_listed, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def list_agreements_provider_rejected(value: AgreementPage, failure: Failure | None = None) -> Case[AgreementPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_agreements_provider_rejected, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def list_agreements_invalid_response(value: AgreementPage, failure: Failure | None = None) -> Case[AgreementPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_agreements_invalid_response, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def list_agreements_defect(value: AgreementPage, failure: Failure | None = None) -> Case[AgreementPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_agreements_defect, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def list_agreements_retry(failure: Failure, after_seconds: float = 0) -> Case[AgreementPage]:
    return Case.retry(failure, after_seconds)

setattr(list_agreements_retry, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def list_agreements_listed_default() -> Case[AgreementPage]:
    return Case.branch_result(LISTED, AgreementPage(agreements=(AgreementStatus(id='3AAABLblqZNOTREALAGREEMENTID5_BjiH', name='Example agreement', status='SIGNED'),), next_cursor=''))

setattr(list_agreements_listed_default, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_updated(value: AgreementVisibility, failure: Failure | None = None) -> Case[AgreementVisibility]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_agreement_visibility_updated, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_not_found(value: AgreementVisibility, failure: Failure | None = None) -> Case[AgreementVisibility]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_agreement_visibility_not_found, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_provider_rejected(value: AgreementVisibility, failure: Failure | None = None) -> Case[AgreementVisibility]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_agreement_visibility_provider_rejected, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_invalid_response(value: AgreementVisibility, failure: Failure | None = None) -> Case[AgreementVisibility]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_agreement_visibility_invalid_response, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_defect(value: AgreementVisibility, failure: Failure | None = None) -> Case[AgreementVisibility]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_agreement_visibility_defect, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_retry(failure: Failure, after_seconds: float = 0) -> Case[AgreementVisibility]:
    return Case.retry(failure, after_seconds)

setattr(update_agreement_visibility_retry, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

def update_agreement_visibility_updated_default() -> Case[AgreementVisibility]:
    return Case.branch_result(UPDATED, AgreementVisibility(agreement_id='3AAABLblqZNOTREALAGREEMENTID5_BjiH', visibility='SHOW'))

setattr(update_agreement_visibility_updated_default, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")


class Mock:

    def __init__(self, connection_name: str = "adobe-acrobat-sign") -> None:
        self.cancel_agreement_script: Mutation[CancelAgreementInput, CancelledAgreement] = Mutation(CANCEL_AGREEMENT_DEFINITION)
        self.cancel_agreement_script.default(cancel_agreement_cancelled_default())
        self.create_agreement_reminder_script: Mutation[CreateAgreementReminderInput, CreatedAgreementReminder] = Mutation(CREATE_AGREEMENT_REMINDER_DEFINITION)
        self.create_agreement_reminder_script.default(create_agreement_reminder_created_default())
        self.get_agreement_script: Query[GetAgreementInput, AgreementStatus] = Query(GET_AGREEMENT_DEFINITION)
        self.get_agreement_script.default(get_agreement_found_default())
        self.list_agreements_script: Query[ListAgreementsInput, AgreementPage] = Query(LIST_AGREEMENTS_DEFINITION)
        self.list_agreements_script.default(list_agreements_listed_default())
        self.update_agreement_visibility_script: Mutation[UpdateAgreementVisibilityInput, AgreementVisibility] = Mutation(UPDATE_AGREEMENT_VISIBILITY_DEFINITION)
        self.update_agreement_visibility_script.default(update_agreement_visibility_updated_default())
        self._connection = new_connection_with_operations(
            cancel_agreement=self.cancel_agreement_script,
            create_agreement_reminder=self.create_agreement_reminder_script,
            get_agreement=self.get_agreement_script,
            list_agreements=self.list_agreements_script,
            update_agreement_visibility=self.update_agreement_visibility_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.adobe_acrobat_sign.adobe_acrobat_signmock")

__all__ = [
    "Mock",
    "cancel_agreement_cancelled",
    "cancel_agreement_not_found",
    "cancel_agreement_provider_rejected",
    "cancel_agreement_invalid_response",
    "cancel_agreement_defect",
    "cancel_agreement_retry",
    "cancel_agreement_cancelled_default",
    "create_agreement_reminder_created",
    "create_agreement_reminder_provider_rejected",
    "create_agreement_reminder_uncertain",
    "create_agreement_reminder_defect",
    "create_agreement_reminder_retry",
    "create_agreement_reminder_created_default",
    "get_agreement_found",
    "get_agreement_not_found",
    "get_agreement_provider_rejected",
    "get_agreement_invalid_response",
    "get_agreement_defect",
    "get_agreement_retry",
    "get_agreement_found_default",
    "list_agreements_listed",
    "list_agreements_provider_rejected",
    "list_agreements_invalid_response",
    "list_agreements_defect",
    "list_agreements_retry",
    "list_agreements_listed_default",
    "update_agreement_visibility_updated",
    "update_agreement_visibility_not_found",
    "update_agreement_visibility_provider_rejected",
    "update_agreement_visibility_invalid_response",
    "update_agreement_visibility_defect",
    "update_agreement_visibility_retry",
    "update_agreement_visibility_updated_default",
]
