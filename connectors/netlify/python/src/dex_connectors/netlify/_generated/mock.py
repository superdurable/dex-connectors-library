# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelDeployInput, DeleteSiteInput, DeletedSite, Deploy, DeploysPage, GetDeployInput, GetSiteInput, ListDeploysInput, ListSitesInput, Site, SitesPage
from .definitions import CONNECTOR_ID, CANCELLED, CANCEL_DEPLOY_DEFINITION, DEFECT, DELETED, DELETE_SITE_DEFINITION, FOUND, GET_DEPLOY_DEFINITION, GET_SITE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DEPLOYS_DEFINITION, LIST_SITES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_sites_listed(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sites_listed, '__module__', "dex_connectors.netlify.netlifymock")

def list_sites_provider_rejected(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sites_provider_rejected, '__module__', "dex_connectors.netlify.netlifymock")

def list_sites_invalid_response(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sites_invalid_response, '__module__', "dex_connectors.netlify.netlifymock")

def list_sites_defect(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sites_defect, '__module__', "dex_connectors.netlify.netlifymock")

def list_sites_retry(failure: Failure, after_seconds: float = 0) -> Case[SitesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sites_retry, '__module__', "dex_connectors.netlify.netlifymock")

def list_sites_listed_default() -> Case[SitesPage]:
    return Case.branch_result(LISTED, SitesPage(sites=(Site(id='site-meridian', name='meridian-web', url='https://meridian.netlify.app', admin_url='https://app.netlify.com/sites/meridian-web'),)))

setattr(list_sites_listed_default, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_listed(value: DeploysPage, failure: Failure | None = None) -> Case[DeploysPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_deploys_listed, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_not_found(value: DeploysPage, failure: Failure | None = None) -> Case[DeploysPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_deploys_not_found, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_provider_rejected(value: DeploysPage, failure: Failure | None = None) -> Case[DeploysPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_deploys_provider_rejected, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_invalid_response(value: DeploysPage, failure: Failure | None = None) -> Case[DeploysPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_deploys_invalid_response, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_defect(value: DeploysPage, failure: Failure | None = None) -> Case[DeploysPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_deploys_defect, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_retry(failure: Failure, after_seconds: float = 0) -> Case[DeploysPage]:
    return Case.retry(failure, after_seconds)

setattr(list_deploys_retry, '__module__', "dex_connectors.netlify.netlifymock")

def list_deploys_listed_default() -> Case[DeploysPage]:
    return Case.branch_result(LISTED, DeploysPage(deploys=(Deploy(id='deploy-meridian', site_id='site-meridian', state='ready', url='https://meridian.netlify.app'),)))

setattr(list_deploys_listed_default, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_found(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_site_found, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_not_found(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_site_not_found, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_provider_rejected(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_site_provider_rejected, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_invalid_response(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_site_invalid_response, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_defect(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_site_defect, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_retry(failure: Failure, after_seconds: float = 0) -> Case[Site]:
    return Case.retry(failure, after_seconds)

setattr(get_site_retry, '__module__', "dex_connectors.netlify.netlifymock")

def get_site_found_default() -> Case[Site]:
    return Case.branch_result(FOUND, Site(id='site-meridian', name='meridian-web', url='https://meridian.netlify.app'))

setattr(get_site_found_default, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_found(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_deploy_found, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_not_found(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_deploy_not_found, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_provider_rejected(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_deploy_provider_rejected, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_invalid_response(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_deploy_invalid_response, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_defect(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_deploy_defect, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_retry(failure: Failure, after_seconds: float = 0) -> Case[Deploy]:
    return Case.retry(failure, after_seconds)

setattr(get_deploy_retry, '__module__', "dex_connectors.netlify.netlifymock")

def get_deploy_found_default() -> Case[Deploy]:
    return Case.branch_result(FOUND, Deploy(id='deploy-meridian', site_id='site-meridian', state='ready'))

setattr(get_deploy_found_default, '__module__', "dex_connectors.netlify.netlifymock")

def delete_site_deleted(value: DeletedSite, failure: Failure | None = None) -> Case[DeletedSite]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_site_deleted, '__module__', "dex_connectors.netlify.netlifymock")

def delete_site_not_found(value: DeletedSite, failure: Failure | None = None) -> Case[DeletedSite]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_site_not_found, '__module__', "dex_connectors.netlify.netlifymock")

def delete_site_provider_rejected(value: DeletedSite, failure: Failure | None = None) -> Case[DeletedSite]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_site_provider_rejected, '__module__', "dex_connectors.netlify.netlifymock")

def delete_site_defect(value: DeletedSite, failure: Failure | None = None) -> Case[DeletedSite]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_site_defect, '__module__', "dex_connectors.netlify.netlifymock")

def delete_site_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSite]:
    return Case.retry(failure, after_seconds)

setattr(delete_site_retry, '__module__', "dex_connectors.netlify.netlifymock")

def delete_site_deleted_default() -> Case[DeletedSite]:
    return Case.branch_result(DELETED, DeletedSite(site_id='site-meridian'))

setattr(delete_site_deleted_default, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_cancelled(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_deploy_cancelled, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_not_found(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_deploy_not_found, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_provider_rejected(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_deploy_provider_rejected, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_invalid_response(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_deploy_invalid_response, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_defect(value: Deploy, failure: Failure | None = None) -> Case[Deploy]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_deploy_defect, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_retry(failure: Failure, after_seconds: float = 0) -> Case[Deploy]:
    return Case.retry(failure, after_seconds)

setattr(cancel_deploy_retry, '__module__', "dex_connectors.netlify.netlifymock")

def cancel_deploy_cancelled_default() -> Case[Deploy]:
    return Case.branch_result(CANCELLED, Deploy(id='deploy-meridian', site_id='site-meridian', state='cancelled'))

setattr(cancel_deploy_cancelled_default, '__module__', "dex_connectors.netlify.netlifymock")


class Mock:

    def __init__(self, connection_name: str = "netlify") -> None:
        self.list_sites_script: Query[ListSitesInput, SitesPage] = Query(LIST_SITES_DEFINITION)
        self.list_sites_script.default(list_sites_listed_default())
        self.list_deploys_script: Query[ListDeploysInput, DeploysPage] = Query(LIST_DEPLOYS_DEFINITION)
        self.list_deploys_script.default(list_deploys_listed_default())
        self.get_site_script: Query[GetSiteInput, Site] = Query(GET_SITE_DEFINITION)
        self.get_site_script.default(get_site_found_default())
        self.get_deploy_script: Query[GetDeployInput, Deploy] = Query(GET_DEPLOY_DEFINITION)
        self.get_deploy_script.default(get_deploy_found_default())
        self.delete_site_script: Mutation[DeleteSiteInput, DeletedSite] = Mutation(DELETE_SITE_DEFINITION)
        self.delete_site_script.default(delete_site_deleted_default())
        self.cancel_deploy_script: Mutation[CancelDeployInput, Deploy] = Mutation(CANCEL_DEPLOY_DEFINITION)
        self.cancel_deploy_script.default(cancel_deploy_cancelled_default())
        self._connection = new_connection_with_operations(
            list_sites=self.list_sites_script,
            list_deploys=self.list_deploys_script,
            get_site=self.get_site_script,
            get_deploy=self.get_deploy_script,
            delete_site=self.delete_site_script,
            cancel_deploy=self.cancel_deploy_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.netlify.netlifymock")

__all__ = [
    "Mock",
    "list_sites_listed",
    "list_sites_provider_rejected",
    "list_sites_invalid_response",
    "list_sites_defect",
    "list_sites_retry",
    "list_sites_listed_default",
    "list_deploys_listed",
    "list_deploys_not_found",
    "list_deploys_provider_rejected",
    "list_deploys_invalid_response",
    "list_deploys_defect",
    "list_deploys_retry",
    "list_deploys_listed_default",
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
