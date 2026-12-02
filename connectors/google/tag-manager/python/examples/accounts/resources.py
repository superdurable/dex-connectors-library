# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Tag Manager resource inspection Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_tag_manager import (
    Connection,
    ListChildResourcesInput,
    ResourcePathInput,
    TagManagerResource,
    TagManagerResourcesPage,
    new_get_account_step,
    new_get_container_step,
    new_get_environment_step,
    new_get_folder_step,
    new_get_tag_step,
    new_get_template_step,
    new_get_trigger_step,
    new_get_variable_step,
    new_get_version_step,
    new_get_workspace_step,
    new_list_environments_step,
    new_list_folders_step,
    new_list_templates_step,
    new_list_triggers_step,
    new_list_variables_step,
    new_list_workspaces_step,
)

CONNECTION_NAME = "google-tag-manager"


# dex:group group-id:tag-manager group-label:"Google Tag Manager"
# dex:explanation text:"Return the projected resource result."
class _ReturnResource(dex.Step[QueryResult[TagManagerResource]]):
    def get_step_type(self) -> str:
        return "TagManagerReturnResource"

    def execute(self, context: dex.Context, input: QueryResult[TagManagerResource]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:tag-manager group-label:"Google Tag Manager"
# dex:explanation text:"Return the projected resource result."
class _ReturnResourcePage(dex.Step[QueryResult[TagManagerResourcesPage]]):
    def get_step_type(self) -> str:
        return "TagManagerReturnResourcePage"

    def execute(self, context: dex.Context, input: QueryResult[TagManagerResourcesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAccountFlow(dex.Flow[ResourcePathInput]):
    """Read one account by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_account_step(
            step_type="TagManagerGetAccount",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one account by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetAccountPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetContainerFlow(dex.Flow[ResourcePathInput]):
    """Read one container by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_container_step(
            step_type="TagManagerGetContainer",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one container by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetContainerPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class ListWorkspacesFlow(dex.Flow[ListChildResourcesInput]):
    """List workspaces under the supplied parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResourcePage()
        self._operation = new_list_workspaces_step(
            step_type="TagManagerListWorkspaces",
            step_input_type=ListChildResourcesInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "List workspaces under the supplied parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerListWorkspacesPython"

    def get_steps(self) -> dex.StepList[ListChildResourcesInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetWorkspaceFlow(dex.Flow[ResourcePathInput]):
    """Read one workspace by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_workspace_step(
            step_type="TagManagerGetWorkspace",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one workspace by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetWorkspacePython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetTagFlow(dex.Flow[ResourcePathInput]):
    """Read one tag by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_tag_step(
            step_type="TagManagerGetTag",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one tag by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetTagPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class ListTriggersFlow(dex.Flow[ListChildResourcesInput]):
    """List triggers under the supplied parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResourcePage()
        self._operation = new_list_triggers_step(
            step_type="TagManagerListTriggers",
            step_input_type=ListChildResourcesInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "List triggers under the supplied parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerListTriggersPython"

    def get_steps(self) -> dex.StepList[ListChildResourcesInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetTriggerFlow(dex.Flow[ResourcePathInput]):
    """Read one trigger by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_trigger_step(
            step_type="TagManagerGetTrigger",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one trigger by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetTriggerPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class ListVariablesFlow(dex.Flow[ListChildResourcesInput]):
    """List variables under the supplied parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResourcePage()
        self._operation = new_list_variables_step(
            step_type="TagManagerListVariables",
            step_input_type=ListChildResourcesInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "List variables under the supplied parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerListVariablesPython"

    def get_steps(self) -> dex.StepList[ListChildResourcesInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetVariableFlow(dex.Flow[ResourcePathInput]):
    """Read one variable by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_variable_step(
            step_type="TagManagerGetVariable",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one variable by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetVariablePython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class ListFoldersFlow(dex.Flow[ListChildResourcesInput]):
    """List folders under the supplied parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResourcePage()
        self._operation = new_list_folders_step(
            step_type="TagManagerListFolders",
            step_input_type=ListChildResourcesInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "List folders under the supplied parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerListFoldersPython"

    def get_steps(self) -> dex.StepList[ListChildResourcesInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetFolderFlow(dex.Flow[ResourcePathInput]):
    """Read one folder by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_folder_step(
            step_type="TagManagerGetFolder",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one folder by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetFolderPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class ListTemplatesFlow(dex.Flow[ListChildResourcesInput]):
    """List templates under the supplied parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResourcePage()
        self._operation = new_list_templates_step(
            step_type="TagManagerListTemplates",
            step_input_type=ListChildResourcesInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "List templates under the supplied parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerListTemplatesPython"

    def get_steps(self) -> dex.StepList[ListChildResourcesInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetTemplateFlow(dex.Flow[ResourcePathInput]):
    """Read one template by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_template_step(
            step_type="TagManagerGetTemplate",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one template by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetTemplatePython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class ListEnvironmentsFlow(dex.Flow[ListChildResourcesInput]):
    """List environments under the supplied parent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResourcePage()
        self._operation = new_list_environments_step(
            step_type="TagManagerListEnvironments",
            step_input_type=ListChildResourcesInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "List environments under the supplied parent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerListEnvironmentsPython"

    def get_steps(self) -> dex.StepList[ListChildResourcesInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetEnvironmentFlow(dex.Flow[ResourcePathInput]):
    """Read one environment by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_environment_step(
            step_type="TagManagerGetEnvironment",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one environment by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetEnvironmentPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


class GetVersionFlow(dex.Flow[ResourcePathInput]):
    """Read one version by its API path."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static Tag Manager connection."""
        self._complete = _ReturnResource()
        self._operation = new_get_version_step(
            step_type="TagManagerGetVersion",
            step_input_type=ResourcePathInput,
            annotations={
                "groupId": "tag-manager",
                "groupLabel": "Google Tag Manager",
                "explanation": "Read one version by its API path.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered example Flow type."""
        return "TagManagerGetVersionPython"

    def get_steps(self) -> dex.StepList[ResourcePathInput]:
        """Run the query and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)


def resource_flows(
    connection: Connection,
) -> list[dex.Flow[ResourcePathInput] | dex.Flow[ListChildResourcesInput]]:
    """Bind the resource inspection examples to one connection."""
    return [
        GetAccountFlow(connection),
        GetContainerFlow(connection),
        ListWorkspacesFlow(connection),
        GetWorkspaceFlow(connection),
        GetTagFlow(connection),
        ListTriggersFlow(connection),
        GetTriggerFlow(connection),
        ListVariablesFlow(connection),
        GetVariableFlow(connection),
        ListFoldersFlow(connection),
        GetFolderFlow(connection),
        ListTemplatesFlow(connection),
        GetTemplateFlow(connection),
        ListEnvironmentsFlow(connection),
        GetEnvironmentFlow(connection),
        GetVersionFlow(connection),
    ]
