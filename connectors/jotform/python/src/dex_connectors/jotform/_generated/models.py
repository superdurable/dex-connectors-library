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


# ListFormsInput selects a zero-based page of at most 100 forms.
@dataclass(frozen=True, slots=True)
class ListFormsInput:
    # Offset is the zero-based form offset; zero starts the first page.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum form count; zero defaults to 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListFormsInput, '__module__', 'dex_connectors.jotform.models')


# FormMetadata contains public form identity and status without questions or answers.
@dataclass(frozen=True, slots=True)
class FormMetadata:
    # ID is the provider form ID.
    id: str = ''
    # Title is the form's untrusted display title.
    title: str = ''
    # Status is the provider form status.
    status: str = ''


setattr(FormMetadata, '__module__', 'dex_connectors.jotform.models')


# FormsPage is one offset-based Jotform form page.
@dataclass(frozen=True, slots=True)
class FormsPage:
    # Forms contains the selected page.
    forms: tuple[FormMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'forms', _replace_nil_slices(self.forms, 1))


FormsPage.__annotations__['forms'] = tuple[FormMetadata, ...] | None
FormsPage.__dataclass_fields__['forms'].type = tuple[FormMetadata, ...] | None
setattr(FormsPage, '__module__', 'dex_connectors.jotform.models')


# GetSubmissionInput selects one numeric Jotform submission ID.
@dataclass(frozen=True, slots=True)
class GetSubmissionInput:
    # SubmissionID is the numeric ID from Jotform's submission URL or API.
    submission_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'submissionId'})


setattr(GetSubmissionInput, '__module__', 'dex_connectors.jotform.models')


# SubmissionMetadata omits answers, which may contain secrets or personal data.
@dataclass(frozen=True, slots=True)
class SubmissionMetadata:
    # ID is the stable submission ID.
    id: str = ''
    # FormID identifies the owning form.
    form_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'formId'})
    # Status is the provider submission status.
    status: str = ''
    # CreatedAt is Jotform's raw creation timestamp.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})


setattr(SubmissionMetadata, '__module__', 'dex_connectors.jotform.models')


# GetFormInput selects one numeric Jotform form ID.
@dataclass(frozen=True, slots=True)
class GetFormInput:
    # FormID is the numeric ID in the form URL or API.
    form_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'formId'})


setattr(GetFormInput, '__module__', 'dex_connectors.jotform.models')


# ListFormSubmissionsInput selects a bounded submission page for one form.
@dataclass(frozen=True, slots=True)
class ListFormSubmissionsInput:
    # FormID is the numeric ID in the form URL or API.
    form_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'formId'})
    # Offset is the zero-based submission offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum submission count; zero defaults to 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListFormSubmissionsInput, '__module__', 'dex_connectors.jotform.models')


# SubmissionsPage contains one page of submission metadata without answers.
@dataclass(frozen=True, slots=True)
class SubmissionsPage:
    # Submissions contains metadata for the selected page.
    submissions: tuple[SubmissionMetadata, ...] = ()
    # Offset is the requested zero-based offset.
    offset: int = 0
    # Limit is the requested maximum count.
    limit: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'submissions', _replace_nil_slices(self.submissions, 1))


SubmissionsPage.__annotations__['submissions'] = tuple[SubmissionMetadata, ...] | None
SubmissionsPage.__dataclass_fields__['submissions'].type = tuple[SubmissionMetadata, ...] | None
setattr(SubmissionsPage, '__module__', 'dex_connectors.jotform.models')


# CreateFormInput supplies a non-secret title for a simple text-response form.
@dataclass(frozen=True, slots=True)
class CreateFormInput:
    # Title is the non-empty display title of the new form.
    title: str = ''


setattr(CreateFormInput, '__module__', 'dex_connectors.jotform.models')


# WriteResult records an accepted Jotform write without submission answers.
@dataclass(frozen=True, slots=True)
class WriteResult:
    # ID is the provider ID of the affected form or submission.
    id: str = ''
    # Accepted is true when Jotform accepted the write.
    accepted: bool = False


setattr(WriteResult, '__module__', 'dex_connectors.jotform.models')


# UpdateFormTitleInput selects a form and a non-secret display title.
@dataclass(frozen=True, slots=True)
class UpdateFormTitleInput:
    # FormID is the numeric form ID.
    form_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'formId'})
    # Title is the new non-empty form title.
    title: str = ''


setattr(UpdateFormTitleInput, '__module__', 'dex_connectors.jotform.models')


# CreateSubmissionInput supplies non-secret answers to one form.
@dataclass(frozen=True, slots=True)
class CreateSubmissionInput:
    # FormID is the numeric ID of the target form.
    form_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'formId'})
    # Answers maps numeric question IDs to non-secret answer text.
    answers: dict[str, str] | None = None


setattr(CreateSubmissionInput, '__module__', 'dex_connectors.jotform.models')


# UpdateSubmissionInput selects a submission and non-secret answers to set.
@dataclass(frozen=True, slots=True)
class UpdateSubmissionInput:
    # SubmissionID is the numeric submission ID.
    submission_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'submissionId'})
    # Answers maps numeric question IDs to non-secret answer text.
    answers: dict[str, str] | None = None


setattr(UpdateSubmissionInput, '__module__', 'dex_connectors.jotform.models')
