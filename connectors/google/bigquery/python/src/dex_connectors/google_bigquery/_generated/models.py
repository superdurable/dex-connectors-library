# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetDatasetInput selects one dataset in a Google Cloud project.
@dataclass(frozen=True, slots=True)
class GetDatasetInput:
    # ProjectID is the Google Cloud project ID shown in BigQuery Studio.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # DatasetID is the dataset ID within the project.
    dataset_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'datasetId'})


setattr(GetDatasetInput, '__module__', 'dex_connectors.google_bigquery.models')


# Dataset identifies a BigQuery dataset without exposing its full metadata.
@dataclass(frozen=True, slots=True)
class Dataset:
    # ID is the dataset ID within ProjectID.
    id: str = ''
    # ProjectID is the project containing this dataset.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # FriendlyName is an optional display name.
    friendly_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'friendlyName'})


setattr(Dataset, '__module__', 'dex_connectors.google_bigquery.models')


# ListTablesInput selects a bounded page of tables in a dataset.
@dataclass(frozen=True, slots=True)
class ListTablesInput:
    # ProjectID is the Google Cloud project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # DatasetID is the dataset ID.
    dataset_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'datasetId'})
    # MaxResults is 1 to 100; zero uses 100.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # PageToken is the prior page's cursor; blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListTablesInput, '__module__', 'dex_connectors.google_bigquery.models')


# TableField is a top-level BigQuery table schema field.
@dataclass(frozen=True, slots=True)
class TableField:
    # Name is the field name.
    name: str = ''
    # Type is the BigQuery data type.
    type: str = ''
    # Mode is NULLABLE, REQUIRED, or REPEATED when present.
    mode: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(TableField, '__module__', 'dex_connectors.google_bigquery.models')


# Table describes a BigQuery table or view without row data.
@dataclass(frozen=True, slots=True)
class Table:
    # ID is the table ID within its dataset.
    id: str = ''
    # DatasetID is the containing dataset.
    dataset_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'datasetId'})
    # ProjectID is the containing project.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Type is TABLE, VIEW, or another BigQuery table type.
    type: str = ''
    # FriendlyName is the optional display name.
    friendly_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'friendlyName', 'dex_json_omit_default': True})
    # Fields are top-level schema fields when included by the provider.
    fields: tuple[TableField, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(Table, '__module__', 'dex_connectors.google_bigquery.models')


# TablesPage contains one bounded page of table identities.
@dataclass(frozen=True, slots=True)
class TablesPage:
    # Tables are visible in the selected dataset.
    tables: tuple[Table, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tables', _replace_nil_slices(self.tables, 1))


TablesPage.__annotations__['tables'] = tuple[Table, ...] | None
TablesPage.__dataclass_fields__['tables'].type = tuple[Table, ...] | None
setattr(TablesPage, '__module__', 'dex_connectors.google_bigquery.models')


# GetTableInput selects one table in a dataset.
@dataclass(frozen=True, slots=True)
class GetTableInput:
    # ProjectID is the Google Cloud project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # DatasetID is the dataset ID.
    dataset_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'datasetId'})
    # TableID is the table ID.
    table_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableId'})


setattr(GetTableInput, '__module__', 'dex_connectors.google_bigquery.models')


# ListTableRowsInput selects a bounded page of table data.
@dataclass(frozen=True, slots=True)
class ListTableRowsInput:
    # ProjectID is the Google Cloud project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # DatasetID is the dataset ID.
    dataset_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'datasetId'})
    # TableID is the table ID.
    table_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tableId'})
    # MaxResults is 1 to 100; zero uses 100.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # PageToken is the prior page's cursor; blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListTableRowsInput, '__module__', 'dex_connectors.google_bigquery.models')


# BigQueryCell holds one provider-encoded table value.
@dataclass(frozen=True, slots=True)
class BigQueryCell:
    # Value is the JSON cell value, which can be scalar or nested.
    value: Any = None


setattr(BigQueryCell, '__module__', 'dex_connectors.google_bigquery.models')


# BigQueryRow holds cells in schema field order.
@dataclass(frozen=True, slots=True)
class BigQueryRow:
    # Cells are provider values in schema field order.
    cells: tuple[BigQueryCell, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'cells', _replace_nil_slices(self.cells, 1))


BigQueryRow.__annotations__['cells'] = tuple[BigQueryCell, ...] | None
BigQueryRow.__dataclass_fields__['cells'].type = tuple[BigQueryCell, ...] | None
setattr(BigQueryRow, '__module__', 'dex_connectors.google_bigquery.models')


# TableRowsPage contains one bounded page of table rows.
@dataclass(frozen=True, slots=True)
class TableRowsPage:
    # Rows contain provider-encoded cell values.
    rows: tuple[BigQueryRow, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


TableRowsPage.__annotations__['rows'] = tuple[BigQueryRow, ...] | None
TableRowsPage.__dataclass_fields__['rows'].type = tuple[BigQueryRow, ...] | None
setattr(TableRowsPage, '__module__', 'dex_connectors.google_bigquery.models')


# RunReadQueryInput submits one SELECT statement with a billing cap.
@dataclass(frozen=True, slots=True)
class RunReadQueryInput:
    # ProjectID is the billing and job project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Query is one Google Standard SQL SELECT statement without comments or semicolons.
    query: str = ''
    # MaximumBytesBilled is a positive ceiling for scanned bytes.
    maximum_bytes_billed: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maximumBytesBilled'})
    # MaxResults is 1 to 100; zero uses 100.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # Location is the dataset location such as US or us-central1; blank lets BigQuery infer it.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(RunReadQueryInput, '__module__', 'dex_connectors.google_bigquery.models')


# QueryResultsPage contains completed rows or the identity of a pending job.
@dataclass(frozen=True, slots=True)
class QueryResultsPage:
    # JobID identifies the provider query job.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # Location is the job's BigQuery location when returned.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Rows contain provider-encoded cell values.
    rows: tuple[BigQueryRow, ...] = ()
    # NextPageToken requests the next result page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})
    # TotalRows is BigQuery's decimal row count when returned.
    total_rows: str = _dataclass_field(default='', metadata={'dex_json_name': 'totalRows', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


QueryResultsPage.__annotations__['rows'] = tuple[BigQueryRow, ...] | None
QueryResultsPage.__dataclass_fields__['rows'].type = tuple[BigQueryRow, ...] | None
setattr(QueryResultsPage, '__module__', 'dex_connectors.google_bigquery.models')


# GetQueryResultsInput selects a page from a previously created query job.
@dataclass(frozen=True, slots=True)
class GetQueryResultsInput:
    # ProjectID is the project that owns the job.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # JobID is the ID returned by runReadQuery.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # Location is the job location returned by runReadQuery; blank uses BigQuery's default.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # MaxResults is 1 to 100; zero uses 100.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # PageToken is the prior result page cursor; blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(GetQueryResultsInput, '__module__', 'dex_connectors.google_bigquery.models')


# ListDatasetsInput selects one bounded page of datasets in a Google Cloud project.
@dataclass(frozen=True, slots=True)
class ListDatasetsInput:
    # ProjectID is the Google Cloud project ID shown in BigQuery Studio.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # MaxResults limits this page to 1 through 100 datasets; zero uses 100.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # PageToken is returned by the previous page; blank selects the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListDatasetsInput, '__module__', 'dex_connectors.google_bigquery.models')


# DatasetsPage holds one page of dataset identities and its next cursor.
@dataclass(frozen=True, slots=True)
class DatasetsPage:
    # Datasets are visible to the authorized Google identity.
    datasets: tuple[Dataset, ...] = ()
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'datasets', _replace_nil_slices(self.datasets, 1))


DatasetsPage.__annotations__['datasets'] = tuple[Dataset, ...] | None
DatasetsPage.__dataclass_fields__['datasets'].type = tuple[Dataset, ...] | None
setattr(DatasetsPage, '__module__', 'dex_connectors.google_bigquery.models')
