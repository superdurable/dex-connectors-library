# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_SITEMAP_DEFINITION, GET_SITE_DEFINITION, INSPECT_URL_DEFINITION, LIST_SITEMAPS_DEFINITION, LIST_SITES_DEFINITION, QUERY_SEARCH_ANALYTICS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import GetSiteInput, GetSitemapInput, InspectURLInput, ListSitemapsInput, ListSitesInput, QuerySearchAnalyticsInput, SearchAnalyticsResult, Site, Sitemap, SitemapsPage, SitesPage, URLInspectionResult

class Connection:

    __slots__ = ('_get_site', '_query_search_analytics', '_list_sitemaps', '_get_sitemap', '_inspect_url', '_list_sites', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_site: Query[GetSiteInput, Site],
        query_search_analytics: Query[QuerySearchAnalyticsInput, SearchAnalyticsResult],
        list_sitemaps: Query[ListSitemapsInput, SitemapsPage],
        get_sitemap: Query[GetSitemapInput, Sitemap],
        inspect_url: Query[InspectURLInput, URLInspectionResult],
        list_sites: Query[ListSitesInput, SitesPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_site is None or query_search_analytics is None or list_sitemaps is None or get_sitemap is None or inspect_url is None or list_sites is None:
            raise ValueError("Google Search Console connection provider and operations are required")
        if get_site.definition().operation != GET_SITE_DEFINITION.operation:
            raise ValueError("Google Search Console connection operation identity differs")
        if query_search_analytics.definition().operation != QUERY_SEARCH_ANALYTICS_DEFINITION.operation:
            raise ValueError("Google Search Console connection operation identity differs")
        if list_sitemaps.definition().operation != LIST_SITEMAPS_DEFINITION.operation:
            raise ValueError("Google Search Console connection operation identity differs")
        if get_sitemap.definition().operation != GET_SITEMAP_DEFINITION.operation:
            raise ValueError("Google Search Console connection operation identity differs")
        if inspect_url.definition().operation != INSPECT_URL_DEFINITION.operation:
            raise ValueError("Google Search Console connection operation identity differs")
        if list_sites.definition().operation != LIST_SITES_DEFINITION.operation:
            raise ValueError("Google Search Console connection operation identity differs")
        self.reference = reference
        self._get_site = get_site
        self._query_search_analytics = query_search_analytics
        self._list_sitemaps = list_sitemaps
        self._get_sitemap = get_sitemap
        self._inspect_url = inspect_url
        self._list_sites = list_sites
        self._client = client

    def get_site(self) -> Query[GetSiteInput, Site]:
        return self._get_site

    def query_search_analytics(self) -> Query[QuerySearchAnalyticsInput, SearchAnalyticsResult]:
        return self._query_search_analytics

    def list_sitemaps(self) -> Query[ListSitemapsInput, SitemapsPage]:
        return self._list_sitemaps

    def get_sitemap(self) -> Query[GetSitemapInput, Sitemap]:
        return self._get_sitemap

    def inspect_url(self) -> Query[InspectURLInput, URLInspectionResult]:
        return self._inspect_url

    def list_sites(self) -> Query[ListSitesInput, SitesPage]:
        return self._list_sites

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_search_console.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Google Search Console connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_search_console.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Google Search Console client is required")
    return Connection(reference, client.get_site(), client.query_search_analytics(), client.list_sitemaps(), client.get_sitemap(), client.inspect_url(), client.list_sites(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_search_console.connection')


def new_connection_with_operations(
    get_site: Query[GetSiteInput, Site],
    query_search_analytics: Query[QuerySearchAnalyticsInput, SearchAnalyticsResult],
    list_sitemaps: Query[ListSitemapsInput, SitemapsPage],
    get_sitemap: Query[GetSitemapInput, Sitemap],
    inspect_url: Query[InspectURLInput, URLInspectionResult],
    list_sites: Query[ListSitesInput, SitesPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_site, query_search_analytics, list_sitemaps, get_sitemap, inspect_url, list_sites)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_search_console.connection')


class CredentialMaterialError(ValueError):
    "Stored Google Search Console credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Google Search Console stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Google Search Console stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Google Search Console credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Google Search Console credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Google Search Console credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Google Search Console credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Google Search Console credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Google Search Console credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Google Search Console credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Google Search Console credential refresh_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Google Search Console", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Google Search Console connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Google Search Console project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Google Search Console project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_search_console.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes", "inspectionBaseUrl"}:
        raise ValueError("Google Search Console configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Google Search Console configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Google Search Console configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Google Search Console configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "inspectionBaseUrl" in value:
        inspection_base_url = value["inspectionBaseUrl"]
        if not (isinstance(inspection_base_url, str)):
            raise ValueError("Google Search Console configuration inspectionBaseUrl has an invalid type")
        config_arguments['inspection_base_url'] = inspection_base_url
    return Config(**config_arguments)
