# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Google Analytics 4 operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    Audience,
    AudiencesPage,
    DataStream,
    DataStreamsPage,
    GetPropertyInput,
    ListAudiencesInput,
    ListDataStreamsInput,
    ListPropertiesInput,
    PropertiesPage,
    Property,
    ReportPage,
    ReportRow,
    RunRealtimeReportInput,
    RunReportInput,
)
from .operations import (
    GetPropertyOperation,
    ListAudiencesOperation,
    ListDataStreamsOperation,
    ListPropertiesOperation,
    RunRealtimeReportOperation,
    RunReportOperation,
)
from .steps import (
    new_get_property_step,
    new_list_audiences_step,
    new_list_data_streams_step,
    new_list_properties_step,
    new_run_realtime_report_step,
    new_run_report_step,
)

__all__ = [
    "Client",
    "ListDataStreamsInput",
    "DataStreamsPage",
    "DataStream",
    "ListDataStreamsOperation",
    "new_list_data_streams_step",
    "ListPropertiesInput",
    "PropertiesPage",
    "ListPropertiesOperation",
    "new_list_properties_step",
    "Config",
    "Credentials",
    "Connection",
    "RunReportInput",
    "RunRealtimeReportInput",
    "ReportRow",
    "ReportPage",
    "GetPropertyInput",
    "Property",
    "ListAudiencesInput",
    "Audience",
    "AudiencesPage",
    "RunReportOperation",
    "RunRealtimeReportOperation",
    "GetPropertyOperation",
    "ListAudiencesOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_project_connection",
    "new_run_report_step",
    "new_run_realtime_report_step",
    "new_get_property_step",
    "new_list_audiences_step",
]
