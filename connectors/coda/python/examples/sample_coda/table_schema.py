# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Discover columns in the first table of the first accessible document on a selected page."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.coda import (
    ColumnsPage,
    Connection,
    Doc,
    DocsPage,
    GetDocInput,
    GetTableInput,
    ListColumnsInput,
    ListDocsInput,
    ListTablesInput,
    Table,
    TablesPage,
    new_get_doc_step,
    new_get_table_step,
    new_list_columns_step,
    new_list_docs_step,
    new_list_tables_step,
)

CONNECTION_NAME = "coda"
_DOCUMENT_ID = dex.Attribute("coda-schema-document-id", str)


# dex:group group-id:coda group-label:"Coda"
# dex:explanation text:"Select the first document or finish when the page is empty."
class SelectDocument(dex.Step[QueryResult[DocsPage]]):
    def get_step_type(self) -> str:
        return "CodaSelectDocument"

    def execute(self, context: dex.Context, input: QueryResult[DocsPage]) -> dex.StepDecision:
        if not input.value.items:
            return dex.graceful_complete(ColumnsPage())
        return dex.go_to(dex.StepRef("GetCodaDocument"), GetDocInput(input.value.items[0].id))


# dex:group group-id:coda group-label:"Coda"
# dex:explanation text:"Keep the document ID and request its first table."
class OpenDocument(dex.Step[QueryResult[Doc]]):
    def get_step_type(self) -> str:
        return "CodaOpenDocument"

    def execute(self, context: dex.Context, input: QueryResult[Doc]) -> dex.StepDecision:
        _DOCUMENT_ID.set(context, input.value.id)
        return dex.go_to(dex.StepRef("ListCodaTables"), ListTablesInput(doc_id=input.value.id, limit=1))


# dex:group group-id:coda group-label:"Coda"
# dex:explanation text:"Select the first table or finish when the document has none."
class SelectTable(dex.Step[QueryResult[TablesPage]]):
    def get_step_type(self) -> str:
        return "CodaSelectTable"

    def execute(self, context: dex.Context, input: QueryResult[TablesPage]) -> dex.StepDecision:
        if not input.value.items:
            return dex.graceful_complete(ColumnsPage())
        return dex.go_to(
            dex.StepRef("GetCodaTable"), GetTableInput(_DOCUMENT_ID.get(context), input.value.items[0].id)
        )


# dex:group group-id:coda group-label:"Coda"
# dex:explanation text:"Request the first page of columns in the selected table."
class OpenTable(dex.Step[QueryResult[Table]]):
    def get_step_type(self) -> str:
        return "CodaOpenTable"

    def execute(self, context: dex.Context, input: QueryResult[Table]) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListCodaColumns"), ListColumnsInput(_DOCUMENT_ID.get(context), input.value.id)
        )


# dex:group group-id:coda group-label:"Coda"
# dex:explanation text:"Return column identities and the next page token."
class ReturnColumns(dex.Step[QueryResult[ColumnsPage]]):
    def get_step_type(self) -> str:
        return "CodaReturnColumns"

    def execute(self, context: dex.Context, input: QueryResult[ColumnsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TableSchemaFlow(dex.Flow[ListDocsInput]):
    """Return a bounded column page for the first table on the selected document page."""

    def __init__(self, connection: Connection) -> None:
        self.select_document = SelectDocument()
        self.open_document = OpenDocument()
        self.select_table = SelectTable()
        self.open_table = OpenTable()
        self.return_columns = ReturnColumns()
        self.list_docs = new_list_docs_step(
            step_type="ListCodaDocuments",
            step_input_type=ListDocsInput,
            annotations={"groupId": "coda", "groupLabel": "Coda", "explanation": "List Documents."},
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select_document,
        )
        self.get_doc = new_get_doc_step(
            step_type="GetCodaDocument",
            step_input_type=GetDocInput,
            annotations={"groupId": "coda", "groupLabel": "Coda", "explanation": "Read Document."},
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.open_document,
        )
        self.list_tables = new_list_tables_step(
            step_type="ListCodaTables",
            step_input_type=ListTablesInput,
            annotations={"groupId": "coda", "groupLabel": "Coda", "explanation": "List Tables."},
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select_table,
        )
        self.get_table = new_get_table_step(
            step_type="GetCodaTable",
            step_input_type=GetTableInput,
            annotations={"groupId": "coda", "groupLabel": "Coda", "explanation": "Read Table."},
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.open_table,
        )
        self.list_columns = new_list_columns_step(
            step_type="ListCodaColumns",
            step_input_type=ListColumnsInput,
            annotations={"groupId": "coda", "groupLabel": "Coda", "explanation": "List Columns."},
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.return_columns,
        )

    def get_flow_type(self) -> str:
        return "PythonCodaTableSchema"

    def get_steps(self) -> dex.StepList[ListDocsInput]:
        return dex.StepList.start_step(self.list_docs).other_steps(
            self.select_document,
            self.get_doc,
            self.open_document,
            self.list_tables,
            self.select_table,
            self.get_table,
            self.open_table,
            self.list_columns,
            self.return_columns,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of(_DOCUMENT_ID)
