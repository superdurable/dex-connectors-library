# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_STATEMENT_DEFINITION, DESCRIBE_STATEMENT_DEFINITION, EXECUTE_STATEMENT_DEFINITION, GET_STATEMENT_RESULT_DEFINITION, LIST_STATEMENTS_DEFINITION
from ..models import CancelStatementInput, DescribeStatementInput, ExecuteStatementInput, GetStatementResultInput, ListStatementsInput, StatementCancellation, StatementIdentity, StatementPage, StatementResultPage, StatementStatus

class Connection:

    __slots__ = ('_get_statement_result', '_execute_statement', '_describe_statement', '_list_statements', '_cancel_statement', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_statement_result: Query[GetStatementResultInput, StatementResultPage],
        execute_statement: Mutation[ExecuteStatementInput, StatementIdentity],
        describe_statement: Query[DescribeStatementInput, StatementStatus],
        list_statements: Query[ListStatementsInput, StatementPage],
        cancel_statement: Mutation[CancelStatementInput, StatementCancellation],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_statement_result is None or execute_statement is None or describe_statement is None or list_statements is None or cancel_statement is None:
            raise ValueError("Amazon Redshift connection provider and operations are required")
        if get_statement_result.definition().operation != GET_STATEMENT_RESULT_DEFINITION.operation:
            raise ValueError("Amazon Redshift connection operation identity differs")
        if execute_statement.definition().operation != EXECUTE_STATEMENT_DEFINITION.operation:
            raise ValueError("Amazon Redshift connection operation identity differs")
        if describe_statement.definition().operation != DESCRIBE_STATEMENT_DEFINITION.operation:
            raise ValueError("Amazon Redshift connection operation identity differs")
        if list_statements.definition().operation != LIST_STATEMENTS_DEFINITION.operation:
            raise ValueError("Amazon Redshift connection operation identity differs")
        if cancel_statement.definition().operation != CANCEL_STATEMENT_DEFINITION.operation:
            raise ValueError("Amazon Redshift connection operation identity differs")
        self.reference = reference
        self._get_statement_result = get_statement_result
        self._execute_statement = execute_statement
        self._describe_statement = describe_statement
        self._list_statements = list_statements
        self._cancel_statement = cancel_statement
        self._client = client

    def get_statement_result(self) -> Query[GetStatementResultInput, StatementResultPage]:
        return self._get_statement_result

    def execute_statement(self) -> Mutation[ExecuteStatementInput, StatementIdentity]:
        return self._execute_statement

    def describe_statement(self) -> Query[DescribeStatementInput, StatementStatus]:
        return self._describe_statement

    def list_statements(self) -> Query[ListStatementsInput, StatementPage]:
        return self._list_statements

    def cancel_statement(self) -> Mutation[CancelStatementInput, StatementCancellation]:
        return self._cancel_statement

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "amazon_redshift.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Amazon Redshift connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.amazon_redshift.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Amazon Redshift client is required")
    return Connection(reference, client.get_statement_result(), client.execute_statement(), client.describe_statement(), client.list_statements(), client.cancel_statement(), client)

setattr(new_connection, '__module__', 'dex_connectors.amazon_redshift.connection')


def new_connection_with_operations(
    get_statement_result: Query[GetStatementResultInput, StatementResultPage],
    execute_statement: Mutation[ExecuteStatementInput, StatementIdentity],
    describe_statement: Query[DescribeStatementInput, StatementStatus],
    list_statements: Query[ListStatementsInput, StatementPage],
    cancel_statement: Mutation[CancelStatementInput, StatementCancellation],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_statement_result, execute_statement, describe_statement, list_statements, cancel_statement)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.amazon_redshift.connection')


class CredentialMaterialError(ValueError):
    "Stored Amazon Redshift credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Amazon Redshift stored credential does not match the connector credential fields")
        if set(material) - set(('access_key_id', 'secret_access_key', 'session_token')):
            raise CredentialMaterialError("Amazon Redshift stored credential does not match the connector credential fields")
        access_key_id = material.get("access_key_id")
        if access_key_id is not None and not (isinstance(access_key_id, str)):
            raise CredentialMaterialError("Amazon Redshift credential access_key_id has an invalid type")
        secret_access_key = material.get("secret_access_key")
        if secret_access_key is not None and not (isinstance(secret_access_key, str)):
            raise CredentialMaterialError("Amazon Redshift credential secret_access_key has an invalid type")
        session_token = material.get("session_token")
        if session_token is not None and not (isinstance(session_token, str)):
            raise CredentialMaterialError("Amazon Redshift credential session_token has an invalid type")
        if not access_key_id:
            raise CredentialMaterialError("Amazon Redshift credential access_key_id is required")
        if not secret_access_key:
            raise CredentialMaterialError("Amazon Redshift credential secret_access_key is required")
        return Credentials(SecretString(access_key_id), SecretString(secret_access_key), SecretString(session_token or ''))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Amazon Redshift connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Amazon Redshift project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Amazon Redshift project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.amazon_redshift.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"region", "endpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Amazon Redshift configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "region" in value and value["region"] != '':
        region = value["region"]
        if not (isinstance(region, str)):
            raise ValueError("Amazon Redshift configuration region has an invalid type")
        config_arguments['region'] = region
    if "endpoint" in value and value["endpoint"] != '':
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Amazon Redshift configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    else:
        config_arguments['endpoint'] = ''
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Amazon Redshift configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Amazon Redshift configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
