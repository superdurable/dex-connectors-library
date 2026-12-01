# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Netlify Flow using the cancelDeploy Mutation."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.netlify import (
    CancelDeployInput,
    Connection,
    Deploy,
    new_cancel_deploy_step,
)

FLOW_TYPE = "NetlifyCancelDeployPython"
CONNECTION_NAME = "netlify"
_CALL_STEP_TYPE = "CallCancelDeploy"
_RESULT = dex.Attribute("netlify-python-cancel-deploy", Deploy)


@dataclass(frozen=True, slots=True)
class CancelDeployRequest:
    """Cancel the Netlify deploy identified by the request."""

    deploy_id: str = field(default="", metadata={"dex_json_name": "deployId"})


def map_to_operation_input(request: CancelDeployRequest) -> CancelDeployInput:
    """Map the Flow input to the connector Mutation."""
    return CancelDeployInput(deploy_id=request.deploy_id)


# dex:group group-id:netlify group-label:"Netlify"
# dex:explanation text:"Start the Netlify request."
class _StartRequest(dex.Step[CancelDeployRequest]):
    def get_step_type(self) -> str:
        return "StartCancelDeploy"

    def execute(self, context: dex.Context, input: CancelDeployRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallCancelDeploy"), input)


# dex:group group-id:netlify group-label:"Netlify"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[MutationResult[Deploy]]):
    def get_step_type(self) -> str:
        return "CompleteCancelDeploy"

    def execute(self, context: dex.Context, input: MutationResult[Deploy]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class CancelDeployFlow(dex.Flow[CancelDeployRequest]):
    """Run one cancelDeploy operation through the static netlify connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the Netlify Flow requires the static netlify connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_cancel_deploy_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=CancelDeployRequest,
            annotations={
                "groupId": "netlify",
                "groupLabel": "Netlify",
                "explanation": "Cancel the Netlify deploy identified by the request.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            cancelled=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "NetlifyCancelDeployPython"

    def get_steps(self) -> dex.StepList[CancelDeployRequest]:
        """Register the start, provider operation, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
