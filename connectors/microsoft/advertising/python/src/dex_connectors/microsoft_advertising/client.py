# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Microsoft Advertising REST transport with renewable OAuth credentials."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
from dex_connectors.sdk import Call, CredentialProvider, ReauthorizationRequiredError
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials

if TYPE_CHECKING:
    from . import management
    from .operations import ListCampaignsOperation

CAMPAIGNS_PATH = "/CampaignManagement/v13/Campaigns/QueryByAccountId"
ALL_CAMPAIGN_TYPES = "App Audience Hotel ObjectiveBased PerformanceMax Search Shopping"


@dataclass(frozen=True, slots=True)
class Exchange:
    """One bounded REST response or a local failure class."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


class Client:
    """Resolve Microsoft Advertising credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Microsoft Advertising configuration and credentials are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Microsoft Advertising request limits must be positive")
        from .operations import valid_advertising_id

        if not valid_advertising_id(config.customer_id):
            raise ValueError("Microsoft Advertising customer ID must be a positive decimal identifier")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.customer_id = config.customer_id
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def list_campaigns(self) -> ListCampaignsOperation:
        """Bind the campaign discovery Query."""
        from .operations import ListCampaignsOperation

        return ListCampaignsOperation(self)

    def list_ads(self) -> management.ListAdsOperation:
        """Bind the listAds operation."""
        from .management import ListAdsOperation

        return ListAdsOperation(self)

    def get_ad(self) -> management.GetAdOperation:
        """Bind the getAd operation."""
        from .management import GetAdOperation

        return GetAdOperation(self)

    def create_responsive_search_ad(self) -> management.CreateResponsiveSearchAdOperation:
        """Bind the createResponsiveSearchAd operation."""
        from .management import CreateResponsiveSearchAdOperation

        return CreateResponsiveSearchAdOperation(self)

    def update_ad(self) -> management.UpdateAdOperation:
        """Bind the updateAd operation."""
        from .management import UpdateAdOperation

        return UpdateAdOperation(self)

    def delete_ad(self) -> management.DeleteAdOperation:
        """Bind the deleteAd operation."""
        from .management import DeleteAdOperation

        return DeleteAdOperation(self)

    def list_keywords(self) -> management.ListKeywordsOperation:
        """Bind the listKeywords operation."""
        from .management import ListKeywordsOperation

        return ListKeywordsOperation(self)

    def get_keyword(self) -> management.GetKeywordOperation:
        """Bind the getKeyword operation."""
        from .management import GetKeywordOperation

        return GetKeywordOperation(self)

    def create_keyword(self) -> management.CreateKeywordOperation:
        """Bind the createKeyword operation."""
        from .management import CreateKeywordOperation

        return CreateKeywordOperation(self)

    def update_keyword(self) -> management.UpdateKeywordOperation:
        """Bind the updateKeyword operation."""
        from .management import UpdateKeywordOperation

        return UpdateKeywordOperation(self)

    def delete_keyword(self) -> management.DeleteKeywordOperation:
        """Bind the deleteKeyword operation."""
        from .management import DeleteKeywordOperation

        return DeleteKeywordOperation(self)

    def list_ad_groups(self) -> management.ListAdGroupsOperation:
        """Bind the listAdGroups operation."""
        from .management import ListAdGroupsOperation

        return ListAdGroupsOperation(self)

    def get_ad_group(self) -> management.GetAdGroupOperation:
        """Bind the getAdGroup operation."""
        from .management import GetAdGroupOperation

        return GetAdGroupOperation(self)

    def create_ad_group(self) -> management.CreateAdGroupOperation:
        """Bind the createAdGroup operation."""
        from .management import CreateAdGroupOperation

        return CreateAdGroupOperation(self)

    def update_ad_group(self) -> management.UpdateAdGroupOperation:
        """Bind the updateAdGroup operation."""
        from .management import UpdateAdGroupOperation

        return UpdateAdGroupOperation(self)

    def delete_ad_group(self) -> management.DeleteAdGroupOperation:
        """Bind the deleteAdGroup operation."""
        from .management import DeleteAdGroupOperation

        return DeleteAdGroupOperation(self)

    def get_campaign(self) -> management.GetCampaignOperation:
        """Bind the getCampaign operation."""
        from .management import GetCampaignOperation

        return GetCampaignOperation(self)

    def create_campaign(self) -> management.CreateCampaignOperation:
        """Bind the createCampaign operation."""
        from .management import CreateCampaignOperation

        return CreateCampaignOperation(self)

    def update_campaign(self) -> management.UpdateCampaignOperation:
        """Bind the updateCampaign operation."""
        from .management import UpdateCampaignOperation

        return UpdateCampaignOperation(self)

    def delete_campaign(self) -> management.DeleteCampaignOperation:
        """Bind the deleteCampaign operation."""
        from .management import DeleteCampaignOperation

        return DeleteCampaignOperation(self)

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def post_campaigns(self, call: Call, account_id: str) -> Exchange:
        """Send one campaign query without returning provider error text or secrets."""
        return await self._request(
            call,
            "POST",
            CAMPAIGNS_PATH,
            account_id,
            {"AccountId": account_id, "CampaignType": ALL_CAMPAIGN_TYPES},
        )

    async def _request(
        self, call: Call, method: str, path: str, account_id: str, payload: object
    ) -> Exchange:
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return Exchange(error="credential")
        except Exception:
            return Exchange(error="refresh")
        try:
            access_token = credentials.access_token.reveal()
            developer_token = credentials.developer_token.reveal()
        except (ValueError, AttributeError):
            return Exchange(error="credential")
        if not is_header_safe_credential(access_token) or not is_header_safe_credential(developer_token):
            return Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                content=json.dumps(payload, allow_nan=False),
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + access_token,
                    "DeveloperToken": developer_token,
                    "CustomerId": self.customer_id,
                    "CustomerAccountId": account_id,
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if access_token.encode() in body or developer_token.encode() in body:
                return Exchange(response.status_code, error="credential")
            return Exchange(response.status_code, body, retry_after, read_error)
        finally:
            await response.aclose()
