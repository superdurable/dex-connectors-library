# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List public Source identities or create, rename, and remove a test Source."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.twilio_segment import (
    Connection,
    CreateSourceInput,
    DeletedSource,
    DeleteSourceInput,
    ListSourcesInput,
    SourcePage,
    SourceProfile,
    UpdateSourceInput,
    new_create_source_step,
    new_delete_source_step,
    new_list_sources_step,
    new_update_source_step,
)

CONNECTION_NAME = "segment"


@dataclass(frozen=True, slots=True)
class SourceLifecycleRequest:
    """A new disabled test Source and its display name."""

    slug: str
    metadata_id: str = field(metadata={"dex_json_name": "metadataId"})
    name: str


_REQUEST = dex.Attribute("segment-test-source-request", SourceLifecycleRequest)


# dex:group group-id:segment-source group-label:"Segment Source"
# dex:explanation text:"Return the public Source identities on this page."
class _Listed(dex.Step[QueryResult[SourcePage]]):
    def execute(self, context: dex.Context, input: QueryResult[SourcePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:segment-source group-label:"Segment Source"
# dex:explanation text:"Persist the display name and begin creating a disabled test Source."
class _StartLifecycle(dex.Step[SourceLifecycleRequest]):
    def execute(self, context: dex.Context, input: SourceLifecycleRequest) -> dex.StepDecision:
        _REQUEST.set(context, input)
        return dex.go_to(dex.StepRef("CreateSegmentTestSource"), input)


# dex:group group-id:segment-source group-label:"Segment Source"
# dex:explanation text:"Rename the newly created Source by its provider ID."
class _Created(dex.Step[MutationResult[SourceProfile]]):
    def execute(self, context: dex.Context, input: MutationResult[SourceProfile]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("UpdateSegmentTestSource"), UpdateSourceInput(input.value.id, request.name)
        )


# dex:group group-id:segment-source group-label:"Segment Source"
# dex:explanation text:"Remove the same test Source after its display name is changed."
class _Updated(dex.Step[MutationResult[SourceProfile]]):
    def execute(self, context: dex.Context, input: MutationResult[SourceProfile]) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("DeleteSegmentTestSource"), DeleteSourceInput(input.value.id))


# dex:group group-id:segment-source group-label:"Segment Source"
# dex:explanation text:"Return the ID of the test Source that was removed."
class _Deleted(dex.Step[MutationResult[DeletedSource]]):
    def execute(self, context: dex.Context, input: MutationResult[DeletedSource]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _create_input(request: SourceLifecycleRequest) -> CreateSourceInput:
    return CreateSourceInput(request.slug, request.metadata_id, False)


class SourceListingFlow(dex.Flow[ListSourcesInput]):
    """List Sources through the static Segment connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind a page lookup to this connection."""
        self.complete = _Listed()
        self.list_sources = new_list_sources_step(
            step_type="ListSegmentExampleSources",
            step_input_type=ListSourcesInput,
            annotations={
                "groupId": "segment-source",
                "groupLabel": "Segment Source",
                "explanation": "Read one page of Source identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable listing Flow identity."""
        return "SegmentSourceListing"

    def get_steps(self) -> dex.StepList[ListSourcesInput]:
        """Register the listing and its completion Step."""
        return dex.StepList.start_step(self.list_sources).other_steps(self.complete)


class SourceLifecycleFlow(dex.Flow[SourceLifecycleRequest]):
    """Create, rename, and remove a disposable Source."""

    def __init__(self, connection: Connection) -> None:
        """Bind the three Source mutations to the static connection."""
        self.start = _StartLifecycle()
        self.created = _Created()
        self.updated = _Updated()
        self.deleted = _Deleted()
        self.create = new_create_source_step(
            step_type="CreateSegmentTestSource",
            step_input_type=SourceLifecycleRequest,
            annotations={
                "groupId": "segment-source",
                "groupLabel": "Segment Source",
                "explanation": "Create a disabled test Source for the supplied catalog ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_create_input,
            created=self.created,
        )
        self.update = new_update_source_step(
            step_type="UpdateSegmentTestSource",
            step_input_type=UpdateSourceInput,
            annotations={
                "groupId": "segment-source",
                "groupLabel": "Segment Source",
                "explanation": "Set the display name on the newly created Source.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.updated,
        )
        self.delete = new_delete_source_step(
            step_type="DeleteSegmentTestSource",
            step_input_type=DeleteSourceInput,
            annotations={
                "groupId": "segment-source",
                "groupLabel": "Segment Source",
                "explanation": "Delete the disposable Source by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self.deleted,
        )

    def get_flow_type(self) -> str:
        """Return the stable lifecycle Flow identity."""
        return "SegmentTestSourceLifecycle"

    def get_steps(self) -> dex.StepList[SourceLifecycleRequest]:
        """Register the create, update, and delete Steps."""
        return dex.StepList.start_step(self.start).other_steps(
            self.create, self.created, self.update, self.updated, self.delete, self.deleted
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the request used to rename the Source after creation."""
        return dex.PersistenceSchema.of(_REQUEST)
