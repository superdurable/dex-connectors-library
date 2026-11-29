# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bitbucket connection and project credential binding."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated.connection import (
    Connection as Connection,
)
from ._generated.connection import _decode_config, _ProjectCredentialSource
from ._generated.connection import (
    new_connection as new_connection,
)
from ._generated.connection import (
    new_connection_with_operations as new_connection_with_operations,
)
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import LIST_PULL_REQUESTS_DEFINITION as LIST_PULL_REQUESTS_DEFINITION
from .client import LIST_REPOSITORIES_DEFINITION as LIST_REPOSITORIES_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import ListPullRequestsInput as ListPullRequestsInput
from .models import ListRepositoriesInput as ListRepositoriesInput
from .models import PullRequestPage as PullRequestPage
from .models import RepositoryPage as RepositoryPage

Connection.__doc__ = "Nonserializable Bitbucket operation bindings for a named project connection."

new_connection.__doc__ = "Bind a client to an explicit logical connection reference."
new_connection_with_operations.__doc__ = (
    "Bind mock operations to the same connection identity as the real provider."
)


def new_project_connection(
    project: LoadedProject,
    connection_name: str,
    http_client: httpx.AsyncClient | None = None,
    *,
    webhook_secret: SecretString | None = None,
) -> Connection:
    """Open a project connection. Supply its webhook signing secret separately from its API access token."""
    if project is None:
        raise ValueError("Bitbucket connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    entries = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(entries) != 1 or entries[0].provider != CONNECTOR_ID:
        raise ValueError("Bitbucket project connection is missing, duplicated, or has the wrong provider")
    credentials = _ProjectCredentialSource(project, ConnectionKey(CONNECTOR_ID, connection_name))
    client = Client(
        _decode_config(entries[0].configuration), credentials, http_client, webhook_secret=webhook_secret
    )
    return new_connection(client, reference)
