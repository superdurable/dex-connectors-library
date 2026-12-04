# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CollectorMetadata, CollectorsPage, CreateCollectorInput, CreateSurveyInput, DeleteCollectorInput, DeleteCollectorOutput, DeleteResponseInput, DeleteResponseOutput, DeleteSurveyInput, DeleteSurveyOutput, GetCollectorInput, GetResponseInput, GetSurveyInput, ListCollectorsInput, ListResponsesInput, ListSurveysInput, ResponseIDsPage, ResponseMetadata, SurveyMetadata, SurveysPage, UpdateCollectorInput, UpdateSurveyInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_COLLECTOR_DEFINITION, CREATE_SURVEY_DEFINITION, DEFECT, DELETED, DELETE_COLLECTOR_DEFINITION, DELETE_RESPONSE_DEFINITION, DELETE_SURVEY_DEFINITION, FOUND, GET_COLLECTOR_DEFINITION, GET_RESPONSE_DEFINITION, GET_SURVEY_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COLLECTORS_DEFINITION, LIST_RESPONSES_DEFINITION, LIST_SURVEYS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_COLLECTOR_DEFINITION, UPDATE_SURVEY_DEFINITION

def list_surveys_listed(value: SurveysPage, failure: Failure | None = None) -> Case[SurveysPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_surveys_listed, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_surveys_provider_rejected(value: SurveysPage, failure: Failure | None = None) -> Case[SurveysPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_surveys_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_surveys_invalid_response(value: SurveysPage, failure: Failure | None = None) -> Case[SurveysPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_surveys_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_surveys_defect(value: SurveysPage, failure: Failure | None = None) -> Case[SurveysPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_surveys_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_surveys_retry(failure: Failure, after_seconds: float = 0) -> Case[SurveysPage]:
    return Case.retry(failure, after_seconds)

setattr(list_surveys_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_surveys_listed_default() -> Case[SurveysPage]:
    return Case.branch_result(LISTED, SurveysPage(surveys=(SurveyMetadata(id='123456789', title='Customer feedback'),), page=1, per_page=50, total=1))

setattr(list_surveys_listed_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_found(value: ResponseMetadata, failure: Failure | None = None) -> Case[ResponseMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_response_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_not_found(value: ResponseMetadata, failure: Failure | None = None) -> Case[ResponseMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_response_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_provider_rejected(value: ResponseMetadata, failure: Failure | None = None) -> Case[ResponseMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_response_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_invalid_response(value: ResponseMetadata, failure: Failure | None = None) -> Case[ResponseMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_response_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_defect(value: ResponseMetadata, failure: Failure | None = None) -> Case[ResponseMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_response_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_retry(failure: Failure, after_seconds: float = 0) -> Case[ResponseMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_response_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_response_found_default() -> Case[ResponseMetadata]:
    return Case.branch_result(FOUND, ResponseMetadata(id='987654321', survey_id='123456789', status='completed', created_at='2026-11-07T10:00:00+00:00', modified_at='2026-11-07T10:01:00+00:00'))

setattr(get_response_found_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_found(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_survey_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_not_found(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_survey_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_provider_rejected(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_survey_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_invalid_response(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_survey_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_defect(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_survey_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_retry(failure: Failure, after_seconds: float = 0) -> Case[SurveyMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_survey_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_survey_found_default() -> Case[SurveyMetadata]:
    return Case.branch_result(FOUND, SurveyMetadata(id='123456789', title='Customer feedback'))

setattr(get_survey_found_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_survey_created(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_survey_created, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_survey_provider_rejected(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_survey_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_survey_defect(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_survey_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_survey_uncertain(value: SurveyMetadata, failure: Failure) -> Case[SurveyMetadata]:
    return Case.uncertain(value, failure)

setattr(create_survey_uncertain, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_survey_retry(failure: Failure, after_seconds: float = 0) -> Case[SurveyMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_survey_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_survey_created_default() -> Case[SurveyMetadata]:
    return Case.branch_result(CREATED, SurveyMetadata(id='123456789', title='Customer feedback'))

setattr(create_survey_created_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_updated(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_survey_updated, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_not_found(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_survey_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_provider_rejected(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_survey_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_invalid_response(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_survey_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_defect(value: SurveyMetadata, failure: Failure | None = None) -> Case[SurveyMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_survey_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_retry(failure: Failure, after_seconds: float = 0) -> Case[SurveyMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_survey_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_survey_updated_default() -> Case[SurveyMetadata]:
    return Case.branch_result(UPDATED, SurveyMetadata(id='123456789', title='Customer feedback'))

setattr(update_survey_updated_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_survey_deleted(value: DeleteSurveyOutput, failure: Failure | None = None) -> Case[DeleteSurveyOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_survey_deleted, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_survey_provider_rejected(value: DeleteSurveyOutput, failure: Failure | None = None) -> Case[DeleteSurveyOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_survey_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_survey_defect(value: DeleteSurveyOutput, failure: Failure | None = None) -> Case[DeleteSurveyOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_survey_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_survey_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteSurveyOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_survey_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_survey_deleted_default() -> Case[DeleteSurveyOutput]:
    return Case.branch_result(DELETED, DeleteSurveyOutput(id='123456789'))

setattr(delete_survey_deleted_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_listed(value: CollectorsPage, failure: Failure | None = None) -> Case[CollectorsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_collectors_listed, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_not_found(value: CollectorsPage, failure: Failure | None = None) -> Case[CollectorsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_collectors_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_provider_rejected(value: CollectorsPage, failure: Failure | None = None) -> Case[CollectorsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_collectors_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_invalid_response(value: CollectorsPage, failure: Failure | None = None) -> Case[CollectorsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_collectors_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_defect(value: CollectorsPage, failure: Failure | None = None) -> Case[CollectorsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_collectors_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectorsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_collectors_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_collectors_listed_default() -> Case[CollectorsPage]:
    return Case.branch_result(LISTED, CollectorsPage(collectors=(CollectorMetadata(id='2345', name='Customer link'),), page=1, per_page=50, total=1))

setattr(list_collectors_listed_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_found(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_collector_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_not_found(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_collector_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_provider_rejected(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_collector_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_invalid_response(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_collector_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_defect(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_collector_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectorMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_collector_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def get_collector_found_default() -> Case[CollectorMetadata]:
    return Case.branch_result(FOUND, CollectorMetadata(id='2345', survey_id='123456789', type='weblink', name='Customer link', url='https://www.surveymonkey.com/r/example'))

setattr(get_collector_found_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_collector_created(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_collector_created, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_collector_provider_rejected(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_collector_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_collector_defect(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_collector_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_collector_uncertain(value: CollectorMetadata, failure: Failure) -> Case[CollectorMetadata]:
    return Case.uncertain(value, failure)

setattr(create_collector_uncertain, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_collector_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectorMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_collector_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def create_collector_created_default() -> Case[CollectorMetadata]:
    return Case.branch_result(CREATED, CollectorMetadata(id='2345', survey_id='123456789', type='weblink', name='Customer link', url='https://www.surveymonkey.com/r/example'))

setattr(create_collector_created_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_updated(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_collector_updated, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_not_found(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_collector_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_provider_rejected(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_collector_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_invalid_response(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_collector_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_defect(value: CollectorMetadata, failure: Failure | None = None) -> Case[CollectorMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_collector_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_retry(failure: Failure, after_seconds: float = 0) -> Case[CollectorMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_collector_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def update_collector_updated_default() -> Case[CollectorMetadata]:
    return Case.branch_result(UPDATED, CollectorMetadata(id='2345', survey_id='123456789', type='weblink', name='Customer link', url='https://www.surveymonkey.com/r/example'))

setattr(update_collector_updated_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_collector_deleted(value: DeleteCollectorOutput, failure: Failure | None = None) -> Case[DeleteCollectorOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_collector_deleted, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_collector_provider_rejected(value: DeleteCollectorOutput, failure: Failure | None = None) -> Case[DeleteCollectorOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_collector_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_collector_defect(value: DeleteCollectorOutput, failure: Failure | None = None) -> Case[DeleteCollectorOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_collector_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_collector_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteCollectorOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_collector_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_collector_deleted_default() -> Case[DeleteCollectorOutput]:
    return Case.branch_result(DELETED, DeleteCollectorOutput(id='2345'))

setattr(delete_collector_deleted_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_listed(value: ResponseIDsPage, failure: Failure | None = None) -> Case[ResponseIDsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_responses_listed, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_not_found(value: ResponseIDsPage, failure: Failure | None = None) -> Case[ResponseIDsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_responses_not_found, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_provider_rejected(value: ResponseIDsPage, failure: Failure | None = None) -> Case[ResponseIDsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_responses_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_invalid_response(value: ResponseIDsPage, failure: Failure | None = None) -> Case[ResponseIDsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_responses_invalid_response, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_defect(value: ResponseIDsPage, failure: Failure | None = None) -> Case[ResponseIDsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_responses_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_retry(failure: Failure, after_seconds: float = 0) -> Case[ResponseIDsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_responses_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def list_responses_listed_default() -> Case[ResponseIDsPage]:
    return Case.branch_result(LISTED, ResponseIDsPage(response_ids=('987654321',), page=1, per_page=50, total=1))

setattr(list_responses_listed_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_response_deleted(value: DeleteResponseOutput, failure: Failure | None = None) -> Case[DeleteResponseOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_response_deleted, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_response_provider_rejected(value: DeleteResponseOutput, failure: Failure | None = None) -> Case[DeleteResponseOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_response_provider_rejected, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_response_defect(value: DeleteResponseOutput, failure: Failure | None = None) -> Case[DeleteResponseOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_response_defect, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_response_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteResponseOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_response_retry, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

def delete_response_deleted_default() -> Case[DeleteResponseOutput]:
    return Case.branch_result(DELETED, DeleteResponseOutput(id='987654321'))

setattr(delete_response_deleted_default, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")


class Mock:

    def __init__(self, connection_name: str = "surveymonkey") -> None:
        self.list_surveys_script: Query[ListSurveysInput, SurveysPage] = Query(LIST_SURVEYS_DEFINITION)
        self.list_surveys_script.default(list_surveys_listed_default())
        self.get_response_script: Query[GetResponseInput, ResponseMetadata] = Query(GET_RESPONSE_DEFINITION)
        self.get_response_script.default(get_response_found_default())
        self.get_survey_script: Query[GetSurveyInput, SurveyMetadata] = Query(GET_SURVEY_DEFINITION)
        self.get_survey_script.default(get_survey_found_default())
        self.create_survey_script: Mutation[CreateSurveyInput, SurveyMetadata] = Mutation(CREATE_SURVEY_DEFINITION)
        self.create_survey_script.default(create_survey_created_default())
        self.update_survey_script: Mutation[UpdateSurveyInput, SurveyMetadata] = Mutation(UPDATE_SURVEY_DEFINITION)
        self.update_survey_script.default(update_survey_updated_default())
        self.delete_survey_script: Mutation[DeleteSurveyInput, DeleteSurveyOutput] = Mutation(DELETE_SURVEY_DEFINITION)
        self.delete_survey_script.default(delete_survey_deleted_default())
        self.list_collectors_script: Query[ListCollectorsInput, CollectorsPage] = Query(LIST_COLLECTORS_DEFINITION)
        self.list_collectors_script.default(list_collectors_listed_default())
        self.get_collector_script: Query[GetCollectorInput, CollectorMetadata] = Query(GET_COLLECTOR_DEFINITION)
        self.get_collector_script.default(get_collector_found_default())
        self.create_collector_script: Mutation[CreateCollectorInput, CollectorMetadata] = Mutation(CREATE_COLLECTOR_DEFINITION)
        self.create_collector_script.default(create_collector_created_default())
        self.update_collector_script: Mutation[UpdateCollectorInput, CollectorMetadata] = Mutation(UPDATE_COLLECTOR_DEFINITION)
        self.update_collector_script.default(update_collector_updated_default())
        self.delete_collector_script: Mutation[DeleteCollectorInput, DeleteCollectorOutput] = Mutation(DELETE_COLLECTOR_DEFINITION)
        self.delete_collector_script.default(delete_collector_deleted_default())
        self.list_responses_script: Query[ListResponsesInput, ResponseIDsPage] = Query(LIST_RESPONSES_DEFINITION)
        self.list_responses_script.default(list_responses_listed_default())
        self.delete_response_script: Mutation[DeleteResponseInput, DeleteResponseOutput] = Mutation(DELETE_RESPONSE_DEFINITION)
        self.delete_response_script.default(delete_response_deleted_default())
        self._connection = new_connection_with_operations(
            list_surveys=self.list_surveys_script,
            get_response=self.get_response_script,
            get_survey=self.get_survey_script,
            create_survey=self.create_survey_script,
            update_survey=self.update_survey_script,
            delete_survey=self.delete_survey_script,
            list_collectors=self.list_collectors_script,
            get_collector=self.get_collector_script,
            create_collector=self.create_collector_script,
            update_collector=self.update_collector_script,
            delete_collector=self.delete_collector_script,
            list_responses=self.list_responses_script,
            delete_response=self.delete_response_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.surveymonkey.surveymonkeymock")

__all__ = [
    "Mock",
    "list_surveys_listed",
    "list_surveys_provider_rejected",
    "list_surveys_invalid_response",
    "list_surveys_defect",
    "list_surveys_retry",
    "list_surveys_listed_default",
    "get_response_found",
    "get_response_not_found",
    "get_response_provider_rejected",
    "get_response_invalid_response",
    "get_response_defect",
    "get_response_retry",
    "get_response_found_default",
    "get_survey_found",
    "get_survey_not_found",
    "get_survey_provider_rejected",
    "get_survey_invalid_response",
    "get_survey_defect",
    "get_survey_retry",
    "get_survey_found_default",
    "create_survey_created",
    "create_survey_provider_rejected",
    "create_survey_defect",
    "create_survey_uncertain",
    "create_survey_retry",
    "create_survey_created_default",
    "update_survey_updated",
    "update_survey_not_found",
    "update_survey_provider_rejected",
    "update_survey_invalid_response",
    "update_survey_defect",
    "update_survey_retry",
    "update_survey_updated_default",
    "delete_survey_deleted",
    "delete_survey_provider_rejected",
    "delete_survey_defect",
    "delete_survey_retry",
    "delete_survey_deleted_default",
    "list_collectors_listed",
    "list_collectors_not_found",
    "list_collectors_provider_rejected",
    "list_collectors_invalid_response",
    "list_collectors_defect",
    "list_collectors_retry",
    "list_collectors_listed_default",
    "get_collector_found",
    "get_collector_not_found",
    "get_collector_provider_rejected",
    "get_collector_invalid_response",
    "get_collector_defect",
    "get_collector_retry",
    "get_collector_found_default",
    "create_collector_created",
    "create_collector_provider_rejected",
    "create_collector_defect",
    "create_collector_uncertain",
    "create_collector_retry",
    "create_collector_created_default",
    "update_collector_updated",
    "update_collector_not_found",
    "update_collector_provider_rejected",
    "update_collector_invalid_response",
    "update_collector_defect",
    "update_collector_retry",
    "update_collector_updated_default",
    "delete_collector_deleted",
    "delete_collector_provider_rejected",
    "delete_collector_defect",
    "delete_collector_retry",
    "delete_collector_deleted_default",
    "list_responses_listed",
    "list_responses_not_found",
    "list_responses_provider_rejected",
    "list_responses_invalid_response",
    "list_responses_defect",
    "list_responses_retry",
    "list_responses_listed_default",
    "delete_response_deleted",
    "delete_response_provider_rejected",
    "delete_response_defect",
    "delete_response_retry",
    "delete_response_deleted_default",
]
