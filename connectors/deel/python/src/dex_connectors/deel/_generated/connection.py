# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CONTRACT_DEFINITION, LIST_CONTRACTS_DEFINITION, LIST_CONTRACT_AMENDMENTS_DEFINITION, LIST_CONTRACT_TASKS_DEFINITION, LIST_TERMINATION_REASONS_DEFINITION
from ..models import ContractAmendmentPage, ContractPage, ContractStatus, ContractTaskList, GetContractInput, ListContractAmendmentsInput, ListContractTasksInput, ListContractsInput, ListTerminationReasonsInput, TerminationReasonPage

class Connection:

    __slots__ = ('_get_contract', '_list_contracts', '_list_contract_tasks', '_list_contract_amendments', '_list_termination_reasons', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_contract: Query[GetContractInput, ContractStatus],
        list_contracts: Query[ListContractsInput, ContractPage],
        list_contract_tasks: Query[ListContractTasksInput, ContractTaskList],
        list_contract_amendments: Query[ListContractAmendmentsInput, ContractAmendmentPage],
        list_termination_reasons: Query[ListTerminationReasonsInput, TerminationReasonPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_contract is None or list_contracts is None or list_contract_tasks is None or list_contract_amendments is None or list_termination_reasons is None:
            raise ValueError("Deel connection provider and operations are required")
        if get_contract.definition().operation != GET_CONTRACT_DEFINITION.operation:
            raise ValueError("Deel connection operation identity differs")
        if list_contracts.definition().operation != LIST_CONTRACTS_DEFINITION.operation:
            raise ValueError("Deel connection operation identity differs")
        if list_contract_tasks.definition().operation != LIST_CONTRACT_TASKS_DEFINITION.operation:
            raise ValueError("Deel connection operation identity differs")
        if list_contract_amendments.definition().operation != LIST_CONTRACT_AMENDMENTS_DEFINITION.operation:
            raise ValueError("Deel connection operation identity differs")
        if list_termination_reasons.definition().operation != LIST_TERMINATION_REASONS_DEFINITION.operation:
            raise ValueError("Deel connection operation identity differs")
        self.reference = reference
        self._get_contract = get_contract
        self._list_contracts = list_contracts
        self._list_contract_tasks = list_contract_tasks
        self._list_contract_amendments = list_contract_amendments
        self._list_termination_reasons = list_termination_reasons
        self._client = client

    def get_contract(self) -> Query[GetContractInput, ContractStatus]:
        return self._get_contract

    def list_contracts(self) -> Query[ListContractsInput, ContractPage]:
        return self._list_contracts

    def list_contract_tasks(self) -> Query[ListContractTasksInput, ContractTaskList]:
        return self._list_contract_tasks

    def list_contract_amendments(self) -> Query[ListContractAmendmentsInput, ContractAmendmentPage]:
        return self._list_contract_amendments

    def list_termination_reasons(self) -> Query[ListTerminationReasonsInput, TerminationReasonPage]:
        return self._list_termination_reasons

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "deel.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Deel connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.deel.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Deel client is required")
    return Connection(reference, client.get_contract(), client.list_contracts(), client.list_contract_tasks(), client.list_contract_amendments(), client.list_termination_reasons(), client)

setattr(new_connection, '__module__', 'dex_connectors.deel.connection')


def new_connection_with_operations(
    get_contract: Query[GetContractInput, ContractStatus],
    list_contracts: Query[ListContractsInput, ContractPage],
    list_contract_tasks: Query[ListContractTasksInput, ContractTaskList],
    list_contract_amendments: Query[ListContractAmendmentsInput, ContractAmendmentPage],
    list_termination_reasons: Query[ListTerminationReasonsInput, TerminationReasonPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_contract, list_contracts, list_contract_tasks, list_contract_amendments, list_termination_reasons)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.deel.connection')


class CredentialMaterialError(ValueError):
    "Stored Deel credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Deel stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Deel stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Deel credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Deel credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Deel connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Deel project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Deel project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.deel.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Deel configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Deel configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Deel configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Deel configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
