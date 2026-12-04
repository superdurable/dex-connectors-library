# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Deel contract listing Flow using listContracts."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.deel import (
    Connection,
    ContractPage,
    ListContractsInput,
    new_list_contracts_step,
)

FLOW_TYPE = "DeelContractListingPython"
CONNECTION_NAME = "deel"
_CALL_STEP_TYPE = "ListDeelContracts"
_RESULT = dex.Attribute("deel-contract-page", ContractPage)


@dataclass
class ContractListingRequest:
    """List one page, optionally continuing from an earlier result."""

    cursor: str = ""
    limit: int = 0


def map_to_operation_input(request: ContractListingRequest) -> ListContractsInput:
    """Pass the previous page cursor to Deel."""
    return ListContractsInput(request.cursor, request.limit)


# dex:group group-id:deel group-label:"Deel"
# dex:explanation text:"Start the Deel request."
class _StartRequest(dex.Step[ContractListingRequest]):
    def get_step_type(self) -> str:
        return "StartDeelListing"

    def execute(self, context: dex.Context, input: ContractListingRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListDeelContracts"), input)


# dex:group group-id:deel group-label:"Deel"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[ContractPage]]):
    def get_step_type(self) -> str:
        return "ReturnContractPage"

    def execute(self, context: dex.Context, input: QueryResult[ContractPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ContractListingFlow(dex.Flow[ContractListingRequest]):
    """List one contract page through the static deel connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("contract listing requires the static deel connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_contracts_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ContractListingRequest,
            annotations={
                "groupId": "deel",
                "groupLabel": "Deel",
                "explanation": "List one contract page from the connected Deel account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "DeelContractListingPython"

    def get_steps(self) -> dex.StepList[ContractListingRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
