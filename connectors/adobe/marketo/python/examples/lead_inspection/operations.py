# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Adobe Marketo management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.adobe_marketo import (
    ActivityPage,
    ActivityPagingToken,
    ActivityTypes,
    CompanyProfile,
    CompanyWriteResult,
    Connection,
    CreateCompanyInput,
    CreatedLead,
    CreateLeadInput,
    CreateOpportunityInput,
    DeleteCompanyInput,
    DeletedCompany,
    DeletedOpportunity,
    DeleteOpportunityInput,
    FindLeadsByEmailInput,
    GetActivityPagingTokenInput,
    GetCompanyByExternalIDInput,
    GetOpportunityByExternalIDInput,
    LeadProfilesPage,
    ListActivitiesInput,
    ListActivityTypesInput,
    OpportunityProfile,
    OpportunityWriteResult,
    SyncedLead,
    UpdatedLead,
    UpdateLeadInput,
    UpsertCompanyInput,
    UpsertLeadByEmailInput,
    UpsertOpportunityInput,
    new_create_company_step,
    new_create_lead_step,
    new_create_opportunity_step,
    new_delete_company_step,
    new_delete_opportunity_step,
    new_find_leads_by_email_step,
    new_get_activity_paging_token_step,
    new_get_company_by_external_id_step,
    new_get_opportunity_by_external_id_step,
    new_list_activities_step,
    new_list_activity_types_step,
    new_update_lead_step,
    new_upsert_company_step,
    new_upsert_lead_by_email_step,
    new_upsert_opportunity_step,
)

CONNECTION_NAME = "adobe-marketo"


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the found result."
class _GetOpportunityByExternalIDCompleted(dex.Step[QueryResult[OpportunityProfile]]):
    def get_step_type(self) -> str:
        return "MarketoGetOpportunityByExternalIDCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunityProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOpportunityByExternalIDFlow(dex.Flow[GetOpportunityByExternalIDInput]):
    """Read one opportunity GUID and name by its external ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOpportunityByExternalIDCompleted()
        self._operation = new_get_opportunity_by_external_id_step(
            step_type="MarketoGetOpportunityByExternalID",
            step_input_type=GetOpportunityByExternalIDInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Read one opportunity GUID and name by its external ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoGetOpportunityByExternalIDPython"

    def get_steps(self) -> dex.StepList[GetOpportunityByExternalIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the created result."
class _CreateOpportunityCompleted(dex.Step[MutationResult[OpportunityWriteResult]]):
    def get_step_type(self) -> str:
        return "MarketoCreateOpportunityCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[OpportunityWriteResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOpportunityFlow(dex.Flow[CreateOpportunityInput]):
    """Create one opportunity by external ID with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOpportunityCompleted()
        self._operation = new_create_opportunity_step(
            step_type="MarketoCreateOpportunity",
            step_input_type=CreateOpportunityInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Create one opportunity by external ID with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoCreateOpportunityPython"

    def get_steps(self) -> dex.StepList[CreateOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the synced result."
class _UpsertOpportunityCompleted(dex.Step[MutationResult[OpportunityWriteResult]]):
    def get_step_type(self) -> str:
        return "MarketoUpsertOpportunityCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[OpportunityWriteResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertOpportunityFlow(dex.Flow[UpsertOpportunityInput]):
    """Create or replace an opportunity name using its external ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertOpportunityCompleted()
        self._operation = new_upsert_opportunity_step(
            step_type="MarketoUpsertOpportunity",
            step_input_type=UpsertOpportunityInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Create or replace an opportunity name using its external ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            synced=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoUpsertOpportunityPython"

    def get_steps(self) -> dex.StepList[UpsertOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the deleted result."
class _DeleteOpportunityCompleted(dex.Step[MutationResult[DeletedOpportunity]]):
    def get_step_type(self) -> str:
        return "MarketoDeleteOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedOpportunity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOpportunityFlow(dex.Flow[DeleteOpportunityInput]):
    """Delete an opportunity by external ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOpportunityCompleted()
        self._operation = new_delete_opportunity_step(
            step_type="MarketoDeleteOpportunity",
            step_input_type=DeleteOpportunityInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Delete an opportunity by external ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoDeleteOpportunityPython"

    def get_steps(self) -> dex.StepList[DeleteOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the found result."
class _GetCompanyByExternalIDCompleted(dex.Step[QueryResult[CompanyProfile]]):
    def get_step_type(self) -> str:
        return "MarketoGetCompanyByExternalIDCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CompanyProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCompanyByExternalIDFlow(dex.Flow[GetCompanyByExternalIDInput]):
    """Read one company ID and name by its external company ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCompanyByExternalIDCompleted()
        self._operation = new_get_company_by_external_id_step(
            step_type="MarketoGetCompanyByExternalID",
            step_input_type=GetCompanyByExternalIDInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Read one company ID and name by its external company ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoGetCompanyByExternalIDPython"

    def get_steps(self) -> dex.StepList[GetCompanyByExternalIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the created result."
class _CreateCompanyCompleted(dex.Step[MutationResult[CompanyWriteResult]]):
    def get_step_type(self) -> str:
        return "MarketoCreateCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCompanyFlow(dex.Flow[CreateCompanyInput]):
    """Create one company by external ID with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCompanyCompleted()
        self._operation = new_create_company_step(
            step_type="MarketoCreateCompany",
            step_input_type=CreateCompanyInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Create one company by external ID with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoCreateCompanyPython"

    def get_steps(self) -> dex.StepList[CreateCompanyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the synced result."
class _UpsertCompanyCompleted(dex.Step[MutationResult[CompanyWriteResult]]):
    def get_step_type(self) -> str:
        return "MarketoUpsertCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertCompanyFlow(dex.Flow[UpsertCompanyInput]):
    """Set the name of a company by external ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertCompanyCompleted()
        self._operation = new_upsert_company_step(
            step_type="MarketoUpsertCompany",
            step_input_type=UpsertCompanyInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Set the name of a company by external ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            synced=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoUpsertCompanyPython"

    def get_steps(self) -> dex.StepList[UpsertCompanyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the deleted result."
class _DeleteCompanyCompleted(dex.Step[MutationResult[DeletedCompany]]):
    def get_step_type(self) -> str:
        return "MarketoDeleteCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCompany]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCompanyFlow(dex.Flow[DeleteCompanyInput]):
    """Delete a company by external ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCompanyCompleted()
        self._operation = new_delete_company_step(
            step_type="MarketoDeleteCompany",
            step_input_type=DeleteCompanyInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Delete a company by external ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoDeleteCompanyPython"

    def get_steps(self) -> dex.StepList[DeleteCompanyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the found result."
class _GetActivityPagingTokenCompleted(dex.Step[QueryResult[ActivityPagingToken]]):
    def get_step_type(self) -> str:
        return "MarketoGetActivityPagingTokenCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivityPagingToken]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetActivityPagingTokenFlow(dex.Flow[GetActivityPagingTokenInput]):
    """Get an activity cursor for an ISO 8601 date and time."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetActivityPagingTokenCompleted()
        self._operation = new_get_activity_paging_token_step(
            step_type="MarketoGetActivityPagingToken",
            step_input_type=GetActivityPagingTokenInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Get an activity cursor for an ISO 8601 date and time.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoGetActivityPagingTokenPython"

    def get_steps(self) -> dex.StepList[GetActivityPagingTokenInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the found result."
class _ListActivityTypesCompleted(dex.Step[QueryResult[ActivityTypes]]):
    def get_step_type(self) -> str:
        return "MarketoListActivityTypesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivityTypes]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListActivityTypesFlow(dex.Flow[ListActivityTypesInput]):
    """List activity type IDs and names without provider attributes."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListActivityTypesCompleted()
        self._operation = new_list_activity_types_step(
            step_type="MarketoListActivityTypes",
            step_input_type=ListActivityTypesInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "List activity type IDs and names without provider attributes.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoListActivityTypesPython"

    def get_steps(self) -> dex.StepList[ListActivityTypesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the found result."
class _ListActivitiesCompleted(dex.Step[QueryResult[ActivityPage]]):
    def get_step_type(self) -> str:
        return "MarketoListActivitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivityPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListActivitiesFlow(dex.Flow[ListActivitiesInput]):
    """Read selected metadata from one page of Marketo activities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListActivitiesCompleted()
        self._operation = new_list_activities_step(
            step_type="MarketoListActivities",
            step_input_type=ListActivitiesInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Read selected metadata from one page of Marketo activities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoListActivitiesPython"

    def get_steps(self) -> dex.StepList[ListActivitiesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the created result."
class _CreateLeadCompleted(dex.Step[MutationResult[CreatedLead]]):
    def get_step_type(self) -> str:
        return "MarketoCreateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedLead]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateLeadFlow(dex.Flow[CreateLeadInput]):
    """Create one lead by email with createOnly and bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateLeadCompleted()
        self._operation = new_create_lead_step(
            step_type="MarketoCreateLead",
            step_input_type=CreateLeadInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Create one lead by email with createOnly and bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoCreateLeadPython"

    def get_steps(self) -> dex.StepList[CreateLeadInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the synced result."
class _UpsertLeadByEmailCompleted(dex.Step[MutationResult[SyncedLead]]):
    def get_step_type(self) -> str:
        return "MarketoUpsertLeadByEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SyncedLead]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertLeadByEmailFlow(dex.Flow[UpsertLeadByEmailInput]):
    """Set the selected name fields of one lead by email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertLeadByEmailCompleted()
        self._operation = new_upsert_lead_by_email_step(
            step_type="MarketoUpsertLeadByEmail",
            step_input_type=UpsertLeadByEmailInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Set the selected name fields of one lead by email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            synced=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoUpsertLeadByEmailPython"

    def get_steps(self) -> dex.StepList[UpsertLeadByEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the found result."
class _FindLeadsByEmailCompleted(dex.Step[QueryResult[LeadProfilesPage]]):
    def get_step_type(self) -> str:
        return "MarketoFindLeadsByEmailCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LeadProfilesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class FindLeadsByEmailFlow(dex.Flow[FindLeadsByEmailInput]):
    """Read one page of lead IDs and names for the given email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _FindLeadsByEmailCompleted()
        self._operation = new_find_leads_by_email_step(
            step_type="MarketoFindLeadsByEmail",
            step_input_type=FindLeadsByEmailInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Read one page of lead IDs and names for the given email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoFindLeadsByEmailPython"

    def get_steps(self) -> dex.StepList[FindLeadsByEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
# dex:explanation text:"Return the updated result."
class _UpdateLeadCompleted(dex.Step[MutationResult[UpdatedLead]]):
    def get_step_type(self) -> str:
        return "MarketoUpdateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedLead]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateLeadFlow(dex.Flow[UpdateLeadInput]):
    """Set the selected names of one lead by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateLeadCompleted()
        self._operation = new_update_lead_step(
            step_type="MarketoUpdateLead",
            step_input_type=UpdateLeadInput,
            annotations={
                "groupId": "adobe-marketo",
                "groupLabel": "Adobe Marketo",
                "explanation": "Set the selected names of one lead by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "MarketoUpdateLeadPython"

    def get_steps(self) -> dex.StepList[UpdateLeadInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
