# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountsPage, ContainersPage, ListAccountsInput, ListChildResourcesInput, ListContainersInput, ListTagsInput, ResourcePathInput, TagManagerAccount, TagManagerContainer, TagManagerResource, TagManagerResourcesPage, TagManagerTag, TagsPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_ACCOUNT_DEFINITION, GET_CONTAINER_DEFINITION, GET_ENVIRONMENT_DEFINITION, GET_FOLDER_DEFINITION, GET_TAG_DEFINITION, GET_TEMPLATE_DEFINITION, GET_TRIGGER_DEFINITION, GET_VARIABLE_DEFINITION, GET_VERSION_DEFINITION, GET_WORKSPACE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_CONTAINERS_DEFINITION, LIST_ENVIRONMENTS_DEFINITION, LIST_FOLDERS_DEFINITION, LIST_TAGS_DEFINITION, LIST_TEMPLATES_DEFINITION, LIST_TRIGGERS_DEFINITION, LIST_VARIABLES_DEFINITION, LIST_WORKSPACES_DEFINITION, PROVIDER_REJECTED

def get_tag_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_tag_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_tag_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_tag_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_tag_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_tag_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_tag_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_tag_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_tag_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_tag_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/tags/42', name='Example tag'))

setattr(get_tag_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_triggers_listed(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_triggers_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_triggers_provider_rejected(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_triggers_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_triggers_invalid_response(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_triggers_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_triggers_defect(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_triggers_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_triggers_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_triggers_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_triggers_listed_default() -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, TagManagerResourcesPage(resources=(TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/triggers/42', name='Example trigger'),), next_page_token=''))

setattr(list_triggers_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_trigger_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_trigger_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_trigger_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_trigger_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_trigger_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_trigger_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_trigger_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_trigger_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_trigger_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_trigger_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_trigger_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/triggers/42', name='Example trigger'))

setattr(get_trigger_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_variables_listed(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_variables_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_variables_provider_rejected(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_variables_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_variables_invalid_response(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_variables_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_variables_defect(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_variables_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_variables_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_variables_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_variables_listed_default() -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, TagManagerResourcesPage(resources=(TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/variables/42', name='Example variable'),), next_page_token=''))

setattr(list_variables_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_variable_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_variable_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_variable_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_variable_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_variable_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_variable_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_variable_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_variable_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_variable_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_variable_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_variable_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/variables/42', name='Example variable'))

setattr(get_variable_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_folders_listed(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_folders_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_folders_provider_rejected(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_folders_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_folders_invalid_response(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_folders_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_folders_defect(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_folders_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_folders_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_folders_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_folders_listed_default() -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, TagManagerResourcesPage(resources=(TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/folders/42', name='Example folder'),), next_page_token=''))

setattr(list_folders_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_folder_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_folder_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_folder_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_folder_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_folder_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_folder_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_folder_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_folder_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_folder_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_folder_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/folders/42', name='Example folder'))

setattr(get_folder_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_templates_listed(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_templates_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_templates_provider_rejected(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_templates_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_templates_invalid_response(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_templates_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_templates_defect(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_templates_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_templates_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_templates_listed_default() -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, TagManagerResourcesPage(resources=(TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/templates/42', name='Example template'),), next_page_token=''))

setattr(list_templates_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_template_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_template_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_template_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_template_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_template_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_template_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_template_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_template_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_template_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_template_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_template_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/workspaces/1/templates/42', name='Example template'))

setattr(get_template_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_environments_listed(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_environments_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_environments_provider_rejected(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_environments_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_environments_invalid_response(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_environments_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_environments_defect(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_environments_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_environments_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_environments_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_environments_listed_default() -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, TagManagerResourcesPage(resources=(TagManagerResource(path='accounts/123456/containers/987654/environments/42', name='Example environment'),), next_page_token=''))

setattr(list_environments_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_environment_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_environment_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_environment_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_environment_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_environment_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_environment_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_environment_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_environment_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_environment_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_environment_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_environment_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/environments/42', name='Example environment'))

setattr(get_environment_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_version_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_version_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_version_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_version_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_version_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_version_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_version_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_version_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_version_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_version_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_version_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/versions/42', name='Example containerVersion'))

setattr(get_version_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_account_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_account_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_account_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_account_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_account_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456', name='Example Account'))

setattr(get_account_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_container_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_container_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_container_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_container_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_container_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_container_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_container_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_container_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_container_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_container_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_container_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/42', name='Example container'))

setattr(get_container_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_workspaces_listed(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_workspaces_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_workspaces_provider_rejected(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_workspaces_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_workspaces_invalid_response(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_workspaces_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_workspaces_defect(value: TagManagerResourcesPage, failure: Failure | None = None) -> Case[TagManagerResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_workspaces_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_workspaces_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_workspaces_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_workspaces_listed_default() -> Case[TagManagerResourcesPage]:
    return Case.branch_result(LISTED, TagManagerResourcesPage(resources=(TagManagerResource(path='accounts/123456/containers/987654/workspaces/42', name='Example workspace'),), next_page_token=''))

setattr(list_workspaces_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_workspace_found(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_workspace_found, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_workspace_provider_rejected(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_workspace_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_workspace_invalid_response(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_workspace_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_workspace_defect(value: TagManagerResource, failure: Failure | None = None) -> Case[TagManagerResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_workspace_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[TagManagerResource]:
    return Case.retry(failure, after_seconds)

setattr(get_workspace_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def get_workspace_found_default() -> Case[TagManagerResource]:
    return Case.branch_result(FOUND, TagManagerResource(path='accounts/123456/containers/987654/workspaces/42', name='Example workspace'))

setattr(get_workspace_found_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_accounts_listed(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_accounts_provider_rejected(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_accounts_invalid_response(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_accounts_defect(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_accounts_listed_default() -> Case[AccountsPage]:
    return Case.branch_result(LISTED, AccountsPage(accounts=(TagManagerAccount(path='accounts/123456', name='Example Account'),), next_page_token=''))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_containers_listed(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_containers_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_containers_provider_rejected(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_containers_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_containers_invalid_response(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_containers_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_containers_defect(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_containers_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_containers_retry(failure: Failure, after_seconds: float = 0) -> Case[ContainersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_containers_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_containers_listed_default() -> Case[ContainersPage]:
    return Case.branch_result(LISTED, ContainersPage(containers=(TagManagerContainer(path='accounts/123456/containers/987654', name='Example Container', public_id='GTM-EXAMPLE'),), next_page_token=''))

setattr(list_containers_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_tags_listed(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tags_listed, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_tags_provider_rejected(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tags_provider_rejected, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_tags_invalid_response(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tags_invalid_response, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_tags_defect(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tags_defect, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_tags_retry(failure: Failure, after_seconds: float = 0) -> Case[TagsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tags_retry, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

def list_tags_listed_default() -> Case[TagsPage]:
    return Case.branch_result(LISTED, TagsPage(tags=(TagManagerTag(path='accounts/123456/containers/987654/workspaces/1/tags/42', name='Analytics Tag', type='gaawe'),), next_page_token=''))

setattr(list_tags_listed_default, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")


class Mock:

    def __init__(self, connection_name: str = "google-tag-manager") -> None:
        self.get_tag_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_TAG_DEFINITION)
        self.get_tag_script.default(get_tag_found_default())
        self.list_triggers_script: Query[ListChildResourcesInput, TagManagerResourcesPage] = Query(LIST_TRIGGERS_DEFINITION)
        self.list_triggers_script.default(list_triggers_listed_default())
        self.get_trigger_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_TRIGGER_DEFINITION)
        self.get_trigger_script.default(get_trigger_found_default())
        self.list_variables_script: Query[ListChildResourcesInput, TagManagerResourcesPage] = Query(LIST_VARIABLES_DEFINITION)
        self.list_variables_script.default(list_variables_listed_default())
        self.get_variable_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_VARIABLE_DEFINITION)
        self.get_variable_script.default(get_variable_found_default())
        self.list_folders_script: Query[ListChildResourcesInput, TagManagerResourcesPage] = Query(LIST_FOLDERS_DEFINITION)
        self.list_folders_script.default(list_folders_listed_default())
        self.get_folder_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_FOLDER_DEFINITION)
        self.get_folder_script.default(get_folder_found_default())
        self.list_templates_script: Query[ListChildResourcesInput, TagManagerResourcesPage] = Query(LIST_TEMPLATES_DEFINITION)
        self.list_templates_script.default(list_templates_listed_default())
        self.get_template_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_TEMPLATE_DEFINITION)
        self.get_template_script.default(get_template_found_default())
        self.list_environments_script: Query[ListChildResourcesInput, TagManagerResourcesPage] = Query(LIST_ENVIRONMENTS_DEFINITION)
        self.list_environments_script.default(list_environments_listed_default())
        self.get_environment_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_ENVIRONMENT_DEFINITION)
        self.get_environment_script.default(get_environment_found_default())
        self.get_version_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_VERSION_DEFINITION)
        self.get_version_script.default(get_version_found_default())
        self.get_account_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self.get_container_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_CONTAINER_DEFINITION)
        self.get_container_script.default(get_container_found_default())
        self.list_workspaces_script: Query[ListChildResourcesInput, TagManagerResourcesPage] = Query(LIST_WORKSPACES_DEFINITION)
        self.list_workspaces_script.default(list_workspaces_listed_default())
        self.get_workspace_script: Query[ResourcePathInput, TagManagerResource] = Query(GET_WORKSPACE_DEFINITION)
        self.get_workspace_script.default(get_workspace_found_default())
        self.list_accounts_script: Query[ListAccountsInput, AccountsPage] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.list_containers_script: Query[ListContainersInput, ContainersPage] = Query(LIST_CONTAINERS_DEFINITION)
        self.list_containers_script.default(list_containers_listed_default())
        self.list_tags_script: Query[ListTagsInput, TagsPage] = Query(LIST_TAGS_DEFINITION)
        self.list_tags_script.default(list_tags_listed_default())
        self._connection = new_connection_with_operations(
            get_tag=self.get_tag_script,
            list_triggers=self.list_triggers_script,
            get_trigger=self.get_trigger_script,
            list_variables=self.list_variables_script,
            get_variable=self.get_variable_script,
            list_folders=self.list_folders_script,
            get_folder=self.get_folder_script,
            list_templates=self.list_templates_script,
            get_template=self.get_template_script,
            list_environments=self.list_environments_script,
            get_environment=self.get_environment_script,
            get_version=self.get_version_script,
            get_account=self.get_account_script,
            get_container=self.get_container_script,
            list_workspaces=self.list_workspaces_script,
            get_workspace=self.get_workspace_script,
            list_accounts=self.list_accounts_script,
            list_containers=self.list_containers_script,
            list_tags=self.list_tags_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_tag_manager.tagmanagermock")

__all__ = [
    "Mock",
    "get_tag_found",
    "get_tag_provider_rejected",
    "get_tag_invalid_response",
    "get_tag_defect",
    "get_tag_retry",
    "get_tag_found_default",
    "list_triggers_listed",
    "list_triggers_provider_rejected",
    "list_triggers_invalid_response",
    "list_triggers_defect",
    "list_triggers_retry",
    "list_triggers_listed_default",
    "get_trigger_found",
    "get_trigger_provider_rejected",
    "get_trigger_invalid_response",
    "get_trigger_defect",
    "get_trigger_retry",
    "get_trigger_found_default",
    "list_variables_listed",
    "list_variables_provider_rejected",
    "list_variables_invalid_response",
    "list_variables_defect",
    "list_variables_retry",
    "list_variables_listed_default",
    "get_variable_found",
    "get_variable_provider_rejected",
    "get_variable_invalid_response",
    "get_variable_defect",
    "get_variable_retry",
    "get_variable_found_default",
    "list_folders_listed",
    "list_folders_provider_rejected",
    "list_folders_invalid_response",
    "list_folders_defect",
    "list_folders_retry",
    "list_folders_listed_default",
    "get_folder_found",
    "get_folder_provider_rejected",
    "get_folder_invalid_response",
    "get_folder_defect",
    "get_folder_retry",
    "get_folder_found_default",
    "list_templates_listed",
    "list_templates_provider_rejected",
    "list_templates_invalid_response",
    "list_templates_defect",
    "list_templates_retry",
    "list_templates_listed_default",
    "get_template_found",
    "get_template_provider_rejected",
    "get_template_invalid_response",
    "get_template_defect",
    "get_template_retry",
    "get_template_found_default",
    "list_environments_listed",
    "list_environments_provider_rejected",
    "list_environments_invalid_response",
    "list_environments_defect",
    "list_environments_retry",
    "list_environments_listed_default",
    "get_environment_found",
    "get_environment_provider_rejected",
    "get_environment_invalid_response",
    "get_environment_defect",
    "get_environment_retry",
    "get_environment_found_default",
    "get_version_found",
    "get_version_provider_rejected",
    "get_version_invalid_response",
    "get_version_defect",
    "get_version_retry",
    "get_version_found_default",
    "get_account_found",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
    "get_container_found",
    "get_container_provider_rejected",
    "get_container_invalid_response",
    "get_container_defect",
    "get_container_retry",
    "get_container_found_default",
    "list_workspaces_listed",
    "list_workspaces_provider_rejected",
    "list_workspaces_invalid_response",
    "list_workspaces_defect",
    "list_workspaces_retry",
    "list_workspaces_listed_default",
    "get_workspace_found",
    "get_workspace_provider_rejected",
    "get_workspace_invalid_response",
    "get_workspace_defect",
    "get_workspace_retry",
    "get_workspace_found_default",
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "list_containers_listed",
    "list_containers_provider_rejected",
    "list_containers_invalid_response",
    "list_containers_defect",
    "list_containers_retry",
    "list_containers_listed_default",
    "list_tags_listed",
    "list_tags_provider_rejected",
    "list_tags_invalid_response",
    "list_tags_defect",
    "list_tags_retry",
    "list_tags_listed_default",
]
