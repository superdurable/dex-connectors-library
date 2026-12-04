# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Search Lucid and read the first matching document's metadata."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.lucid import (
    Connection,
    DocumentDetails,
    DocumentsPage,
    GetDocumentInput,
    SearchDocumentsInput,
    new_get_document_step,
    new_search_documents_step,
)

CONNECTION_NAME = "lucid"


@dataclass(frozen=True, slots=True)
class SearchRequest:
    """Keywords and optional cursor for the page to inspect."""

    keywords: str
    page_token: str = field(default="", metadata={"dex_json_name": "pageToken"})


@dataclass(frozen=True, slots=True)
class DocumentMatch:
    """The first matching document, or None for an empty search page."""

    document: DocumentDetails | None = None


# dex:group group-id:lucid group-label:"Lucid"
# dex:explanation text:"Search one page of accessible documents for the supplied keywords."
class _StartSearch(dex.Step[SearchRequest]):
    def get_step_type(self) -> str:
        return "StartLucidSearch"

    def execute(self, context: dex.Context, input: SearchRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("SearchLucidDocuments"), input)


# dex:group group-id:lucid group-label:"Lucid"
# dex:explanation text:"Read details for the first match, or complete if the search page is empty."
class _SelectDocument(dex.Step[QueryResult[DocumentsPage]]):
    def get_step_type(self) -> str:
        return "SelectLucidDocument"

    def execute(self, context: dex.Context, input: QueryResult[DocumentsPage]) -> dex.StepDecision:
        if not input.value.documents:
            return dex.graceful_complete(DocumentMatch())
        return dex.go_to(dex.StepRef("GetLucidDocument"), GetDocumentInput(id=input.value.documents[0].id))


# dex:group group-id:lucid group-label:"Lucid"
# dex:explanation text:"Return the selected document's metadata."
class _ReturnDocument(dex.Step[QueryResult[DocumentDetails]]):
    def get_step_type(self) -> str:
        return "ReturnLucidDocument"

    def execute(self, context: dex.Context, input: QueryResult[DocumentDetails]) -> dex.StepDecision:
        return dex.graceful_complete(DocumentMatch(input.value))


class SearchDocumentDetailsFlow(dex.Flow[SearchRequest]):
    """Return the first match's metadata using the static Lucid connection."""

    def __init__(self, connection: Connection) -> None:
        self._start = _StartSearch()
        self._select = _SelectDocument()
        self._return = _ReturnDocument()
        self._search = new_search_documents_step(
            step_type="SearchLucidDocuments",
            step_input_type=SearchRequest,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: SearchDocumentsInput(request.keywords, request.page_token),
            listed=self._select,
            annotations={
                "groupId": "lucid",
                "groupLabel": "Lucid",
                "explanation": "Search documents by keyword.",
            },
        )
        self._get = new_get_document_step(
            step_type="GetLucidDocument",
            step_input_type=GetDocumentInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self._return,
            annotations={
                "groupId": "lucid",
                "groupLabel": "Lucid",
                "explanation": "Read the first match's metadata.",
            },
        )

    def get_flow_type(self) -> str:
        """Return the Worker's registered Flow identity."""
        return "LucidSearchDocumentDetailsPython"

    def get_steps(self) -> dex.StepList[SearchRequest]:
        """Register the provider reads and their completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(
            self._search, self._select, self._get, self._return
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """The Flow returns its result directly."""
        return dex.PersistenceSchema.of()
