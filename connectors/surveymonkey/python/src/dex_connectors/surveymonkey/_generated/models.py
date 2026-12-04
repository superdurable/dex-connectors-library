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


# ListSurveysInput selects a one-based page of at most 100 surveys.
@dataclass(frozen=True, slots=True)
class ListSurveysInput:
    # Page is one-based; zero defaults to the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the maximum survey count; zero defaults to 50.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListSurveysInput, '__module__', 'dex_connectors.surveymonkey.models')


# SurveyMetadata contains survey identity without questions or answers.
@dataclass(frozen=True, slots=True)
class SurveyMetadata:
    # ID is the provider survey ID.
    id: str = ''
    # Title is the untrusted survey display title.
    title: str = ''


setattr(SurveyMetadata, '__module__', 'dex_connectors.surveymonkey.models')


# SurveysPage is one page of survey metadata.
@dataclass(frozen=True, slots=True)
class SurveysPage:
    # Surveys contains the selected page.
    surveys: tuple[SurveyMetadata, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the provider page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # Total is the provider total survey count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'surveys', _replace_nil_slices(self.surveys, 1))


SurveysPage.__annotations__['surveys'] = tuple[SurveyMetadata, ...] | None
SurveysPage.__dataclass_fields__['surveys'].type = tuple[SurveyMetadata, ...] | None
setattr(SurveysPage, '__module__', 'dex_connectors.surveymonkey.models')


# GetResponseInput selects one response within one survey.
@dataclass(frozen=True, slots=True)
class GetResponseInput:
    # SurveyID is the numeric survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})
    # ResponseID is the numeric response ID.
    response_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'responseId'})


setattr(GetResponseInput, '__module__', 'dex_connectors.surveymonkey.models')


# ResponseMetadata omits answers and respondent personal data.
@dataclass(frozen=True, slots=True)
class ResponseMetadata:
    # ID is the stable response ID.
    id: str = ''
    # SurveyID identifies the owning survey.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})
    # Status is the provider response status.
    status: str = ''
    # CreatedAt is the provider creation timestamp.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # ModifiedAt is the provider modification timestamp.
    modified_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'modifiedAt'})


setattr(ResponseMetadata, '__module__', 'dex_connectors.surveymonkey.models')


# GetSurveyInput identifies a survey to read.
@dataclass(frozen=True, slots=True)
class GetSurveyInput:
    # SurveyID is the numeric SurveyMonkey survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})


setattr(GetSurveyInput, '__module__', 'dex_connectors.surveymonkey.models')


# CreateSurveyInput names an empty survey to create.
@dataclass(frozen=True, slots=True)
class CreateSurveyInput:
    # Title is the nonempty survey title; it is not a unique identity.
    title: str = ''


setattr(CreateSurveyInput, '__module__', 'dex_connectors.surveymonkey.models')


# UpdateSurveyInput replaces the title of an existing survey.
@dataclass(frozen=True, slots=True)
class UpdateSurveyInput:
    # SurveyID is the numeric SurveyMonkey survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})
    # Title is the replacement title.
    title: str = ''


setattr(UpdateSurveyInput, '__module__', 'dex_connectors.surveymonkey.models')


# DeleteSurveyInput identifies a survey to delete.
@dataclass(frozen=True, slots=True)
class DeleteSurveyInput:
    # SurveyID is the numeric SurveyMonkey survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})


setattr(DeleteSurveyInput, '__module__', 'dex_connectors.surveymonkey.models')


# DeleteSurveyOutput identifies the deleted or already absent survey.
@dataclass(frozen=True, slots=True)
class DeleteSurveyOutput:
    # ID is the requested survey ID.
    id: str = ''


setattr(DeleteSurveyOutput, '__module__', 'dex_connectors.surveymonkey.models')


# ListCollectorsInput selects one collector page for a survey.
@dataclass(frozen=True, slots=True)
class ListCollectorsInput:
    # SurveyID is the numeric survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})
    # Page is one-based; zero defaults to page one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is from 1 through 100; zero defaults to 50.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListCollectorsInput, '__module__', 'dex_connectors.surveymonkey.models')


# CollectorMetadata contains safe collector identity and display fields.
@dataclass(frozen=True, slots=True)
class CollectorMetadata:
    # ID is the provider collector ID.
    id: str = ''
    # SurveyID identifies the owning survey when supplied by the provider.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId', 'dex_json_omit_default': True})
    # Type is the provider collector type.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Name is the collector display name.
    name: str = ''
    # URL is the public survey link for a weblink collector.
    url: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CollectorMetadata, '__module__', 'dex_connectors.surveymonkey.models')


# CollectorsPage is one page of collector identities and names.
@dataclass(frozen=True, slots=True)
class CollectorsPage:
    # Collectors contains the selected page without passwords or recipient data.
    collectors: tuple[CollectorMetadata, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the provider page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # Total is the provider total count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'collectors', _replace_nil_slices(self.collectors, 1))


CollectorsPage.__annotations__['collectors'] = tuple[CollectorMetadata, ...] | None
CollectorsPage.__dataclass_fields__['collectors'].type = tuple[CollectorMetadata, ...] | None
setattr(CollectorsPage, '__module__', 'dex_connectors.surveymonkey.models')


# GetCollectorInput identifies a collector to read.
@dataclass(frozen=True, slots=True)
class GetCollectorInput:
    # CollectorID is the numeric collector ID.
    collector_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectorId'})


setattr(GetCollectorInput, '__module__', 'dex_connectors.surveymonkey.models')


# CreateCollectorInput creates one weblink collector.
@dataclass(frozen=True, slots=True)
class CreateCollectorInput:
    # SurveyID is the numeric owning survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})
    # Name is the nonempty collector display name; it is not a unique identity.
    name: str = ''


setattr(CreateCollectorInput, '__module__', 'dex_connectors.surveymonkey.models')


# UpdateCollectorInput replaces a collector name.
@dataclass(frozen=True, slots=True)
class UpdateCollectorInput:
    # CollectorID is the numeric collector ID.
    collector_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectorId'})
    # Name is the nonempty replacement name.
    name: str = ''


setattr(UpdateCollectorInput, '__module__', 'dex_connectors.surveymonkey.models')


# DeleteCollectorInput identifies a collector to delete.
@dataclass(frozen=True, slots=True)
class DeleteCollectorInput:
    # CollectorID is the numeric collector ID.
    collector_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectorId'})


setattr(DeleteCollectorInput, '__module__', 'dex_connectors.surveymonkey.models')


# DeleteCollectorOutput identifies the deleted or already absent collector.
@dataclass(frozen=True, slots=True)
class DeleteCollectorOutput:
    # ID is the requested collector ID.
    id: str = ''


setattr(DeleteCollectorOutput, '__module__', 'dex_connectors.surveymonkey.models')


# ListResponsesInput selects a bounded page of response IDs for one survey.
@dataclass(frozen=True, slots=True)
class ListResponsesInput:
    # SurveyID is the numeric survey ID.
    survey_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'surveyId'})
    # Page is one-based; zero defaults to the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is from 1 through 100; zero defaults to 50.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListResponsesInput, '__module__', 'dex_connectors.surveymonkey.models')


# ResponseIDsPage holds IDs and pagination without respondent data or answers.
@dataclass(frozen=True, slots=True)
class ResponseIDsPage:
    # ResponseIDs are provider response IDs.
    response_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'responseIds'})
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the provider page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})
    # Total is the provider total response count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'response_ids', _replace_nil_slices(self.response_ids, 1))


ResponseIDsPage.__annotations__['response_ids'] = tuple[str, ...] | None
ResponseIDsPage.__dataclass_fields__['response_ids'].type = tuple[str, ...] | None
setattr(ResponseIDsPage, '__module__', 'dex_connectors.surveymonkey.models')


# DeleteResponseInput identifies a response through its collector.
@dataclass(frozen=True, slots=True)
class DeleteResponseInput:
    # CollectorID is the numeric collector ID.
    collector_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'collectorId'})
    # ResponseID is the numeric response ID.
    response_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'responseId'})


setattr(DeleteResponseInput, '__module__', 'dex_connectors.surveymonkey.models')


# DeleteResponseOutput identifies the deleted or already absent response.
@dataclass(frozen=True, slots=True)
class DeleteResponseOutput:
    # ID is the requested response ID.
    id: str = ''


setattr(DeleteResponseOutput, '__module__', 'dex_connectors.surveymonkey.models')
