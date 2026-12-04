# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Netlify Flow using the deleteSite Mutation."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.netlify import (
    Connection,
    DeletedSite,
    DeleteSiteInput,
    new_delete_site_step,
)

FLOW_TYPE = "NetlifyDeleteSitePython"
CONNECTION_NAME = "netlify"
_CALL_STEP_TYPE = "CallDeleteSite"
_RESULT = dex.Attribute("netlify-python-delete-site", DeletedSite)


@dataclass(frozen=True, slots=True)
class DeleteSiteRequest:
    """Delete the Netlify site identified by the request."""

    site_id: str = field(default="", metadata={"dex_json_name": "siteId"})


def map_to_operation_input(request: DeleteSiteRequest) -> DeleteSiteInput:
    """Map the Flow input to the connector Mutation."""
    return DeleteSiteInput(site_id=request.site_id)


# dex:group group-id:netlify group-label:"Netlify"
# dex:explanation text:"Start the Netlify request."
class _StartRequest(dex.Step[DeleteSiteRequest]):
    def get_step_type(self) -> str:
        return "StartDeleteSite"

    def execute(self, context: dex.Context, input: DeleteSiteRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallDeleteSite"), input)


# dex:group group-id:netlify group-label:"Netlify"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[MutationResult[DeletedSite]]):
    def get_step_type(self) -> str:
        return "CompleteDeleteSite"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSite]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class DeleteSiteFlow(dex.Flow[DeleteSiteRequest]):
    """Run one deleteSite operation through the static netlify connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the Netlify Flow requires the static netlify connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_delete_site_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=DeleteSiteRequest,
            annotations={
                "groupId": "netlify",
                "groupLabel": "Netlify",
                "explanation": "Delete the Netlify site identified by the request.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "NetlifyDeleteSitePython"

    def get_steps(self) -> dex.StepList[DeleteSiteRequest]:
        """Register the start, provider operation, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
