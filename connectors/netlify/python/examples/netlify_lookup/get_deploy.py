# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Netlify Flow using the getDeploy Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.netlify import (
    Connection,
    Deploy,
    GetDeployInput,
    new_get_deploy_step,
)

FLOW_TYPE = "NetlifyGetDeployPython"
CONNECTION_NAME = "netlify"
_CALL_STEP_TYPE = "CallGetDeploy"
_RESULT = dex.Attribute("netlify-python-get-deploy", Deploy)


@dataclass(frozen=True, slots=True)
class GetDeployRequest:
    """Read a deploy belonging to the selected Netlify site."""

    site_id: str = field(default="", metadata={"dex_json_name": "siteId"})
    deploy_id: str = field(default="", metadata={"dex_json_name": "deployId"})


def map_to_operation_input(request: GetDeployRequest) -> GetDeployInput:
    """Map the Flow input to the connector Query."""
    return GetDeployInput(site_id=request.site_id, deploy_id=request.deploy_id)


# dex:group group-id:netlify group-label:"Netlify"
# dex:explanation text:"Start the Netlify request."
class _StartRequest(dex.Step[GetDeployRequest]):
    def get_step_type(self) -> str:
        return "StartGetDeploy"

    def execute(self, context: dex.Context, input: GetDeployRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetDeploy"), input)


# dex:group group-id:netlify group-label:"Netlify"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[Deploy]]):
    def get_step_type(self) -> str:
        return "CompleteGetDeploy"

    def execute(self, context: dex.Context, input: QueryResult[Deploy]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetDeployFlow(dex.Flow[GetDeployRequest]):
    """Run one getDeploy operation through the static netlify connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the Netlify Flow requires the static netlify connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_deploy_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=GetDeployRequest,
            annotations={
                "groupId": "netlify",
                "groupLabel": "Netlify",
                "explanation": "Read a deploy belonging to the selected Netlify site.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "NetlifyGetDeployPython"

    def get_steps(self) -> dex.StepList[GetDeployRequest]:
        """Register the start, provider operation, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
