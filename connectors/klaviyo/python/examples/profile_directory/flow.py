# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Klaviyo profile directory Flow using listProfiles."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.klaviyo import (
    Connection,
    ListProfilesInput,
    ProfilesPage,
    new_list_profiles_step,
)

FLOW_TYPE = "KlaviyoProfileDirectoryPython"
CONNECTION_NAME = "klaviyo"
_CALL_STEP_TYPE = "ListKlaviyoProfiles"
PROFILES_PAGE = dex.Attribute("klaviyo-profiles-page", ProfilesPage)


@dataclass(frozen=True)
class ProfileDirectoryRequest:
    """Select a profile page and optional exact email filter."""

    page_size: int = field(default=0, metadata={"dex_json_name": "pageSize"})
    cursor: str = ""
    email: str = ""


def map_to_operation_input(request: ProfileDirectoryRequest) -> ListProfilesInput:
    """Pass the page size, opaque cursor, and exact email filter to Klaviyo."""
    return ListProfilesInput(request.page_size, request.cursor, request.email)


# dex:group group-id:klaviyo group-label:"Klaviyo"
# dex:explanation text:"Start the Klaviyo request."
class _StartRequest(dex.Step[ProfileDirectoryRequest]):
    def get_step_type(self) -> str:
        return "StartKlaviyoDirectory"

    def execute(self, context: dex.Context, input: ProfileDirectoryRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListKlaviyoProfiles"), input)


# dex:group group-id:klaviyo group-label:"Klaviyo"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[ProfilesPage]]):
    def get_step_type(self) -> str:
        return "CompleteKlaviyoDirectoryRequest"

    def execute(self, context: dex.Context, input: QueryResult[ProfilesPage]) -> dex.StepDecision:
        PROFILES_PAGE.set(context, input.value)
        return dex.graceful_complete(input.value)


class ProfileDirectoryFlow(dex.Flow[ProfileDirectoryRequest]):
    """Read one page through the static klaviyo connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("profile directory requires the static klaviyo connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_profiles_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ProfileDirectoryRequest,
            annotations={
                "groupId": "klaviyo",
                "groupLabel": "Klaviyo",
                "explanation": "Read one page from the connected Klaviyo account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "KlaviyoProfileDirectoryPython"

    def get_steps(self) -> dex.StepList[ProfileDirectoryRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(PROFILES_PAGE)
