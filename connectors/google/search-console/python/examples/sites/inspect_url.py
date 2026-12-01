# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Search Console query Flow using the inspectURL Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_search_console import (
    Connection,
    InspectURLInput,
    URLInspectionResult,
    new_inspect_url_step,
)

FLOW_TYPE = "GoogleSearchConsoleInspectURLPython"
CONNECTION_NAME = "google-search-console"
_CALL_STEP_TYPE = "CallInspectURL"
_RESULT = dex.Attribute("google-search-console-python-inspect-url", URLInspectionResult)


@dataclass(frozen=True, slots=True)
class InspectURLRequest:
    """Read the indexed status of one URL."""

    # SiteURL is the exact Search Console property identifier.
    site_url: str = field(default="", metadata={"dex_json_name": "siteUrl"})
    # InspectionURL is the full page URL under that property.
    inspection_url: str = field(default="", metadata={"dex_json_name": "inspectionUrl"})
    # LanguageCode is an optional BCP-47 translation language; blank uses English.
    language_code: str = field(
        default="", metadata={"dex_json_name": "languageCode", "dex_json_omit_default": True}
    )


def map_to_operation_input(request: InspectURLRequest) -> InspectURLInput:
    """Map the Flow input to the connector Query."""
    return InspectURLInput(
        site_url=request.site_url, inspection_url=request.inspection_url, language_code=request.language_code
    )


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Start the Google Search Console request."
class _StartRequest(dex.Step[InspectURLRequest]):
    def get_step_type(self) -> str:
        return "StartInspectURL"

    def execute(self, context: dex.Context, input: InspectURLRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallInspectURL"), input)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[URLInspectionResult]]):
    def get_step_type(self) -> str:
        return "CompleteInspectURL"

    def execute(self, context: dex.Context, input: QueryResult[URLInspectionResult]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class InspectURLFlow(dex.Flow[InspectURLRequest]):
    """Run one inspectURL read through the static google-search-console connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the query Flow requires the static google-search-console connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_inspect_url_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=InspectURLRequest,
            annotations={
                "groupId": "google-search-console",
                "groupLabel": "Google Search Console",
                "explanation": "Read the indexed status of one URL.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            inspected=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleSearchConsoleInspectURLPython"

    def get_steps(self) -> dex.StepList[InspectURLRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
