# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ContractAmendment, ContractAmendmentPage, ContractPage, ContractStatus, ContractTask, ContractTaskList, GetContractInput, ListContractAmendmentsInput, ListContractTasksInput, ListContractsInput, ListTerminationReasonsInput, TerminationReason, TerminationReasonPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CONTRACT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CONTRACTS_DEFINITION, LIST_CONTRACT_AMENDMENTS_DEFINITION, LIST_CONTRACT_TASKS_DEFINITION, LIST_TERMINATION_REASONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_contract_found(value: ContractStatus, failure: Failure | None = None) -> Case[ContractStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contract_found, '__module__', "dex_connectors.deel.deelmock")

def get_contract_not_found(value: ContractStatus, failure: Failure | None = None) -> Case[ContractStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contract_not_found, '__module__', "dex_connectors.deel.deelmock")

def get_contract_provider_rejected(value: ContractStatus, failure: Failure | None = None) -> Case[ContractStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contract_provider_rejected, '__module__', "dex_connectors.deel.deelmock")

def get_contract_invalid_response(value: ContractStatus, failure: Failure | None = None) -> Case[ContractStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contract_invalid_response, '__module__', "dex_connectors.deel.deelmock")

def get_contract_defect(value: ContractStatus, failure: Failure | None = None) -> Case[ContractStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contract_defect, '__module__', "dex_connectors.deel.deelmock")

def get_contract_retry(failure: Failure, after_seconds: float = 0) -> Case[ContractStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_contract_retry, '__module__', "dex_connectors.deel.deelmock")

def get_contract_found_default() -> Case[ContractStatus]:
    return Case.branch_result(FOUND, ContractStatus(id='123e4567-e89b-12d3-a456-426614174000', type='ongoing_time_based', status='in_progress'))

setattr(get_contract_found_default, '__module__', "dex_connectors.deel.deelmock")

def list_contracts_listed(value: ContractPage, failure: Failure | None = None) -> Case[ContractPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contracts_listed, '__module__', "dex_connectors.deel.deelmock")

def list_contracts_provider_rejected(value: ContractPage, failure: Failure | None = None) -> Case[ContractPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contracts_provider_rejected, '__module__', "dex_connectors.deel.deelmock")

def list_contracts_invalid_response(value: ContractPage, failure: Failure | None = None) -> Case[ContractPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contracts_invalid_response, '__module__', "dex_connectors.deel.deelmock")

def list_contracts_defect(value: ContractPage, failure: Failure | None = None) -> Case[ContractPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contracts_defect, '__module__', "dex_connectors.deel.deelmock")

def list_contracts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContractPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contracts_retry, '__module__', "dex_connectors.deel.deelmock")

def list_contracts_listed_default() -> Case[ContractPage]:
    return Case.branch_result(LISTED, ContractPage(contracts=(ContractStatus(id='123e4567-e89b-12d3-a456-426614174000', type='ongoing_time_based', status='in_progress'),), next_cursor=''))

setattr(list_contracts_listed_default, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_listed(value: ContractTaskList, failure: Failure | None = None) -> Case[ContractTaskList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contract_tasks_listed, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_not_found(value: ContractTaskList, failure: Failure | None = None) -> Case[ContractTaskList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contract_tasks_not_found, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_provider_rejected(value: ContractTaskList, failure: Failure | None = None) -> Case[ContractTaskList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contract_tasks_provider_rejected, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_invalid_response(value: ContractTaskList, failure: Failure | None = None) -> Case[ContractTaskList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contract_tasks_invalid_response, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_defect(value: ContractTaskList, failure: Failure | None = None) -> Case[ContractTaskList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contract_tasks_defect, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[ContractTaskList]:
    return Case.retry(failure, after_seconds)

setattr(list_contract_tasks_retry, '__module__', "dex_connectors.deel.deelmock")

def list_contract_tasks_listed_default() -> Case[ContractTaskList]:
    return Case.branch_result(LISTED, ContractTaskList(tasks=(ContractTask(id='task-123', status='approved'),)))

setattr(list_contract_tasks_listed_default, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_listed(value: ContractAmendmentPage, failure: Failure | None = None) -> Case[ContractAmendmentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contract_amendments_listed, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_not_found(value: ContractAmendmentPage, failure: Failure | None = None) -> Case[ContractAmendmentPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contract_amendments_not_found, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_provider_rejected(value: ContractAmendmentPage, failure: Failure | None = None) -> Case[ContractAmendmentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contract_amendments_provider_rejected, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_invalid_response(value: ContractAmendmentPage, failure: Failure | None = None) -> Case[ContractAmendmentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contract_amendments_invalid_response, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_defect(value: ContractAmendmentPage, failure: Failure | None = None) -> Case[ContractAmendmentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contract_amendments_defect, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_retry(failure: Failure, after_seconds: float = 0) -> Case[ContractAmendmentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contract_amendments_retry, '__module__', "dex_connectors.deel.deelmock")

def list_contract_amendments_listed_default() -> Case[ContractAmendmentPage]:
    return Case.branch_result(LISTED, ContractAmendmentPage(amendments=(ContractAmendment(id='amendment-123', status='ACTIVE', sign_status='APPROVED'),), next_cursor=''))

setattr(list_contract_amendments_listed_default, '__module__', "dex_connectors.deel.deelmock")

def list_termination_reasons_listed(value: TerminationReasonPage, failure: Failure | None = None) -> Case[TerminationReasonPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_termination_reasons_listed, '__module__', "dex_connectors.deel.deelmock")

def list_termination_reasons_provider_rejected(value: TerminationReasonPage, failure: Failure | None = None) -> Case[TerminationReasonPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_termination_reasons_provider_rejected, '__module__', "dex_connectors.deel.deelmock")

def list_termination_reasons_invalid_response(value: TerminationReasonPage, failure: Failure | None = None) -> Case[TerminationReasonPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_termination_reasons_invalid_response, '__module__', "dex_connectors.deel.deelmock")

def list_termination_reasons_defect(value: TerminationReasonPage, failure: Failure | None = None) -> Case[TerminationReasonPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_termination_reasons_defect, '__module__', "dex_connectors.deel.deelmock")

def list_termination_reasons_retry(failure: Failure, after_seconds: float = 0) -> Case[TerminationReasonPage]:
    return Case.retry(failure, after_seconds)

setattr(list_termination_reasons_retry, '__module__', "dex_connectors.deel.deelmock")

def list_termination_reasons_listed_default() -> Case[TerminationReasonPage]:
    return Case.branch_result(LISTED, TerminationReasonPage(reasons=(TerminationReason(id='reason-123', name='Project has ended', frequency='MOST_COMMON'),), next_cursor=''))

setattr(list_termination_reasons_listed_default, '__module__', "dex_connectors.deel.deelmock")


class Mock:

    def __init__(self, connection_name: str = "deel") -> None:
        self.get_contract_script: Query[GetContractInput, ContractStatus] = Query(GET_CONTRACT_DEFINITION)
        self.get_contract_script.default(get_contract_found_default())
        self.list_contracts_script: Query[ListContractsInput, ContractPage] = Query(LIST_CONTRACTS_DEFINITION)
        self.list_contracts_script.default(list_contracts_listed_default())
        self.list_contract_tasks_script: Query[ListContractTasksInput, ContractTaskList] = Query(LIST_CONTRACT_TASKS_DEFINITION)
        self.list_contract_tasks_script.default(list_contract_tasks_listed_default())
        self.list_contract_amendments_script: Query[ListContractAmendmentsInput, ContractAmendmentPage] = Query(LIST_CONTRACT_AMENDMENTS_DEFINITION)
        self.list_contract_amendments_script.default(list_contract_amendments_listed_default())
        self.list_termination_reasons_script: Query[ListTerminationReasonsInput, TerminationReasonPage] = Query(LIST_TERMINATION_REASONS_DEFINITION)
        self.list_termination_reasons_script.default(list_termination_reasons_listed_default())
        self._connection = new_connection_with_operations(
            get_contract=self.get_contract_script,
            list_contracts=self.list_contracts_script,
            list_contract_tasks=self.list_contract_tasks_script,
            list_contract_amendments=self.list_contract_amendments_script,
            list_termination_reasons=self.list_termination_reasons_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.deel.deelmock")

__all__ = [
    "Mock",
    "get_contract_found",
    "get_contract_not_found",
    "get_contract_provider_rejected",
    "get_contract_invalid_response",
    "get_contract_defect",
    "get_contract_retry",
    "get_contract_found_default",
    "list_contracts_listed",
    "list_contracts_provider_rejected",
    "list_contracts_invalid_response",
    "list_contracts_defect",
    "list_contracts_retry",
    "list_contracts_listed_default",
    "list_contract_tasks_listed",
    "list_contract_tasks_not_found",
    "list_contract_tasks_provider_rejected",
    "list_contract_tasks_invalid_response",
    "list_contract_tasks_defect",
    "list_contract_tasks_retry",
    "list_contract_tasks_listed_default",
    "list_contract_amendments_listed",
    "list_contract_amendments_not_found",
    "list_contract_amendments_provider_rejected",
    "list_contract_amendments_invalid_response",
    "list_contract_amendments_defect",
    "list_contract_amendments_retry",
    "list_contract_amendments_listed_default",
    "list_termination_reasons_listed",
    "list_termination_reasons_provider_rejected",
    "list_termination_reasons_invalid_response",
    "list_termination_reasons_defect",
    "list_termination_reasons_retry",
    "list_termination_reasons_listed_default",
]
