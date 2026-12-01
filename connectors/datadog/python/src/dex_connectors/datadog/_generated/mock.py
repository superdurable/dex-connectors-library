# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateMonitorInput, DeleteMonitorInput, DeletedMonitor, GetMonitorInput, ListMonitorsInput, MetricSeries, MetricsQuery, Monitor, MonitorsPage, QueryMetricsInput, UpdateMonitorInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_MONITOR_DEFINITION, DEFECT, DELETED, DELETE_MONITOR_DEFINITION, FOUND, GET_MONITOR_DEFINITION, INVALID_RESPONSE, LISTED, LIST_MONITORS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, QUERIED, QUERY_METRICS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_MONITOR_DEFINITION

def query_metrics_queried(value: MetricsQuery, failure: Failure | None = None) -> Case[MetricsQuery]:
    return Case.branch_result(QUERIED, value, failure)

setattr(query_metrics_queried, '__module__', "dex_connectors.datadog.datadogmock")

def query_metrics_provider_rejected(value: MetricsQuery, failure: Failure | None = None) -> Case[MetricsQuery]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(query_metrics_provider_rejected, '__module__', "dex_connectors.datadog.datadogmock")

def query_metrics_invalid_response(value: MetricsQuery, failure: Failure | None = None) -> Case[MetricsQuery]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(query_metrics_invalid_response, '__module__', "dex_connectors.datadog.datadogmock")

def query_metrics_defect(value: MetricsQuery, failure: Failure | None = None) -> Case[MetricsQuery]:
    return Case.branch_result(DEFECT, value, failure)

setattr(query_metrics_defect, '__module__', "dex_connectors.datadog.datadogmock")

def query_metrics_retry(failure: Failure, after_seconds: float = 0) -> Case[MetricsQuery]:
    return Case.retry(failure, after_seconds)

setattr(query_metrics_retry, '__module__', "dex_connectors.datadog.datadogmock")

def query_metrics_queried_default() -> Case[MetricsQuery]:
    return Case.branch_result(QUERIED, MetricsQuery(status='ok', series=(MetricSeries(metric='system.cpu.user', pointlist=((1761436800000, 0.23),)),)))

setattr(query_metrics_queried_default, '__module__', "dex_connectors.datadog.datadogmock")

def list_monitors_listed(value: MonitorsPage, failure: Failure | None = None) -> Case[MonitorsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_monitors_listed, '__module__', "dex_connectors.datadog.datadogmock")

def list_monitors_provider_rejected(value: MonitorsPage, failure: Failure | None = None) -> Case[MonitorsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_monitors_provider_rejected, '__module__', "dex_connectors.datadog.datadogmock")

def list_monitors_invalid_response(value: MonitorsPage, failure: Failure | None = None) -> Case[MonitorsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_monitors_invalid_response, '__module__', "dex_connectors.datadog.datadogmock")

def list_monitors_defect(value: MonitorsPage, failure: Failure | None = None) -> Case[MonitorsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_monitors_defect, '__module__', "dex_connectors.datadog.datadogmock")

def list_monitors_retry(failure: Failure, after_seconds: float = 0) -> Case[MonitorsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_monitors_retry, '__module__', "dex_connectors.datadog.datadogmock")

def list_monitors_listed_default() -> Case[MonitorsPage]:
    return Case.branch_result(LISTED, MonitorsPage(monitors=(Monitor(id=12345, name='Meridian API latency', type='metric alert', overall_state='OK'),)))

setattr(list_monitors_listed_default, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_found(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_monitor_found, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_not_found(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_monitor_not_found, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_provider_rejected(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_monitor_provider_rejected, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_invalid_response(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_monitor_invalid_response, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_defect(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_monitor_defect, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_retry(failure: Failure, after_seconds: float = 0) -> Case[Monitor]:
    return Case.retry(failure, after_seconds)

setattr(get_monitor_retry, '__module__', "dex_connectors.datadog.datadogmock")

def get_monitor_found_default() -> Case[Monitor]:
    return Case.branch_result(FOUND, Monitor(id=12345, name='Meridian API latency', type='metric alert', overall_state='OK'))

setattr(get_monitor_found_default, '__module__', "dex_connectors.datadog.datadogmock")

def create_monitor_created(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_monitor_created, '__module__', "dex_connectors.datadog.datadogmock")

def create_monitor_provider_rejected(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_monitor_provider_rejected, '__module__', "dex_connectors.datadog.datadogmock")

def create_monitor_uncertain(value: Monitor, failure: Failure) -> Case[Monitor]:
    return Case.uncertain(value, failure)

setattr(create_monitor_uncertain, '__module__', "dex_connectors.datadog.datadogmock")

def create_monitor_defect(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_monitor_defect, '__module__', "dex_connectors.datadog.datadogmock")

def create_monitor_retry(failure: Failure, after_seconds: float = 0) -> Case[Monitor]:
    return Case.retry(failure, after_seconds)

setattr(create_monitor_retry, '__module__', "dex_connectors.datadog.datadogmock")

def create_monitor_latency_monitor_created() -> Case[Monitor]:
    return Case.branch_result(CREATED, Monitor(id=12345, name='Dex latency alert', type='metric alert', overall_state='OK'))

setattr(create_monitor_latency_monitor_created, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_updated(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_monitor_updated, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_not_found(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_monitor_not_found, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_provider_rejected(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_monitor_provider_rejected, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_invalid_response(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_monitor_invalid_response, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_defect(value: Monitor, failure: Failure | None = None) -> Case[Monitor]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_monitor_defect, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_retry(failure: Failure, after_seconds: float = 0) -> Case[Monitor]:
    return Case.retry(failure, after_seconds)

setattr(update_monitor_retry, '__module__', "dex_connectors.datadog.datadogmock")

def update_monitor_updated_default() -> Case[Monitor]:
    return Case.branch_result(UPDATED, Monitor(id=12345, name='Meridian API latency', type='metric alert', overall_state='OK'))

setattr(update_monitor_updated_default, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_deleted(value: DeletedMonitor, failure: Failure | None = None) -> Case[DeletedMonitor]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_monitor_deleted, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_not_found(value: DeletedMonitor, failure: Failure | None = None) -> Case[DeletedMonitor]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_monitor_not_found, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_provider_rejected(value: DeletedMonitor, failure: Failure | None = None) -> Case[DeletedMonitor]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_monitor_provider_rejected, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_invalid_response(value: DeletedMonitor, failure: Failure | None = None) -> Case[DeletedMonitor]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_monitor_invalid_response, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_defect(value: DeletedMonitor, failure: Failure | None = None) -> Case[DeletedMonitor]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_monitor_defect, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedMonitor]:
    return Case.retry(failure, after_seconds)

setattr(delete_monitor_retry, '__module__', "dex_connectors.datadog.datadogmock")

def delete_monitor_deleted_default() -> Case[DeletedMonitor]:
    return Case.branch_result(DELETED, DeletedMonitor(monitor_id=12345))

setattr(delete_monitor_deleted_default, '__module__', "dex_connectors.datadog.datadogmock")


class Mock:

    def __init__(self, connection_name: str = "datadog") -> None:
        self.query_metrics_script: Query[QueryMetricsInput, MetricsQuery] = Query(QUERY_METRICS_DEFINITION)
        self.query_metrics_script.default(query_metrics_queried_default())
        self.list_monitors_script: Query[ListMonitorsInput, MonitorsPage] = Query(LIST_MONITORS_DEFINITION)
        self.list_monitors_script.default(list_monitors_listed_default())
        self.get_monitor_script: Query[GetMonitorInput, Monitor] = Query(GET_MONITOR_DEFINITION)
        self.get_monitor_script.default(get_monitor_found_default())
        self.create_monitor_script: Mutation[CreateMonitorInput, Monitor] = Mutation(CREATE_MONITOR_DEFINITION)
        self.create_monitor_script.default(create_monitor_latency_monitor_created())
        self.update_monitor_script: Mutation[UpdateMonitorInput, Monitor] = Mutation(UPDATE_MONITOR_DEFINITION)
        self.update_monitor_script.default(update_monitor_updated_default())
        self.delete_monitor_script: Mutation[DeleteMonitorInput, DeletedMonitor] = Mutation(DELETE_MONITOR_DEFINITION)
        self.delete_monitor_script.default(delete_monitor_deleted_default())
        self._connection = new_connection_with_operations(
            query_metrics=self.query_metrics_script,
            list_monitors=self.list_monitors_script,
            get_monitor=self.get_monitor_script,
            create_monitor=self.create_monitor_script,
            update_monitor=self.update_monitor_script,
            delete_monitor=self.delete_monitor_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.datadog.datadogmock")

__all__ = [
    "Mock",
    "query_metrics_queried",
    "query_metrics_provider_rejected",
    "query_metrics_invalid_response",
    "query_metrics_defect",
    "query_metrics_retry",
    "query_metrics_queried_default",
    "list_monitors_listed",
    "list_monitors_provider_rejected",
    "list_monitors_invalid_response",
    "list_monitors_defect",
    "list_monitors_retry",
    "list_monitors_listed_default",
    "get_monitor_found",
    "get_monitor_not_found",
    "get_monitor_provider_rejected",
    "get_monitor_invalid_response",
    "get_monitor_defect",
    "get_monitor_retry",
    "get_monitor_found_default",
    "create_monitor_created",
    "create_monitor_provider_rejected",
    "create_monitor_uncertain",
    "create_monitor_defect",
    "create_monitor_retry",
    "create_monitor_latency_monitor_created",
    "update_monitor_updated",
    "update_monitor_not_found",
    "update_monitor_provider_rejected",
    "update_monitor_invalid_response",
    "update_monitor_defect",
    "update_monitor_retry",
    "update_monitor_updated_default",
    "delete_monitor_deleted",
    "delete_monitor_not_found",
    "delete_monitor_provider_rejected",
    "delete_monitor_invalid_response",
    "delete_monitor_defect",
    "delete_monitor_retry",
    "delete_monitor_deleted_default",
]
