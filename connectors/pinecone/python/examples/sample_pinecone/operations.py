# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinecone read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.pinecone import (
    ClearNamespaceInput,
    Connection,
    DeleteVectorsInput,
    DescribeIndexStatsInput,
    FetchedVectors,
    FetchVectorsInput,
    IndexStats,
    ListVectorIDsInput,
    UpdateVectorInput,
    VectorAction,
    VectorIDPage,
    new_clear_namespace_step,
    new_delete_vectors_step,
    new_describe_index_stats_step,
    new_fetch_vectors_step,
    new_list_vector_ids_step,
    new_update_vector_step,
)

CONNECTION_NAME = "pinecone"


# dex:group group-id:pinecone group-label:"Pinecone"
# dex:explanation text:"Return the fetched result."
class _FetchVectorsCompleted(dex.Step[QueryResult[FetchedVectors]]):
    def get_step_type(self) -> str:
        return "PineconeFetchVectorsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FetchedVectors]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class FetchVectorsFlow(dex.Flow[FetchVectorsInput]):
    """Read selected vector IDs and coordinates."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _FetchVectorsCompleted()
        self._operation = new_fetch_vectors_step(
            step_type="PineconeFetchVectors",
            step_input_type=FetchVectorsInput,
            annotations={
                "groupId": "pinecone",
                "groupLabel": "Pinecone",
                "explanation": "Read selected vector IDs and coordinates.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            fetched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PineconeFetchVectorsPython"

    def get_steps(self) -> dex.StepList[FetchVectorsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pinecone group-label:"Pinecone"
# dex:explanation text:"Return the listed result."
class _ListVectorIDsCompleted(dex.Step[QueryResult[VectorIDPage]]):
    def get_step_type(self) -> str:
        return "PineconeListVectorIDsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[VectorIDPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListVectorIDsFlow(dex.Flow[ListVectorIDsInput]):
    """Read a serverless index ID page."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListVectorIDsCompleted()
        self._operation = new_list_vector_ids_step(
            step_type="PineconeListVectorIDs",
            step_input_type=ListVectorIDsInput,
            annotations={
                "groupId": "pinecone",
                "groupLabel": "Pinecone",
                "explanation": "Read a serverless index ID page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PineconeListVectorIDsPython"

    def get_steps(self) -> dex.StepList[ListVectorIDsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pinecone group-label:"Pinecone"
# dex:explanation text:"Return the described result."
class _DescribeIndexStatsCompleted(dex.Step[QueryResult[IndexStats]]):
    def get_step_type(self) -> str:
        return "PineconeDescribeIndexStatsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[IndexStats]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DescribeIndexStatsFlow(dex.Flow[DescribeIndexStatsInput]):
    """Read the index dimension and vector count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DescribeIndexStatsCompleted()
        self._operation = new_describe_index_stats_step(
            step_type="PineconeDescribeIndexStats",
            step_input_type=DescribeIndexStatsInput,
            annotations={
                "groupId": "pinecone",
                "groupLabel": "Pinecone",
                "explanation": "Read the index dimension and vector count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            described=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PineconeDescribeIndexStatsPython"

    def get_steps(self) -> dex.StepList[DescribeIndexStatsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pinecone group-label:"Pinecone"
# dex:explanation text:"Return the updated result."
class _UpdateVectorCompleted(dex.Step[MutationResult[VectorAction]]):
    def get_step_type(self) -> str:
        return "PineconeUpdateVectorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[VectorAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateVectorFlow(dex.Flow[UpdateVectorInput]):
    """Set vector values or selected metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateVectorCompleted()
        self._operation = new_update_vector_step(
            step_type="PineconeUpdateVector",
            step_input_type=UpdateVectorInput,
            annotations={
                "groupId": "pinecone",
                "groupLabel": "Pinecone",
                "explanation": "Set vector values or selected metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PineconeUpdateVectorPython"

    def get_steps(self) -> dex.StepList[UpdateVectorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pinecone group-label:"Pinecone"
# dex:explanation text:"Return the deleted result."
class _DeleteVectorsCompleted(dex.Step[MutationResult[VectorAction]]):
    def get_step_type(self) -> str:
        return "PineconeDeleteVectorsCompleted"

    def execute(self, context: dex.Context, input: MutationResult[VectorAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteVectorsFlow(dex.Flow[DeleteVectorsInput]):
    """Delete selected IDs in a namespace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteVectorsCompleted()
        self._operation = new_delete_vectors_step(
            step_type="PineconeDeleteVectors",
            step_input_type=DeleteVectorsInput,
            annotations={
                "groupId": "pinecone",
                "groupLabel": "Pinecone",
                "explanation": "Delete selected IDs in a namespace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PineconeDeleteVectorsPython"

    def get_steps(self) -> dex.StepList[DeleteVectorsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pinecone group-label:"Pinecone"
# dex:explanation text:"Return the cleared result."
class _ClearNamespaceCompleted(dex.Step[MutationResult[VectorAction]]):
    def get_step_type(self) -> str:
        return "PineconeClearNamespaceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[VectorAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ClearNamespaceFlow(dex.Flow[ClearNamespaceInput]):
    """Delete all vectors in an explicitly named namespace."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ClearNamespaceCompleted()
        self._operation = new_clear_namespace_step(
            step_type="PineconeClearNamespace",
            step_input_type=ClearNamespaceInput,
            annotations={
                "groupId": "pinecone",
                "groupLabel": "Pinecone",
                "explanation": "Delete all vectors in an explicitly named namespace.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            cleared=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PineconeClearNamespacePython"

    def get_steps(self) -> dex.StepList[ClearNamespaceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
