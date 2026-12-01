# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Failure as Failure
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import cancel_deploy_cancelled as cancel_deploy_cancelled
from .._generated.mock import cancel_deploy_cancelled_default as cancel_deploy_cancelled_default
from .._generated.mock import cancel_deploy_defect as cancel_deploy_defect
from .._generated.mock import cancel_deploy_invalid_response as cancel_deploy_invalid_response
from .._generated.mock import cancel_deploy_not_found as cancel_deploy_not_found
from .._generated.mock import cancel_deploy_provider_rejected as cancel_deploy_provider_rejected
from .._generated.mock import cancel_deploy_retry as cancel_deploy_retry
from .._generated.mock import delete_site_defect as delete_site_defect
from .._generated.mock import delete_site_deleted as delete_site_deleted
from .._generated.mock import delete_site_deleted_default as delete_site_deleted_default
from .._generated.mock import delete_site_not_found as delete_site_not_found
from .._generated.mock import delete_site_provider_rejected as delete_site_provider_rejected
from .._generated.mock import delete_site_retry as delete_site_retry
from .._generated.mock import get_deploy_defect as get_deploy_defect
from .._generated.mock import get_deploy_found as get_deploy_found
from .._generated.mock import get_deploy_found_default as get_deploy_found_default
from .._generated.mock import get_deploy_invalid_response as get_deploy_invalid_response
from .._generated.mock import get_deploy_not_found as get_deploy_not_found
from .._generated.mock import get_deploy_provider_rejected as get_deploy_provider_rejected
from .._generated.mock import get_deploy_retry as get_deploy_retry
from .._generated.mock import get_site_defect as get_site_defect
from .._generated.mock import get_site_found as get_site_found
from .._generated.mock import get_site_found_default as get_site_found_default
from .._generated.mock import get_site_invalid_response as get_site_invalid_response
from .._generated.mock import get_site_not_found as get_site_not_found
from .._generated.mock import get_site_provider_rejected as get_site_provider_rejected
from .._generated.mock import get_site_retry as get_site_retry
from .._generated.mock import list_deploys_listed as list_deploys_listed
from .._generated.mock import list_deploys_listed_default as list_deploys_listed_default
from .._generated.mock import list_deploys_not_found as list_deploys_not_found
from .._generated.mock import list_sites_listed as list_sites_listed
from .._generated.mock import list_sites_listed_default as list_sites_listed_default
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import LIST_DEPLOYS_DEFINITION as LIST_DEPLOYS_DEFINITION
from ..client import LIST_SITES_DEFINITION as LIST_SITES_DEFINITION
from ..client import LISTED as LISTED
from ..client import NOT_FOUND as NOT_FOUND
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import Deploy as Deploy
from ..models import DeploysPage as DeploysPage
from ..models import ListDeploysInput as ListDeploysInput
from ..models import ListSitesInput as ListSitesInput
from ..models import Site as Site
from ..models import SitesPage as SitesPage

__all__ = [
    "Mock",
    "list_sites_listed",
    "list_sites_listed_default",
    "list_deploys_listed",
    "list_deploys_not_found",
    "list_deploys_listed_default",
]

Mock.__doc__ = "Script Netlify Queries, defaulting to their manifest answers."

list_sites_listed.__doc__ = "Script the successful listed route."
list_sites_listed_default.__doc__ = "Return the manifest's listSites listedDefault answer."
list_deploys_listed.__doc__ = "Script the successful listed route."
list_deploys_not_found.__doc__ = "Script a missing or inaccessible site."
list_deploys_listed_default.__doc__ = "Return the manifest's listDeploys listedDefault answer."


__all__ += [
    "get_site_found",
    "get_site_not_found",
    "get_site_provider_rejected",
    "get_site_invalid_response",
    "get_site_defect",
    "get_site_retry",
    "get_site_found_default",
    "get_deploy_found",
    "get_deploy_not_found",
    "get_deploy_provider_rejected",
    "get_deploy_invalid_response",
    "get_deploy_defect",
    "get_deploy_retry",
    "get_deploy_found_default",
    "delete_site_deleted",
    "delete_site_not_found",
    "delete_site_provider_rejected",
    "delete_site_defect",
    "delete_site_retry",
    "delete_site_deleted_default",
    "cancel_deploy_cancelled",
    "cancel_deploy_not_found",
    "cancel_deploy_provider_rejected",
    "cancel_deploy_invalid_response",
    "cancel_deploy_defect",
    "cancel_deploy_retry",
    "cancel_deploy_cancelled_default",
]
