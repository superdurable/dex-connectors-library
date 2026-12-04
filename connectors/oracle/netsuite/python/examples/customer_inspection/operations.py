# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable NetSuite customer and vendor Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.oracle_netsuite import (
    Connection,
    CreateCustomerInput,
    CreateVendorInput,
    CustomerList,
    CustomerSummary,
    GetCustomerInput,
    GetVendorInput,
    ListCustomersInput,
    ListVendorsInput,
    UpdateCustomerInput,
    UpdateVendorInput,
    VendorList,
    VendorSummary,
    new_create_customer_step,
    new_create_vendor_step,
    new_delete_customer_step,
    new_delete_vendor_step,
    new_get_vendor_step,
    new_list_customers_step,
    new_list_vendors_step,
    new_update_customer_step,
    new_update_vendor_step,
)

CONNECTION_NAME = "oracle-netsuite"


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the listed result."
class _ListCustomersCompleted(dex.Step[QueryResult[CustomerList]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteListCustomersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomersFlow(dex.Flow[ListCustomersInput]):
    """List customer records with offset pagination."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomersCompleted()
        self._operation = new_list_customers_step(
            step_type="OracleNetSuiteListCustomers",
            step_input_type=ListCustomersInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "List customer records with offset pagination.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteListCustomersPython"

    def get_steps(self) -> dex.StepList[ListCustomersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the created result."
class _CreateCustomerCompleted(dex.Step[MutationResult[CustomerSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteCreateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomerFlow(dex.Flow[CreateCustomerInput]):
    """Create a company customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomerCompleted()
        self._operation = new_create_customer_step(
            step_type="OracleNetSuiteCreateCustomer",
            step_input_type=CreateCustomerInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Create a company customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteCreateCustomerPython"

    def get_steps(self) -> dex.StepList[CreateCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the provider result."
class _UpdateCustomerCompleted(dex.Step[MutationResult[CustomerSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteUpdateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomerFlow(dex.Flow[UpdateCustomerInput]):
    """Replace a customer's displayed entity ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomerCompleted()
        self._operation = new_update_customer_step(
            step_type="OracleNetSuiteUpdateCustomer",
            step_input_type=UpdateCustomerInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Replace a customer's displayed entity ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteUpdateCustomerPython"

    def get_steps(self) -> dex.StepList[UpdateCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the deleted result."
class _DeleteCustomerCompleted(dex.Step[MutationResult[CustomerSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteDeleteCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomerFlow(dex.Flow[GetCustomerInput]):
    """Delete a customer by internal ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomerCompleted()
        self._operation = new_delete_customer_step(
            step_type="OracleNetSuiteDeleteCustomer",
            step_input_type=GetCustomerInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Delete a customer by internal ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteDeleteCustomerPython"

    def get_steps(self) -> dex.StepList[GetCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the listed result."
class _ListVendorsCompleted(dex.Step[QueryResult[VendorList]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteListVendorsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[VendorList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListVendorsFlow(dex.Flow[ListVendorsInput]):
    """List vendor records with offset pagination."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListVendorsCompleted()
        self._operation = new_list_vendors_step(
            step_type="OracleNetSuiteListVendors",
            step_input_type=ListVendorsInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "List vendor records with offset pagination.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteListVendorsPython"

    def get_steps(self) -> dex.StepList[ListVendorsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the found result."
class _GetVendorCompleted(dex.Step[QueryResult[VendorSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteGetVendorCompleted"

    def execute(self, context: dex.Context, input: QueryResult[VendorSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetVendorFlow(dex.Flow[GetVendorInput]):
    """Read one vendor internal ID and entity name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetVendorCompleted()
        self._operation = new_get_vendor_step(
            step_type="OracleNetSuiteGetVendor",
            step_input_type=GetVendorInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Read one vendor internal ID and entity name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteGetVendorPython"

    def get_steps(self) -> dex.StepList[GetVendorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the created result."
class _CreateVendorCompleted(dex.Step[MutationResult[VendorSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteCreateVendorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[VendorSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateVendorFlow(dex.Flow[CreateVendorInput]):
    """Create a company vendor."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateVendorCompleted()
        self._operation = new_create_vendor_step(
            step_type="OracleNetSuiteCreateVendor",
            step_input_type=CreateVendorInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Create a company vendor.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteCreateVendorPython"

    def get_steps(self) -> dex.StepList[CreateVendorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the provider result."
class _UpdateVendorCompleted(dex.Step[MutationResult[VendorSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteUpdateVendorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[VendorSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateVendorFlow(dex.Flow[UpdateVendorInput]):
    """Replace a vendor's displayed entity ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateVendorCompleted()
        self._operation = new_update_vendor_step(
            step_type="OracleNetSuiteUpdateVendor",
            step_input_type=UpdateVendorInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Replace a vendor's displayed entity ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteUpdateVendorPython"

    def get_steps(self) -> dex.StepList[UpdateVendorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
# dex:explanation text:"Return the deleted result."
class _DeleteVendorCompleted(dex.Step[MutationResult[VendorSummary]]):
    def get_step_type(self) -> str:
        return "OracleNetSuiteDeleteVendorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[VendorSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteVendorFlow(dex.Flow[GetVendorInput]):
    """Delete a vendor by internal ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteVendorCompleted()
        self._operation = new_delete_vendor_step(
            step_type="OracleNetSuiteDeleteVendor",
            step_input_type=GetVendorInput,
            annotations={
                "groupId": "oracle-netsuite",
                "groupLabel": "Oracle NetSuite",
                "explanation": "Delete a vendor by internal ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OracleNetSuiteDeleteVendorPython"

    def get_steps(self) -> dex.StepList[GetVendorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
