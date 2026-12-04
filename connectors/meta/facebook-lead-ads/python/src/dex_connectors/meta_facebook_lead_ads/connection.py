# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Named Facebook Lead Ads connections for provider clients and injected queries."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import connection as generated
from ._generated.definitions import (
    CONNECTOR_ID,
    GET_LEAD_DEFINITION,
    LIST_LEAD_FORMS_DEFINITION,
    LIST_LEADS_DEFINITION,
)
from .client import Client
from .models import GetLeadInput, LeadFormsPage, LeadMetadata, LeadsPage, ListLeadFormsInput, ListLeadsInput


class Connection:
    """Bind queries to the named Facebook Lead Ads connection outside Flow state."""

    __slots__ = ("reference", "_client", "_list_lead_forms", "_get_lead", "_list_leads")

    def __init__(
        self,
        reference: ConnectionRef,
        list_lead_forms: Query[ListLeadFormsInput, LeadFormsPage],
        get_lead: Query[GetLeadInput, LeadMetadata],
        client: Client | None = None,
        *,
        list_leads: Query[ListLeadsInput, LeadsPage] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_lead_forms is None or get_lead is None:
            raise ValueError("Facebook Lead Ads connection provider and operations are required")
        if list_lead_forms.definition().operation != LIST_LEAD_FORMS_DEFINITION.operation:
            raise ValueError("Facebook Lead Ads connection operation identity differs")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Facebook Lead Ads connection operation identity differs")
        if list_leads is not None and list_leads.definition().operation != LIST_LEADS_DEFINITION.operation:
            raise ValueError("Facebook Lead Ads connection operation identity differs")
        self.reference = reference
        self._client = client
        self._list_lead_forms = list_lead_forms
        self._get_lead = get_lead
        self._list_leads = list_leads

    def list_lead_forms(self) -> Query[ListLeadFormsInput, LeadFormsPage]:
        """Return the bound list lead forms query."""
        return self._list_lead_forms

    def get_lead(self) -> Query[GetLeadInput, LeadMetadata]:
        """Return the bound get lead query."""
        return self._get_lead

    def list_leads(self) -> Query[ListLeadsInput, LeadsPage]:
        """Return the bound list leads query."""
        if self._list_leads is None:
            raise ValueError("Supply list_leads to bind this Step")
        return self._list_leads

    async def aclose(self) -> None:
        """Close the bound client transport after Worker shutdown."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "meta_facebook_lead_ads.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Facebook Lead Ads connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all provider queries and close their transport with the connection."""
    if client is None:
        raise ValueError("Facebook Lead Ads client is required")
    return Connection(
        reference, client.list_lead_forms(), client.get_lead(), client, list_leads=client.list_leads()
    )


def new_connection_with_operations(
    list_lead_forms: Query[ListLeadFormsInput, LeadFormsPage],
    get_lead: Query[GetLeadInput, LeadMetadata],
    reference: ConnectionRef,
    *,
    list_leads: Query[ListLeadsInput, LeadsPage] | None = None,
) -> Connection:
    """Bind supplied queries while preserving existing positional bindings."""
    return Connection(reference, list_lead_forms, get_lead, list_leads=list_leads)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind the named project's renewable credential source to all provider queries."""
    bound = generated.new_project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.list_lead_forms(),
        bound.get_lead(),
        bound._client,
        list_leads=bound.list_leads(),
    )
