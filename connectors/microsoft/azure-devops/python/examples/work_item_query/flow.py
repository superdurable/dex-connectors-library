# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable AzureDevOps work item query Flow using the queryWorkItems Query."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.microsoft_azure_devops import (
    Connection,
    QueryWorkItemsInput,
    WorkItemIDs,
    new_query_work_items_step,
)

FLOW_TYPE = "AzureDevOpsWorkItemQuery"
CONNECTION_NAME = "azure-devops"
_CALL_STEP_TYPE = "CallQueryWorkItems"
_RESULT = dex.Attribute("azure-devops-work-item-ids", WorkItemIDs)


@dataclass(frozen=True)
class WorkItemQueryRequest:
    """Flow input for a single Azure DevOps query."""

    project: str
    wiql: str
    top: int = 20


def map_to_operation_input(request: WorkItemQueryRequest) -> QueryWorkItemsInput:
    """Map the Flow request to the provider query."""
    return QueryWorkItemsInput(project=request.project, wiql=request.wiql, top=request.top)


# dex:group group-id:azure-devops group-label:"Azure DevOps"
# dex:explanation text:"Start the Azure DevOps request."
class _StartRequest(dex.Step[WorkItemQueryRequest]):
    def get_step_type(self) -> str:
        return "StartQueryWorkItems"

    def execute(self, context: dex.Context, input: WorkItemQueryRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallQueryWorkItems"), input)


# dex:group group-id:azure-devops group-label:"Azure DevOps"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[WorkItemIDs]]):
    def get_step_type(self) -> str:
        return "CompleteQueryWorkItems"

    def execute(self, context: dex.Context, input: QueryResult[WorkItemIDs]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class WorkItemQueryFlow(dex.Flow[WorkItemQueryRequest]):
    """Run one queryWorkItems read through the static azure-devops connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("work item query requires the static azure-devops connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_query_work_items_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=WorkItemQueryRequest,
            annotations={
                "groupId": "azure-devops",
                "groupLabel": "Azure DevOps",
                "explanation": "Return matching work item IDs in WIQL result order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "AzureDevOpsWorkItemQuery"

    def get_steps(self) -> dex.StepList[WorkItemQueryRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
