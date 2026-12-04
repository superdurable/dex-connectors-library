# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CUSTOMER_DEFINITION, CREATE_VENDOR_DEFINITION, DELETE_CUSTOMER_DEFINITION, DELETE_VENDOR_DEFINITION, GET_CUSTOMER_DEFINITION, GET_VENDOR_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_VENDORS_DEFINITION, UPDATE_CUSTOMER_DEFINITION, UPDATE_VENDOR_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import CreateCustomerInput, CreateVendorInput, CustomerList, CustomerSummary, GetCustomerInput, GetVendorInput, ListCustomersInput, ListVendorsInput, UpdateCustomerInput, UpdateVendorInput, VendorList, VendorSummary

class Connection:

    __slots__ = ('_list_customers', '_get_customer', '_create_customer', '_update_customer', '_delete_customer', '_list_vendors', '_get_vendor', '_create_vendor', '_update_vendor', '_delete_vendor', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_customers: Query[ListCustomersInput, CustomerList],
        get_customer: Query[GetCustomerInput, CustomerSummary],
        create_customer: Mutation[CreateCustomerInput, CustomerSummary],
        update_customer: Mutation[UpdateCustomerInput, CustomerSummary],
        delete_customer: Mutation[GetCustomerInput, CustomerSummary],
        list_vendors: Query[ListVendorsInput, VendorList],
        get_vendor: Query[GetVendorInput, VendorSummary],
        create_vendor: Mutation[CreateVendorInput, VendorSummary],
        update_vendor: Mutation[UpdateVendorInput, VendorSummary],
        delete_vendor: Mutation[GetVendorInput, VendorSummary],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_customers is None or get_customer is None or create_customer is None or update_customer is None or delete_customer is None or list_vendors is None or get_vendor is None or create_vendor is None or update_vendor is None or delete_vendor is None:
            raise ValueError("Oracle NetSuite connection provider and operations are required")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if create_customer.definition().operation != CREATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if update_customer.definition().operation != UPDATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if delete_customer.definition().operation != DELETE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if list_vendors.definition().operation != LIST_VENDORS_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if get_vendor.definition().operation != GET_VENDOR_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if create_vendor.definition().operation != CREATE_VENDOR_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if update_vendor.definition().operation != UPDATE_VENDOR_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        if delete_vendor.definition().operation != DELETE_VENDOR_DEFINITION.operation:
            raise ValueError("Oracle NetSuite connection operation identity differs")
        self.reference = reference
        self._list_customers = list_customers
        self._get_customer = get_customer
        self._create_customer = create_customer
        self._update_customer = update_customer
        self._delete_customer = delete_customer
        self._list_vendors = list_vendors
        self._get_vendor = get_vendor
        self._create_vendor = create_vendor
        self._update_vendor = update_vendor
        self._delete_vendor = delete_vendor
        self._client = client

    def list_customers(self) -> Query[ListCustomersInput, CustomerList]:
        return self._list_customers

    def get_customer(self) -> Query[GetCustomerInput, CustomerSummary]:
        return self._get_customer

    def create_customer(self) -> Mutation[CreateCustomerInput, CustomerSummary]:
        return self._create_customer

    def update_customer(self) -> Mutation[UpdateCustomerInput, CustomerSummary]:
        return self._update_customer

    def delete_customer(self) -> Mutation[GetCustomerInput, CustomerSummary]:
        return self._delete_customer

    def list_vendors(self) -> Query[ListVendorsInput, VendorList]:
        return self._list_vendors

    def get_vendor(self) -> Query[GetVendorInput, VendorSummary]:
        return self._get_vendor

    def create_vendor(self) -> Mutation[CreateVendorInput, VendorSummary]:
        return self._create_vendor

    def update_vendor(self) -> Mutation[UpdateVendorInput, VendorSummary]:
        return self._update_vendor

    def delete_vendor(self) -> Mutation[GetVendorInput, VendorSummary]:
        return self._delete_vendor

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "oracle_netsuite.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Oracle NetSuite connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.oracle_netsuite.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Oracle NetSuite client is required")
    return Connection(reference, client.list_customers(), client.get_customer(), client.create_customer(), client.update_customer(), client.delete_customer(), client.list_vendors(), client.get_vendor(), client.create_vendor(), client.update_vendor(), client.delete_vendor(), client)

setattr(new_connection, '__module__', 'dex_connectors.oracle_netsuite.connection')


def new_connection_with_operations(
    list_customers: Query[ListCustomersInput, CustomerList],
    get_customer: Query[GetCustomerInput, CustomerSummary],
    create_customer: Mutation[CreateCustomerInput, CustomerSummary],
    update_customer: Mutation[UpdateCustomerInput, CustomerSummary],
    delete_customer: Mutation[GetCustomerInput, CustomerSummary],
    list_vendors: Query[ListVendorsInput, VendorList],
    get_vendor: Query[GetVendorInput, VendorSummary],
    create_vendor: Mutation[CreateVendorInput, VendorSummary],
    update_vendor: Mutation[UpdateVendorInput, VendorSummary],
    delete_vendor: Mutation[GetVendorInput, VendorSummary],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_customers, get_customer, create_customer, update_customer, delete_customer, list_vendors, get_vendor, create_vendor, update_vendor, delete_vendor)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.oracle_netsuite.connection')


class CredentialMaterialError(ValueError):
    "Stored Oracle NetSuite credential material fails the connector credential checks, so no retry can succeed."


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


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Oracle NetSuite stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Oracle NetSuite stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Oracle NetSuite credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Oracle NetSuite credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Oracle NetSuite credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Oracle NetSuite credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Oracle NetSuite credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Oracle NetSuite credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Oracle NetSuite credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Oracle NetSuite credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Oracle NetSuite", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Oracle NetSuite connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Oracle NetSuite project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Oracle NetSuite project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.oracle_netsuite.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "authorizationEndpoint", "tokenEndpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Oracle NetSuite configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Oracle NetSuite configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Oracle NetSuite configuration baseUrl is required")
    if "authorizationEndpoint" in value:
        authorization_endpoint = value["authorizationEndpoint"]
        if not (isinstance(authorization_endpoint, str)):
            raise ValueError("Oracle NetSuite configuration authorizationEndpoint has an invalid type")
        config_arguments['authorization_endpoint'] = authorization_endpoint
    else:
        raise ValueError("Oracle NetSuite configuration authorizationEndpoint is required")
    if "tokenEndpoint" in value:
        token_endpoint = value["tokenEndpoint"]
        if not (isinstance(token_endpoint, str)):
            raise ValueError("Oracle NetSuite configuration tokenEndpoint has an invalid type")
        config_arguments['token_endpoint'] = token_endpoint
    else:
        raise ValueError("Oracle NetSuite configuration tokenEndpoint is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Oracle NetSuite configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Oracle NetSuite configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
