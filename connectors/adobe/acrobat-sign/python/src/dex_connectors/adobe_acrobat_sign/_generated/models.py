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


# CancelAgreementInput selects one agreement to cancel.
@dataclass(frozen=True, slots=True)
class CancelAgreementInput:
    # AgreementID is the non-secret identifier returned by Acrobat Sign.
    agreement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'agreementId'})


setattr(CancelAgreementInput, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# CancelledAgreement confirms the agreement reached the cancelled state.
@dataclass(frozen=True, slots=True)
class CancelledAgreement:
    # AgreementID identifies the cancelled agreement.
    agreement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'agreementId'})
    # Status is CANCELLED.
    status: str = ''


setattr(CancelledAgreement, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# CreateAgreementReminderInput selects participants in one agreement.
@dataclass(frozen=True, slots=True)
class CreateAgreementReminderInput:
    # AgreementID is the non-secret agreement identifier.
    agreement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'agreementId'})
    # RecipientParticipantIDs lists one or more participant IDs from Acrobat Sign.
    recipient_participant_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'recipientParticipantIds'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'recipient_participant_ids', _replace_nil_slices(self.recipient_participant_ids, 1))


CreateAgreementReminderInput.__annotations__['recipient_participant_ids'] = tuple[str, ...] | None
CreateAgreementReminderInput.__dataclass_fields__['recipient_participant_ids'].type = tuple[str, ...] | None
setattr(CreateAgreementReminderInput, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# CreatedAgreementReminder contains only the new reminder ID.
@dataclass(frozen=True, slots=True)
class CreatedAgreementReminder:
    # ReminderID is the provider-assigned reminder identifier.
    reminder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'reminderId'})


setattr(CreatedAgreementReminder, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# GetAgreementInput selects an agreement by its non-secret ID.
@dataclass(frozen=True, slots=True)
class GetAgreementInput:
    # AgreementID is the ID returned when Acrobat Sign creates the agreement.
    agreement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'agreementId'})


setattr(GetAgreementInput, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# AgreementStatus excludes participants and document contents.
@dataclass(frozen=True, slots=True)
class AgreementStatus:
    # ID is the Acrobat Sign agreement ID.
    id: str = ''
    # Name is the agreement title.
    name: str = ''
    # Status is an Acrobat Sign agreement state such as SIGNED.
    status: str = ''


setattr(AgreementStatus, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# ListAgreementsInput selects one cursor page from the caller's agreement list.
@dataclass(frozen=True, slots=True)
class ListAgreementsInput:
    # Cursor is the opaque nextCursor from a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is the requested item count; zero lets Acrobat Sign select its default.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListAgreementsInput, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# AgreementPage contains only agreement identity, name, state, and pagination.
@dataclass(frozen=True, slots=True)
class AgreementPage:
    # Agreements contains the returned agreement summaries.
    agreements: tuple[AgreementStatus, ...] = ()
    # NextCursor selects the next page; blank means there is no next page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'agreements', _replace_nil_slices(self.agreements, 1))


AgreementPage.__annotations__['agreements'] = tuple[AgreementStatus, ...] | None
AgreementPage.__dataclass_fields__['agreements'].type = tuple[AgreementStatus, ...] | None
setattr(AgreementPage, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# UpdateAgreementVisibilityInput selects one agreement and an absolute SHOW or HIDE setting.
@dataclass(frozen=True, slots=True)
class UpdateAgreementVisibilityInput:
    # AgreementID is the non-secret ID from an agreement list or creation response.
    agreement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'agreementId'})
    # Visibility is SHOW or HIDE in the current caller's agreement list.
    visibility: str = ''


setattr(UpdateAgreementVisibilityInput, '__module__', 'dex_connectors.adobe_acrobat_sign.models')


# AgreementVisibility confirms the requested list visibility without document content.
@dataclass(frozen=True, slots=True)
class AgreementVisibility:
    # AgreementID is the agreement whose visibility was set.
    agreement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'agreementId'})
    # Visibility is the requested SHOW or HIDE value.
    visibility: str = ''


setattr(AgreementVisibility, '__module__', 'dex_connectors.adobe_acrobat_sign.models')
