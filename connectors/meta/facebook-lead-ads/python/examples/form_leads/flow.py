# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Facebook Lead Ads form lead listing Flow using the listLeads Query."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meta_facebook_lead_ads import (
    Connection,
    LeadsPage,
    ListLeadsInput,
    new_list_leads_step,
)

FLOW_TYPE = "FacebookFormLeads"
CONNECTION_NAME = "facebook-lead-ads"
_CALL_STEP_TYPE = "CallListLeads"
_RESULT = dex.Attribute("facebook-lead-ads-leads-page", LeadsPage)


@dataclass(frozen=True)
class FormLeadsRequest:
    """Flow input for a single Facebook Lead Ads query."""

    form_id: str
    after: str = ""


def map_to_operation_input(request: FormLeadsRequest) -> ListLeadsInput:
    """Map the Flow request to the provider query."""
    return ListLeadsInput(form_id=request.form_id, after=request.after)


# dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
# dex:explanation text:"Start the Facebook Lead Ads request."
class _StartRequest(dex.Step[FormLeadsRequest]):
    def get_step_type(self) -> str:
        return "StartListLeads"

    def execute(self, context: dex.Context, input: FormLeadsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListLeads"), input)


# dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[LeadsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListLeads"

    def execute(self, context: dex.Context, input: QueryResult[LeadsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class FormLeadsFlow(dex.Flow[FormLeadsRequest]):
    """Run one listLeads read through the static facebook-lead-ads connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the form lead listing requires the static facebook-lead-ads connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_leads_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=FormLeadsRequest,
            annotations={
                "groupId": "facebook-lead-ads",
                "groupLabel": "Facebook Lead Ads",
                "explanation": "Read one page of lead IDs, form IDs, ad IDs, and creation times.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "FacebookFormLeads"

    def get_steps(self) -> dex.StepList[FormLeadsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
