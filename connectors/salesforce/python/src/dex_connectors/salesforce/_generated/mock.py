# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateRecordInput, CreateRecordOutput, DeleteRecordInput, DeleteRecordOutput, GetRecordInput, ProviderError, QueryRecordsInput, QueryRecordsOutput, Record, RecordModifiedEvent, RecordModifiedTriggerConfiguration, SOQLValue, UpdateRecordInput, UpdateRecordOutput, UpsertRecordByExternalIDInput, UpsertRecordByExternalIDOutput
from .definitions import CONNECTOR_ID, CREATED, CREATE_RECORD_DEFINITION, DEFECT, DELETED, DELETE_RECORD_DEFINITION, FOUND, GET_RECORD_DEFINITION, INVALID_RESPONSE, MULTIPLE_MATCHES, NOT_FOUND, PROVIDER_REJECTED, QUERY_RECORDS_DEFINITION, QUERY_REJECTED, RECORD_REJECTED, UNCERTAIN, UPDATED, UPDATE_RECORD_DEFINITION, UPSERTED, UPSERT_RECORD_BY_EXTERNAL_ID_DEFINITION

def query_records_found(value: QueryRecordsOutput, failure: Failure | None = None) -> Case[QueryRecordsOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(query_records_found, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_not_found(value: QueryRecordsOutput, failure: Failure | None = None) -> Case[QueryRecordsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(query_records_not_found, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_query_rejected(value: QueryRecordsOutput, failure: Failure | None = None) -> Case[QueryRecordsOutput]:
    return Case.branch_result(QUERY_REJECTED, value, failure)

setattr(query_records_query_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_provider_rejected(value: QueryRecordsOutput, failure: Failure | None = None) -> Case[QueryRecordsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(query_records_provider_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_invalid_response(value: QueryRecordsOutput, failure: Failure | None = None) -> Case[QueryRecordsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(query_records_invalid_response, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_defect(value: QueryRecordsOutput, failure: Failure | None = None) -> Case[QueryRecordsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(query_records_defect, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_retry(failure: Failure, after_seconds: float = 0) -> Case[QueryRecordsOutput]:
    return Case.retry(failure, after_seconds)

setattr(query_records_retry, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_all_contacts_by_created_date() -> Case[QueryRecordsOutput]:
    return Case.paged(FOUND, (QueryRecordsOutput(records=(Record(type='Contact', id='003RM000001AbcdYAC', fields={'Id': '003RM000001AbcdYAC', 'ERP_Id__c': None}), Record(type='Contact', id='003RM000009ZzzzYAC', fields={'Id': '003RM000009ZzzzYAC', 'ERP_Id__c': 'ERP-OTHER'}), Record(type='Contact', id='003RM0000000003YAA', fields={'Id': '003RM0000000003YAA', 'ERP_Id__c': 'ERP-DUP'}), Record(type='Contact', id='003RM0000000004YAA', fields={'Id': '003RM0000000004YAA', 'ERP_Id__c': 'ERP-DUP'}), Record(type='Contact', id='003RM0000000005YAA', fields={'Id': '003RM0000000005YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000006YAA', fields={'Id': '003RM0000000006YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000007YAA', fields={'Id': '003RM0000000007YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000008YAA', fields={'Id': '003RM0000000008YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000009YAA', fields={'Id': '003RM0000000009YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000010YAA', fields={'Id': '003RM0000000010YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000011YAA', fields={'Id': '003RM0000000011YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000012YAA', fields={'Id': '003RM0000000012YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000013YAA', fields={'Id': '003RM0000000013YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000014YAA', fields={'Id': '003RM0000000014YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000015YAA', fields={'Id': '003RM0000000015YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000016YAA', fields={'Id': '003RM0000000016YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000017YAA', fields={'Id': '003RM0000000017YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000018YAA', fields={'Id': '003RM0000000018YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000019YAA', fields={'Id': '003RM0000000019YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000020YAA', fields={'Id': '003RM0000000020YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000021YAA', fields={'Id': '003RM0000000021YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000022YAA', fields={'Id': '003RM0000000022YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000023YAA', fields={'Id': '003RM0000000023YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000024YAA', fields={'Id': '003RM0000000024YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000025YAA', fields={'Id': '003RM0000000025YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000026YAA', fields={'Id': '003RM0000000026YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000027YAA', fields={'Id': '003RM0000000027YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000028YAA', fields={'Id': '003RM0000000028YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000029YAA', fields={'Id': '003RM0000000029YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000030YAA', fields={'Id': '003RM0000000030YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000031YAA', fields={'Id': '003RM0000000031YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000032YAA', fields={'Id': '003RM0000000032YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000033YAA', fields={'Id': '003RM0000000033YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000034YAA', fields={'Id': '003RM0000000034YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000035YAA', fields={'Id': '003RM0000000035YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000036YAA', fields={'Id': '003RM0000000036YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000037YAA', fields={'Id': '003RM0000000037YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000038YAA', fields={'Id': '003RM0000000038YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000039YAA', fields={'Id': '003RM0000000039YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000040YAA', fields={'Id': '003RM0000000040YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000041YAA', fields={'Id': '003RM0000000041YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000042YAA', fields={'Id': '003RM0000000042YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000043YAA', fields={'Id': '003RM0000000043YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000044YAA', fields={'Id': '003RM0000000044YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000045YAA', fields={'Id': '003RM0000000045YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000046YAA', fields={'Id': '003RM0000000046YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000047YAA', fields={'Id': '003RM0000000047YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000048YAA', fields={'Id': '003RM0000000048YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000049YAA', fields={'Id': '003RM0000000049YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000050YAA', fields={'Id': '003RM0000000050YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000051YAA', fields={'Id': '003RM0000000051YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000052YAA', fields={'Id': '003RM0000000052YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000053YAA', fields={'Id': '003RM0000000053YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000054YAA', fields={'Id': '003RM0000000054YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000055YAA', fields={'Id': '003RM0000000055YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000056YAA', fields={'Id': '003RM0000000056YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000057YAA', fields={'Id': '003RM0000000057YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000058YAA', fields={'Id': '003RM0000000058YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000059YAA', fields={'Id': '003RM0000000059YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000060YAA', fields={'Id': '003RM0000000060YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000061YAA', fields={'Id': '003RM0000000061YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000062YAA', fields={'Id': '003RM0000000062YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000063YAA', fields={'Id': '003RM0000000063YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000064YAA', fields={'Id': '003RM0000000064YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000065YAA', fields={'Id': '003RM0000000065YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000066YAA', fields={'Id': '003RM0000000066YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000067YAA', fields={'Id': '003RM0000000067YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000068YAA', fields={'Id': '003RM0000000068YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000069YAA', fields={'Id': '003RM0000000069YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000070YAA', fields={'Id': '003RM0000000070YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000071YAA', fields={'Id': '003RM0000000071YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000072YAA', fields={'Id': '003RM0000000072YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000073YAA', fields={'Id': '003RM0000000073YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000074YAA', fields={'Id': '003RM0000000074YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000075YAA', fields={'Id': '003RM0000000075YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000076YAA', fields={'Id': '003RM0000000076YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000077YAA', fields={'Id': '003RM0000000077YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000078YAA', fields={'Id': '003RM0000000078YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000079YAA', fields={'Id': '003RM0000000079YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000080YAA', fields={'Id': '003RM0000000080YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000081YAA', fields={'Id': '003RM0000000081YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000082YAA', fields={'Id': '003RM0000000082YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000083YAA', fields={'Id': '003RM0000000083YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000084YAA', fields={'Id': '003RM0000000084YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000085YAA', fields={'Id': '003RM0000000085YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000086YAA', fields={'Id': '003RM0000000086YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000087YAA', fields={'Id': '003RM0000000087YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000088YAA', fields={'Id': '003RM0000000088YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000089YAA', fields={'Id': '003RM0000000089YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000090YAA', fields={'Id': '003RM0000000090YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000091YAA', fields={'Id': '003RM0000000091YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000092YAA', fields={'Id': '003RM0000000092YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000093YAA', fields={'Id': '003RM0000000093YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000094YAA', fields={'Id': '003RM0000000094YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000095YAA', fields={'Id': '003RM0000000095YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000096YAA', fields={'Id': '003RM0000000096YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000097YAA', fields={'Id': '003RM0000000097YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000098YAA', fields={'Id': '003RM0000000098YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000099YAA', fields={'Id': '003RM0000000099YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000100YAA', fields={'Id': '003RM0000000100YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000101YAA', fields={'Id': '003RM0000000101YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000102YAA', fields={'Id': '003RM0000000102YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000103YAA', fields={'Id': '003RM0000000103YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000104YAA', fields={'Id': '003RM0000000104YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000105YAA', fields={'Id': '003RM0000000105YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000106YAA', fields={'Id': '003RM0000000106YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000107YAA', fields={'Id': '003RM0000000107YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000108YAA', fields={'Id': '003RM0000000108YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000109YAA', fields={'Id': '003RM0000000109YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000110YAA', fields={'Id': '003RM0000000110YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000111YAA', fields={'Id': '003RM0000000111YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000112YAA', fields={'Id': '003RM0000000112YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000113YAA', fields={'Id': '003RM0000000113YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000114YAA', fields={'Id': '003RM0000000114YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000115YAA', fields={'Id': '003RM0000000115YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000116YAA', fields={'Id': '003RM0000000116YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000117YAA', fields={'Id': '003RM0000000117YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000118YAA', fields={'Id': '003RM0000000118YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000119YAA', fields={'Id': '003RM0000000119YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000120YAA', fields={'Id': '003RM0000000120YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000121YAA', fields={'Id': '003RM0000000121YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000122YAA', fields={'Id': '003RM0000000122YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000123YAA', fields={'Id': '003RM0000000123YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000124YAA', fields={'Id': '003RM0000000124YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000125YAA', fields={'Id': '003RM0000000125YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000126YAA', fields={'Id': '003RM0000000126YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000127YAA', fields={'Id': '003RM0000000127YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000128YAA', fields={'Id': '003RM0000000128YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000129YAA', fields={'Id': '003RM0000000129YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000130YAA', fields={'Id': '003RM0000000130YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000131YAA', fields={'Id': '003RM0000000131YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000132YAA', fields={'Id': '003RM0000000132YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000133YAA', fields={'Id': '003RM0000000133YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000134YAA', fields={'Id': '003RM0000000134YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000135YAA', fields={'Id': '003RM0000000135YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000136YAA', fields={'Id': '003RM0000000136YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000137YAA', fields={'Id': '003RM0000000137YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000138YAA', fields={'Id': '003RM0000000138YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000139YAA', fields={'Id': '003RM0000000139YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000140YAA', fields={'Id': '003RM0000000140YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000141YAA', fields={'Id': '003RM0000000141YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000142YAA', fields={'Id': '003RM0000000142YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000143YAA', fields={'Id': '003RM0000000143YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000144YAA', fields={'Id': '003RM0000000144YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000145YAA', fields={'Id': '003RM0000000145YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000146YAA', fields={'Id': '003RM0000000146YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000147YAA', fields={'Id': '003RM0000000147YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000148YAA', fields={'Id': '003RM0000000148YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000149YAA', fields={'Id': '003RM0000000149YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000150YAA', fields={'Id': '003RM0000000150YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000151YAA', fields={'Id': '003RM0000000151YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000152YAA', fields={'Id': '003RM0000000152YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000153YAA', fields={'Id': '003RM0000000153YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000154YAA', fields={'Id': '003RM0000000154YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000155YAA', fields={'Id': '003RM0000000155YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000156YAA', fields={'Id': '003RM0000000156YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000157YAA', fields={'Id': '003RM0000000157YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000158YAA', fields={'Id': '003RM0000000158YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000159YAA', fields={'Id': '003RM0000000159YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000160YAA', fields={'Id': '003RM0000000160YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000161YAA', fields={'Id': '003RM0000000161YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000162YAA', fields={'Id': '003RM0000000162YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000163YAA', fields={'Id': '003RM0000000163YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000164YAA', fields={'Id': '003RM0000000164YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000165YAA', fields={'Id': '003RM0000000165YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000166YAA', fields={'Id': '003RM0000000166YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000167YAA', fields={'Id': '003RM0000000167YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000168YAA', fields={'Id': '003RM0000000168YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000169YAA', fields={'Id': '003RM0000000169YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000170YAA', fields={'Id': '003RM0000000170YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000171YAA', fields={'Id': '003RM0000000171YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000172YAA', fields={'Id': '003RM0000000172YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000173YAA', fields={'Id': '003RM0000000173YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000174YAA', fields={'Id': '003RM0000000174YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000175YAA', fields={'Id': '003RM0000000175YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000176YAA', fields={'Id': '003RM0000000176YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000177YAA', fields={'Id': '003RM0000000177YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000178YAA', fields={'Id': '003RM0000000178YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000179YAA', fields={'Id': '003RM0000000179YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000180YAA', fields={'Id': '003RM0000000180YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000181YAA', fields={'Id': '003RM0000000181YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000182YAA', fields={'Id': '003RM0000000182YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000183YAA', fields={'Id': '003RM0000000183YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000184YAA', fields={'Id': '003RM0000000184YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000185YAA', fields={'Id': '003RM0000000185YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000186YAA', fields={'Id': '003RM0000000186YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000187YAA', fields={'Id': '003RM0000000187YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000188YAA', fields={'Id': '003RM0000000188YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000189YAA', fields={'Id': '003RM0000000189YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000190YAA', fields={'Id': '003RM0000000190YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000191YAA', fields={'Id': '003RM0000000191YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000192YAA', fields={'Id': '003RM0000000192YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000193YAA', fields={'Id': '003RM0000000193YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000194YAA', fields={'Id': '003RM0000000194YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000195YAA', fields={'Id': '003RM0000000195YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000196YAA', fields={'Id': '003RM0000000196YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000197YAA', fields={'Id': '003RM0000000197YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000198YAA', fields={'Id': '003RM0000000198YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000199YAA', fields={'Id': '003RM0000000199YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000200YAA', fields={'Id': '003RM0000000200YAA', 'ERP_Id__c': None})), total_size=401, is_done=False, next_records_cursor='/services/data/v62.0/query/01gRM000001Bxy1YAC-200'), QueryRecordsOutput(records=(Record(type='Contact', id='003RM0000000201YAA', fields={'Id': '003RM0000000201YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000202YAA', fields={'Id': '003RM0000000202YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000203YAA', fields={'Id': '003RM0000000203YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000204YAA', fields={'Id': '003RM0000000204YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000205YAA', fields={'Id': '003RM0000000205YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000206YAA', fields={'Id': '003RM0000000206YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000207YAA', fields={'Id': '003RM0000000207YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000208YAA', fields={'Id': '003RM0000000208YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000209YAA', fields={'Id': '003RM0000000209YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000210YAA', fields={'Id': '003RM0000000210YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000211YAA', fields={'Id': '003RM0000000211YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000212YAA', fields={'Id': '003RM0000000212YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000213YAA', fields={'Id': '003RM0000000213YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000214YAA', fields={'Id': '003RM0000000214YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000215YAA', fields={'Id': '003RM0000000215YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000216YAA', fields={'Id': '003RM0000000216YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000217YAA', fields={'Id': '003RM0000000217YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000218YAA', fields={'Id': '003RM0000000218YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000219YAA', fields={'Id': '003RM0000000219YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000220YAA', fields={'Id': '003RM0000000220YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000221YAA', fields={'Id': '003RM0000000221YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000222YAA', fields={'Id': '003RM0000000222YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000223YAA', fields={'Id': '003RM0000000223YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000224YAA', fields={'Id': '003RM0000000224YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000225YAA', fields={'Id': '003RM0000000225YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000226YAA', fields={'Id': '003RM0000000226YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000227YAA', fields={'Id': '003RM0000000227YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000228YAA', fields={'Id': '003RM0000000228YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000229YAA', fields={'Id': '003RM0000000229YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000230YAA', fields={'Id': '003RM0000000230YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000231YAA', fields={'Id': '003RM0000000231YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000232YAA', fields={'Id': '003RM0000000232YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000233YAA', fields={'Id': '003RM0000000233YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000234YAA', fields={'Id': '003RM0000000234YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000235YAA', fields={'Id': '003RM0000000235YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000236YAA', fields={'Id': '003RM0000000236YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000237YAA', fields={'Id': '003RM0000000237YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000238YAA', fields={'Id': '003RM0000000238YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000239YAA', fields={'Id': '003RM0000000239YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000240YAA', fields={'Id': '003RM0000000240YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000241YAA', fields={'Id': '003RM0000000241YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000242YAA', fields={'Id': '003RM0000000242YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000243YAA', fields={'Id': '003RM0000000243YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000244YAA', fields={'Id': '003RM0000000244YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000245YAA', fields={'Id': '003RM0000000245YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000246YAA', fields={'Id': '003RM0000000246YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000247YAA', fields={'Id': '003RM0000000247YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000248YAA', fields={'Id': '003RM0000000248YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000249YAA', fields={'Id': '003RM0000000249YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000250YAA', fields={'Id': '003RM0000000250YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000251YAA', fields={'Id': '003RM0000000251YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000252YAA', fields={'Id': '003RM0000000252YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000253YAA', fields={'Id': '003RM0000000253YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000254YAA', fields={'Id': '003RM0000000254YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000255YAA', fields={'Id': '003RM0000000255YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000256YAA', fields={'Id': '003RM0000000256YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000257YAA', fields={'Id': '003RM0000000257YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000258YAA', fields={'Id': '003RM0000000258YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000259YAA', fields={'Id': '003RM0000000259YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000260YAA', fields={'Id': '003RM0000000260YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000261YAA', fields={'Id': '003RM0000000261YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000262YAA', fields={'Id': '003RM0000000262YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000263YAA', fields={'Id': '003RM0000000263YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000264YAA', fields={'Id': '003RM0000000264YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000265YAA', fields={'Id': '003RM0000000265YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000266YAA', fields={'Id': '003RM0000000266YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000267YAA', fields={'Id': '003RM0000000267YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000268YAA', fields={'Id': '003RM0000000268YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000269YAA', fields={'Id': '003RM0000000269YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000270YAA', fields={'Id': '003RM0000000270YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000271YAA', fields={'Id': '003RM0000000271YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000272YAA', fields={'Id': '003RM0000000272YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000273YAA', fields={'Id': '003RM0000000273YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000274YAA', fields={'Id': '003RM0000000274YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000275YAA', fields={'Id': '003RM0000000275YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000276YAA', fields={'Id': '003RM0000000276YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000277YAA', fields={'Id': '003RM0000000277YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000278YAA', fields={'Id': '003RM0000000278YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000279YAA', fields={'Id': '003RM0000000279YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000280YAA', fields={'Id': '003RM0000000280YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000281YAA', fields={'Id': '003RM0000000281YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000282YAA', fields={'Id': '003RM0000000282YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000283YAA', fields={'Id': '003RM0000000283YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000284YAA', fields={'Id': '003RM0000000284YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000285YAA', fields={'Id': '003RM0000000285YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000286YAA', fields={'Id': '003RM0000000286YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000287YAA', fields={'Id': '003RM0000000287YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000288YAA', fields={'Id': '003RM0000000288YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000289YAA', fields={'Id': '003RM0000000289YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000290YAA', fields={'Id': '003RM0000000290YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000291YAA', fields={'Id': '003RM0000000291YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000292YAA', fields={'Id': '003RM0000000292YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000293YAA', fields={'Id': '003RM0000000293YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000294YAA', fields={'Id': '003RM0000000294YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000295YAA', fields={'Id': '003RM0000000295YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000296YAA', fields={'Id': '003RM0000000296YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000297YAA', fields={'Id': '003RM0000000297YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000298YAA', fields={'Id': '003RM0000000298YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000299YAA', fields={'Id': '003RM0000000299YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000300YAA', fields={'Id': '003RM0000000300YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000301YAA', fields={'Id': '003RM0000000301YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000302YAA', fields={'Id': '003RM0000000302YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000303YAA', fields={'Id': '003RM0000000303YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000304YAA', fields={'Id': '003RM0000000304YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000305YAA', fields={'Id': '003RM0000000305YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000306YAA', fields={'Id': '003RM0000000306YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000307YAA', fields={'Id': '003RM0000000307YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000308YAA', fields={'Id': '003RM0000000308YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000309YAA', fields={'Id': '003RM0000000309YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000310YAA', fields={'Id': '003RM0000000310YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000311YAA', fields={'Id': '003RM0000000311YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000312YAA', fields={'Id': '003RM0000000312YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000313YAA', fields={'Id': '003RM0000000313YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000314YAA', fields={'Id': '003RM0000000314YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000315YAA', fields={'Id': '003RM0000000315YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000316YAA', fields={'Id': '003RM0000000316YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000317YAA', fields={'Id': '003RM0000000317YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000318YAA', fields={'Id': '003RM0000000318YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000319YAA', fields={'Id': '003RM0000000319YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000320YAA', fields={'Id': '003RM0000000320YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000321YAA', fields={'Id': '003RM0000000321YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000322YAA', fields={'Id': '003RM0000000322YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000323YAA', fields={'Id': '003RM0000000323YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000324YAA', fields={'Id': '003RM0000000324YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000325YAA', fields={'Id': '003RM0000000325YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000326YAA', fields={'Id': '003RM0000000326YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000327YAA', fields={'Id': '003RM0000000327YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000328YAA', fields={'Id': '003RM0000000328YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000329YAA', fields={'Id': '003RM0000000329YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000330YAA', fields={'Id': '003RM0000000330YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000331YAA', fields={'Id': '003RM0000000331YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000332YAA', fields={'Id': '003RM0000000332YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000333YAA', fields={'Id': '003RM0000000333YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000334YAA', fields={'Id': '003RM0000000334YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000335YAA', fields={'Id': '003RM0000000335YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000336YAA', fields={'Id': '003RM0000000336YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000337YAA', fields={'Id': '003RM0000000337YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000338YAA', fields={'Id': '003RM0000000338YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000339YAA', fields={'Id': '003RM0000000339YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000340YAA', fields={'Id': '003RM0000000340YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000341YAA', fields={'Id': '003RM0000000341YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000342YAA', fields={'Id': '003RM0000000342YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000343YAA', fields={'Id': '003RM0000000343YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000344YAA', fields={'Id': '003RM0000000344YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000345YAA', fields={'Id': '003RM0000000345YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000346YAA', fields={'Id': '003RM0000000346YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000347YAA', fields={'Id': '003RM0000000347YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000348YAA', fields={'Id': '003RM0000000348YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000349YAA', fields={'Id': '003RM0000000349YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000350YAA', fields={'Id': '003RM0000000350YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000351YAA', fields={'Id': '003RM0000000351YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000352YAA', fields={'Id': '003RM0000000352YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000353YAA', fields={'Id': '003RM0000000353YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000354YAA', fields={'Id': '003RM0000000354YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000355YAA', fields={'Id': '003RM0000000355YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000356YAA', fields={'Id': '003RM0000000356YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000357YAA', fields={'Id': '003RM0000000357YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000358YAA', fields={'Id': '003RM0000000358YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000359YAA', fields={'Id': '003RM0000000359YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000360YAA', fields={'Id': '003RM0000000360YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000361YAA', fields={'Id': '003RM0000000361YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000362YAA', fields={'Id': '003RM0000000362YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000363YAA', fields={'Id': '003RM0000000363YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000364YAA', fields={'Id': '003RM0000000364YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000365YAA', fields={'Id': '003RM0000000365YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000366YAA', fields={'Id': '003RM0000000366YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000367YAA', fields={'Id': '003RM0000000367YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000368YAA', fields={'Id': '003RM0000000368YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000369YAA', fields={'Id': '003RM0000000369YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000370YAA', fields={'Id': '003RM0000000370YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000371YAA', fields={'Id': '003RM0000000371YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000372YAA', fields={'Id': '003RM0000000372YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000373YAA', fields={'Id': '003RM0000000373YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000374YAA', fields={'Id': '003RM0000000374YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000375YAA', fields={'Id': '003RM0000000375YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000376YAA', fields={'Id': '003RM0000000376YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000377YAA', fields={'Id': '003RM0000000377YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000378YAA', fields={'Id': '003RM0000000378YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000379YAA', fields={'Id': '003RM0000000379YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000380YAA', fields={'Id': '003RM0000000380YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000381YAA', fields={'Id': '003RM0000000381YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000382YAA', fields={'Id': '003RM0000000382YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000383YAA', fields={'Id': '003RM0000000383YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000384YAA', fields={'Id': '003RM0000000384YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000385YAA', fields={'Id': '003RM0000000385YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000386YAA', fields={'Id': '003RM0000000386YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000387YAA', fields={'Id': '003RM0000000387YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000388YAA', fields={'Id': '003RM0000000388YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000389YAA', fields={'Id': '003RM0000000389YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000390YAA', fields={'Id': '003RM0000000390YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000391YAA', fields={'Id': '003RM0000000391YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000392YAA', fields={'Id': '003RM0000000392YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000393YAA', fields={'Id': '003RM0000000393YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000394YAA', fields={'Id': '003RM0000000394YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000395YAA', fields={'Id': '003RM0000000395YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000396YAA', fields={'Id': '003RM0000000396YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000397YAA', fields={'Id': '003RM0000000397YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000398YAA', fields={'Id': '003RM0000000398YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000399YAA', fields={'Id': '003RM0000000399YAA', 'ERP_Id__c': None}), Record(type='Contact', id='003RM0000000400YAA', fields={'Id': '003RM0000000400YAA', 'ERP_Id__c': None})), total_size=401, is_done=False, next_records_cursor='/services/data/v62.0/query/01gRM000001Bxy1YAC-400'), QueryRecordsOutput(records=(Record(type='Contact', id='003RM0000000401YAA', fields={'Id': '003RM0000000401YAA', 'ERP_Id__c': None}),), total_size=401, is_done=True)))

setattr(query_records_all_contacts_by_created_date, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_no_contact_matches() -> Case[QueryRecordsOutput]:
    return Case.branch_result(NOT_FOUND, QueryRecordsOutput(records=(), total_size=0, is_done=True), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "queryRecords", "No Contact matched the email."))

setattr(query_records_no_contact_matches, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_malformed_soql() -> Case[QueryRecordsOutput]:
    return Case.branch_result(QUERY_REJECTED, QueryRecordsOutput(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "queryRecords", "Salesforce rejected the unknown query field."))

setattr(query_records_malformed_soql, '__module__', "dex_connectors.salesforce.salesforcemock")

def query_records_api_disabled() -> Case[QueryRecordsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, QueryRecordsOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "queryRecords", "The Salesforce org disabled API access."))

setattr(query_records_api_disabled, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_record_found, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_not_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_record_not_found, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_provider_rejected(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_record_provider_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_invalid_response(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_record_invalid_response, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_defect(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_record_defect, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_retry(failure: Failure, after_seconds: float = 0) -> Case[Record]:
    return Case.retry(failure, after_seconds)

setattr(get_record_retry, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_linked_priya_contact() -> Case[Record]:
    return Case.branch_result(FOUND, Record(type='Contact', id='003RM000001AbcdYAC', fields={'Id': '003RM000001AbcdYAC', 'ERP_Id__c': 'ERP-88213', 'Title': 'CTO'}))

setattr(get_record_linked_priya_contact, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_missing_contact() -> Case[Record]:
    return Case.branch_result(NOT_FOUND, Record(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getRecord", "Salesforce could not find the Contact."))

setattr(get_record_missing_contact, '__module__', "dex_connectors.salesforce.salesforcemock")

def get_record_unreadable_field() -> Case[Record]:
    return Case.branch_result(PROVIDER_REJECTED, Record(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "getRecord", "Salesforce rejected the requested field."))

setattr(get_record_unreadable_field, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_upserted(value: UpsertRecordByExternalIDOutput, failure: Failure | None = None) -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_record_by_external_id_upserted, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_multiple_matches(value: UpsertRecordByExternalIDOutput, failure: Failure | None = None) -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(MULTIPLE_MATCHES, value, failure)

setattr(upsert_record_by_external_id_multiple_matches, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_record_rejected(value: UpsertRecordByExternalIDOutput, failure: Failure | None = None) -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(RECORD_REJECTED, value, failure)

setattr(upsert_record_by_external_id_record_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_provider_rejected(value: UpsertRecordByExternalIDOutput, failure: Failure | None = None) -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_record_by_external_id_provider_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_defect(value: UpsertRecordByExternalIDOutput, failure: Failure | None = None) -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_record_by_external_id_defect, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_retry(failure: Failure, after_seconds: float = 0) -> Case[UpsertRecordByExternalIDOutput]:
    return Case.retry(failure, after_seconds)

setattr(upsert_record_by_external_id_retry, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_linked_priya_upsert() -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(UPSERTED, UpsertRecordByExternalIDOutput(id='003RM000001AbcdYAC', is_created=False))

setattr(upsert_record_by_external_id_linked_priya_upsert, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_duplicate_external_id() -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(MULTIPLE_MATCHES, UpsertRecordByExternalIDOutput(matching_record_ids=('003RM0000000003YAA', '003RM0000000004YAA')), Failure(FailureKind.CONFLICT, CONNECTOR_ID, "upsertRecordByExternalId", "Two Contacts carry this external ID."))

setattr(upsert_record_by_external_id_duplicate_external_id, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_missing_required_field() -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(RECORD_REJECTED, UpsertRecordByExternalIDOutput(provider_errors=(ProviderError(error_code='REQUIRED_FIELD_MISSING', fields=('LastName',)),)), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "upsertRecordByExternalId", "Salesforce requires LastName for Contact creation."))

setattr(upsert_record_by_external_id_missing_required_field, '__module__', "dex_connectors.salesforce.salesforcemock")

def upsert_record_by_external_id_create_access_denied() -> Case[UpsertRecordByExternalIDOutput]:
    return Case.branch_result(PROVIDER_REJECTED, UpsertRecordByExternalIDOutput(provider_errors=(ProviderError(error_code='INSUFFICIENT_ACCESS', fields=()),)), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "upsertRecordByExternalId", "The user cannot create Contacts."))

setattr(upsert_record_by_external_id_create_access_denied, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_updated(value: UpdateRecordOutput, failure: Failure | None = None) -> Case[UpdateRecordOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_record_updated, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_not_found(value: UpdateRecordOutput, failure: Failure | None = None) -> Case[UpdateRecordOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_record_not_found, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_record_rejected(value: UpdateRecordOutput, failure: Failure | None = None) -> Case[UpdateRecordOutput]:
    return Case.branch_result(RECORD_REJECTED, value, failure)

setattr(update_record_record_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_provider_rejected(value: UpdateRecordOutput, failure: Failure | None = None) -> Case[UpdateRecordOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_record_provider_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_defect(value: UpdateRecordOutput, failure: Failure | None = None) -> Case[UpdateRecordOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_record_defect, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdateRecordOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_record_retry, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_linked_priya_update() -> Case[UpdateRecordOutput]:
    return Case.branch_result(UPDATED, UpdateRecordOutput(id='003RM000001AbcdYAC'))

setattr(update_record_linked_priya_update, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_missing_contact() -> Case[UpdateRecordOutput]:
    return Case.branch_result(NOT_FOUND, UpdateRecordOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "updateRecord", "Salesforce could not find the Contact."))

setattr(update_record_missing_contact, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_invalid_title() -> Case[UpdateRecordOutput]:
    return Case.branch_result(RECORD_REJECTED, UpdateRecordOutput(provider_errors=(ProviderError(error_code='FIELD_CUSTOM_VALIDATION_EXCEPTION', fields=('Title',)),)), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "updateRecord", "Salesforce rejected the Title value."))

setattr(update_record_invalid_title, '__module__', "dex_connectors.salesforce.salesforcemock")

def update_record_edit_access_denied() -> Case[UpdateRecordOutput]:
    return Case.branch_result(PROVIDER_REJECTED, UpdateRecordOutput(provider_errors=(ProviderError(error_code='INSUFFICIENT_ACCESS', fields=()),)), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "updateRecord", "The user cannot edit Contacts."))

setattr(update_record_edit_access_denied, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_created(value: CreateRecordOutput, failure: Failure | None = None) -> Case[CreateRecordOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_record_created, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_record_rejected(value: CreateRecordOutput, failure: Failure | None = None) -> Case[CreateRecordOutput]:
    return Case.branch_result(RECORD_REJECTED, value, failure)

setattr(create_record_record_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_provider_rejected(value: CreateRecordOutput, failure: Failure | None = None) -> Case[CreateRecordOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_record_provider_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_uncertain(value: CreateRecordOutput, failure: Failure) -> Case[CreateRecordOutput]:
    return Case.uncertain(value, failure)

setattr(create_record_uncertain, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_defect(value: CreateRecordOutput, failure: Failure | None = None) -> Case[CreateRecordOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_record_defect, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateRecordOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_record_retry, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_created_contact() -> Case[CreateRecordOutput]:
    return Case.branch_result(CREATED, CreateRecordOutput(id='003RM000001AbcdYAC'))

setattr(create_record_created_contact, '__module__', "dex_connectors.salesforce.salesforcemock")

def create_record_rejected_contact_create() -> Case[CreateRecordOutput]:
    return Case.branch_result(RECORD_REJECTED, CreateRecordOutput(provider_errors=(ProviderError(error_code='REQUIRED_FIELD_MISSING', fields=('LastName',)),)), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "createRecord", "Salesforce rejected the record values."))

setattr(create_record_rejected_contact_create, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_deleted(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_record_deleted, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_not_found(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_record_not_found, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_record_rejected(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(RECORD_REJECTED, value, failure)

setattr(delete_record_record_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_provider_rejected(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_record_provider_rejected, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_defect(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_record_defect, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteRecordOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_record_retry, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_deleted_contact() -> Case[DeleteRecordOutput]:
    return Case.branch_result(DELETED, DeleteRecordOutput(id='003RM000001AbcdYAC'))

setattr(delete_record_deleted_contact, '__module__', "dex_connectors.salesforce.salesforcemock")

def delete_record_missing_contact_for_delete() -> Case[DeleteRecordOutput]:
    return Case.branch_result(NOT_FOUND, DeleteRecordOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "deleteRecord", "Salesforce could not find the Contact."))

setattr(delete_record_missing_contact_for_delete, '__module__', "dex_connectors.salesforce.salesforcemock")


class Mock:

    def __init__(self, connection_name: str = "salesforce") -> None:
        self.query_records_script: Query[QueryRecordsInput, QueryRecordsOutput] = Query(QUERY_RECORDS_DEFINITION)
        self.query_records_script.default(query_records_all_contacts_by_created_date())
        self.get_record_script: Query[GetRecordInput, Record] = Query(GET_RECORD_DEFINITION)
        self.get_record_script.default(get_record_linked_priya_contact())
        self.upsert_record_by_external_id_script: Mutation[UpsertRecordByExternalIDInput, UpsertRecordByExternalIDOutput] = Mutation(UPSERT_RECORD_BY_EXTERNAL_ID_DEFINITION)
        self.upsert_record_by_external_id_script.default(upsert_record_by_external_id_linked_priya_upsert())
        self.update_record_script: Mutation[UpdateRecordInput, UpdateRecordOutput] = Mutation(UPDATE_RECORD_DEFINITION)
        self.update_record_script.default(update_record_linked_priya_update())
        self.create_record_script: Mutation[CreateRecordInput, CreateRecordOutput] = Mutation(CREATE_RECORD_DEFINITION)
        self.create_record_script.default(create_record_created_contact())
        self.delete_record_script: Mutation[DeleteRecordInput, DeleteRecordOutput] = Mutation(DELETE_RECORD_DEFINITION)
        self.delete_record_script.default(delete_record_deleted_contact())
        self._connection = new_connection_with_operations(
            query_records=self.query_records_script,
            get_record=self.get_record_script,
            upsert_record_by_external_id=self.upsert_record_by_external_id_script,
            update_record=self.update_record_script,
            create_record=self.create_record_script,
            delete_record=self.delete_record_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.salesforce.salesforcemock")

__all__ = [
    "Mock",
    "query_records_found",
    "query_records_not_found",
    "query_records_query_rejected",
    "query_records_provider_rejected",
    "query_records_invalid_response",
    "query_records_defect",
    "query_records_retry",
    "query_records_all_contacts_by_created_date",
    "query_records_no_contact_matches",
    "query_records_malformed_soql",
    "query_records_api_disabled",
    "get_record_found",
    "get_record_not_found",
    "get_record_provider_rejected",
    "get_record_invalid_response",
    "get_record_defect",
    "get_record_retry",
    "get_record_linked_priya_contact",
    "get_record_missing_contact",
    "get_record_unreadable_field",
    "upsert_record_by_external_id_upserted",
    "upsert_record_by_external_id_multiple_matches",
    "upsert_record_by_external_id_record_rejected",
    "upsert_record_by_external_id_provider_rejected",
    "upsert_record_by_external_id_defect",
    "upsert_record_by_external_id_retry",
    "upsert_record_by_external_id_linked_priya_upsert",
    "upsert_record_by_external_id_duplicate_external_id",
    "upsert_record_by_external_id_missing_required_field",
    "upsert_record_by_external_id_create_access_denied",
    "update_record_updated",
    "update_record_not_found",
    "update_record_record_rejected",
    "update_record_provider_rejected",
    "update_record_defect",
    "update_record_retry",
    "update_record_linked_priya_update",
    "update_record_missing_contact",
    "update_record_invalid_title",
    "update_record_edit_access_denied",
    "create_record_created",
    "create_record_record_rejected",
    "create_record_provider_rejected",
    "create_record_uncertain",
    "create_record_defect",
    "create_record_retry",
    "create_record_created_contact",
    "create_record_rejected_contact_create",
    "delete_record_deleted",
    "delete_record_not_found",
    "delete_record_record_rejected",
    "delete_record_provider_rejected",
    "delete_record_defect",
    "delete_record_retry",
    "delete_record_deleted_contact",
    "delete_record_missing_contact_for_delete",
]
