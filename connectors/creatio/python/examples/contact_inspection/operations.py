# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Creatio management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.creatio import (
    AccountsPage,
    AccountSummary,
    AccountWriteOutput,
    ActivitiesPage,
    ActivitySummary,
    ActivityWriteOutput,
    Connection,
    ContactsPage,
    ContactSummary,
    ContactWriteOutput,
    CreateAccountInput,
    CreateActivityInput,
    CreateContactInput,
    CreateLeadInput,
    CreateOpportunityInput,
    DeleteAccountInput,
    DeleteActivityInput,
    DeleteContactInput,
    DeleteLeadInput,
    DeleteOpportunityInput,
    GetAccountInput,
    GetActivityInput,
    GetLeadInput,
    GetOpportunityInput,
    LeadsPage,
    LeadSummary,
    LeadWriteOutput,
    ListAccountsInput,
    ListActivitiesInput,
    ListContactsInput,
    ListLeadsInput,
    ListOpportunitiesInput,
    OpportunitiesPage,
    OpportunitySummary,
    OpportunityWriteOutput,
    UpdateAccountInput,
    UpdateActivityInput,
    UpdateContactInput,
    UpdateLeadInput,
    UpdateOpportunityInput,
    new_create_account_step,
    new_create_activity_step,
    new_create_contact_step,
    new_create_lead_step,
    new_create_opportunity_step,
    new_delete_account_step,
    new_delete_activity_step,
    new_delete_contact_step,
    new_delete_lead_step,
    new_delete_opportunity_step,
    new_get_account_step,
    new_get_activity_step,
    new_get_lead_step,
    new_get_opportunity_step,
    new_list_accounts_step,
    new_list_activities_step,
    new_list_contacts_step,
    new_list_leads_step,
    new_list_opportunities_step,
    new_update_account_step,
    new_update_activity_step,
    new_update_contact_step,
    new_update_lead_step,
    new_update_opportunity_step,
)

CONNECTION_NAME = "creatio"


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _GetLeadCompleted(dex.Step[QueryResult[LeadSummary]]):
    def get_step_type(self) -> str:
        return "CreatioGetLeadCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LeadSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetLeadFlow(dex.Flow[GetLeadInput]):
    """Read one lead's UUID and name through OData 4."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetLeadCompleted()
        self._operation = new_get_lead_step(
            step_type="CreatioGetLead",
            step_input_type=GetLeadInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one lead's UUID and name through OData 4.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioGetLeadPython"

    def get_steps(self) -> dex.StepList[GetLeadInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _ListLeadsCompleted(dex.Step[QueryResult[LeadsPage]]):
    def get_step_type(self) -> str:
        return "CreatioListLeadsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LeadsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListLeadsFlow(dex.Flow[ListLeadsInput]):
    """Read one bounded page of lead IDs and names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListLeadsCompleted()
        self._operation = new_list_leads_step(
            step_type="CreatioListLeads",
            step_input_type=ListLeadsInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one bounded page of lead IDs and names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioListLeadsPython"

    def get_steps(self) -> dex.StepList[ListLeadsInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _CreateLeadCompleted(dex.Step[MutationResult[LeadSummary]]):
    def get_step_type(self) -> str:
        return "CreatioCreateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateLeadFlow(dex.Flow[CreateLeadInput]):
    """Create one lead with a bounded send count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateLeadCompleted()
        self._operation = new_create_lead_step(
            step_type="CreatioCreateLead",
            step_input_type=CreateLeadInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Create one lead with a bounded send count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioCreateLeadPython"

    def get_steps(self) -> dex.StepList[CreateLeadInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _UpdateLeadCompleted(dex.Step[MutationResult[LeadWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioUpdateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateLeadFlow(dex.Flow[UpdateLeadInput]):
    """Patch selected Lead fields while preserving other fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateLeadCompleted()
        self._operation = new_update_lead_step(
            step_type="CreatioUpdateLead",
            step_input_type=UpdateLeadInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Patch selected Lead fields while preserving other fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioUpdateLeadPython"

    def get_steps(self) -> dex.StepList[UpdateLeadInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _DeleteLeadCompleted(dex.Step[MutationResult[LeadWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioDeleteLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteLeadFlow(dex.Flow[DeleteLeadInput]):
    """Permanently delete one Lead by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteLeadCompleted()
        self._operation = new_delete_lead_step(
            step_type="CreatioDeleteLead",
            step_input_type=DeleteLeadInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Permanently delete one Lead by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioDeleteLeadPython"

    def get_steps(self) -> dex.StepList[DeleteLeadInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _GetAccountCompleted(dex.Step[QueryResult[AccountSummary]]):
    def get_step_type(self) -> str:
        return "CreatioGetAccountCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AccountSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAccountFlow(dex.Flow[GetAccountInput]):
    """Read one account's UUID and name through OData 4."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAccountCompleted()
        self._operation = new_get_account_step(
            step_type="CreatioGetAccount",
            step_input_type=GetAccountInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one account's UUID and name through OData 4.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioGetAccountPython"

    def get_steps(self) -> dex.StepList[GetAccountInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _ListAccountsCompleted(dex.Step[QueryResult[AccountsPage]]):
    def get_step_type(self) -> str:
        return "CreatioListAccountsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AccountsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAccountsFlow(dex.Flow[ListAccountsInput]):
    """Read one bounded page of account IDs and names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAccountsCompleted()
        self._operation = new_list_accounts_step(
            step_type="CreatioListAccounts",
            step_input_type=ListAccountsInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one bounded page of account IDs and names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioListAccountsPython"

    def get_steps(self) -> dex.StepList[ListAccountsInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _CreateAccountCompleted(dex.Step[MutationResult[AccountSummary]]):
    def get_step_type(self) -> str:
        return "CreatioCreateAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AccountSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAccountFlow(dex.Flow[CreateAccountInput]):
    """Create one account with a bounded send count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAccountCompleted()
        self._operation = new_create_account_step(
            step_type="CreatioCreateAccount",
            step_input_type=CreateAccountInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Create one account with a bounded send count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioCreateAccountPython"

    def get_steps(self) -> dex.StepList[CreateAccountInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _UpdateAccountCompleted(dex.Step[MutationResult[AccountWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioUpdateAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AccountWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAccountFlow(dex.Flow[UpdateAccountInput]):
    """Patch selected Account fields while preserving other fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAccountCompleted()
        self._operation = new_update_account_step(
            step_type="CreatioUpdateAccount",
            step_input_type=UpdateAccountInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Patch selected Account fields while preserving other fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioUpdateAccountPython"

    def get_steps(self) -> dex.StepList[UpdateAccountInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _DeleteAccountCompleted(dex.Step[MutationResult[AccountWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioDeleteAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AccountWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAccountFlow(dex.Flow[DeleteAccountInput]):
    """Permanently delete one Account by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAccountCompleted()
        self._operation = new_delete_account_step(
            step_type="CreatioDeleteAccount",
            step_input_type=DeleteAccountInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Permanently delete one Account by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioDeleteAccountPython"

    def get_steps(self) -> dex.StepList[DeleteAccountInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _GetOpportunityCompleted(dex.Step[QueryResult[OpportunitySummary]]):
    def get_step_type(self) -> str:
        return "CreatioGetOpportunityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunitySummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOpportunityFlow(dex.Flow[GetOpportunityInput]):
    """Read one opportunity's UUID and name through OData 4."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOpportunityCompleted()
        self._operation = new_get_opportunity_step(
            step_type="CreatioGetOpportunity",
            step_input_type=GetOpportunityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one opportunity's UUID and name through OData 4.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioGetOpportunityPython"

    def get_steps(self) -> dex.StepList[GetOpportunityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _ListOpportunitiesCompleted(dex.Step[QueryResult[OpportunitiesPage]]):
    def get_step_type(self) -> str:
        return "CreatioListOpportunitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunitiesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOpportunitiesFlow(dex.Flow[ListOpportunitiesInput]):
    """Read one bounded page of opportunity IDs and names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOpportunitiesCompleted()
        self._operation = new_list_opportunities_step(
            step_type="CreatioListOpportunities",
            step_input_type=ListOpportunitiesInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one bounded page of opportunity IDs and names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioListOpportunitiesPython"

    def get_steps(self) -> dex.StepList[ListOpportunitiesInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _CreateOpportunityCompleted(dex.Step[MutationResult[OpportunitySummary]]):
    def get_step_type(self) -> str:
        return "CreatioCreateOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OpportunitySummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOpportunityFlow(dex.Flow[CreateOpportunityInput]):
    """Create one opportunity with a bounded send count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOpportunityCompleted()
        self._operation = new_create_opportunity_step(
            step_type="CreatioCreateOpportunity",
            step_input_type=CreateOpportunityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Create one opportunity with a bounded send count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioCreateOpportunityPython"

    def get_steps(self) -> dex.StepList[CreateOpportunityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _UpdateOpportunityCompleted(dex.Step[MutationResult[OpportunityWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioUpdateOpportunityCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[OpportunityWriteOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOpportunityFlow(dex.Flow[UpdateOpportunityInput]):
    """Patch selected Opportunity fields while preserving other fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOpportunityCompleted()
        self._operation = new_update_opportunity_step(
            step_type="CreatioUpdateOpportunity",
            step_input_type=UpdateOpportunityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Patch selected Opportunity fields while preserving other fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioUpdateOpportunityPython"

    def get_steps(self) -> dex.StepList[UpdateOpportunityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _DeleteOpportunityCompleted(dex.Step[MutationResult[OpportunityWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioDeleteOpportunityCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[OpportunityWriteOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOpportunityFlow(dex.Flow[DeleteOpportunityInput]):
    """Permanently delete one Opportunity by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOpportunityCompleted()
        self._operation = new_delete_opportunity_step(
            step_type="CreatioDeleteOpportunity",
            step_input_type=DeleteOpportunityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Permanently delete one Opportunity by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioDeleteOpportunityPython"

    def get_steps(self) -> dex.StepList[DeleteOpportunityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _GetActivityCompleted(dex.Step[QueryResult[ActivitySummary]]):
    def get_step_type(self) -> str:
        return "CreatioGetActivityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivitySummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetActivityFlow(dex.Flow[GetActivityInput]):
    """Read one activity's UUID and title through OData 4."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetActivityCompleted()
        self._operation = new_get_activity_step(
            step_type="CreatioGetActivity",
            step_input_type=GetActivityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one activity's UUID and title through OData 4.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioGetActivityPython"

    def get_steps(self) -> dex.StepList[GetActivityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _ListActivitiesCompleted(dex.Step[QueryResult[ActivitiesPage]]):
    def get_step_type(self) -> str:
        return "CreatioListActivitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivitiesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListActivitiesFlow(dex.Flow[ListActivitiesInput]):
    """Read one bounded page of activity IDs and titles."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListActivitiesCompleted()
        self._operation = new_list_activities_step(
            step_type="CreatioListActivities",
            step_input_type=ListActivitiesInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one bounded page of activity IDs and titles.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioListActivitiesPython"

    def get_steps(self) -> dex.StepList[ListActivitiesInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _CreateActivityCompleted(dex.Step[MutationResult[ActivitySummary]]):
    def get_step_type(self) -> str:
        return "CreatioCreateActivityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ActivitySummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateActivityFlow(dex.Flow[CreateActivityInput]):
    """Create one activity with a bounded send count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateActivityCompleted()
        self._operation = new_create_activity_step(
            step_type="CreatioCreateActivity",
            step_input_type=CreateActivityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Create one activity with a bounded send count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioCreateActivityPython"

    def get_steps(self) -> dex.StepList[CreateActivityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _UpdateActivityCompleted(dex.Step[MutationResult[ActivityWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioUpdateActivityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ActivityWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateActivityFlow(dex.Flow[UpdateActivityInput]):
    """Patch selected Activity fields while preserving other fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateActivityCompleted()
        self._operation = new_update_activity_step(
            step_type="CreatioUpdateActivity",
            step_input_type=UpdateActivityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Patch selected Activity fields while preserving other fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioUpdateActivityPython"

    def get_steps(self) -> dex.StepList[UpdateActivityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _DeleteActivityCompleted(dex.Step[MutationResult[ActivityWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioDeleteActivityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ActivityWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteActivityFlow(dex.Flow[DeleteActivityInput]):
    """Permanently delete one Activity by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteActivityCompleted()
        self._operation = new_delete_activity_step(
            step_type="CreatioDeleteActivity",
            step_input_type=DeleteActivityInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Permanently delete one Activity by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioDeleteActivityPython"

    def get_steps(self) -> dex.StepList[DeleteActivityInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsPage]]):
    def get_step_type(self) -> str:
        return "CreatioListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """Read one bounded page of contact IDs, names, and emails."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="CreatioListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Read one bounded page of contact IDs, names, and emails.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _CreateContactCompleted(dex.Step[MutationResult[ContactSummary]]):
    def get_step_type(self) -> str:
        return "CreatioCreateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create one contact with a bounded send count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactCompleted()
        self._operation = new_create_contact_step(
            step_type="CreatioCreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Create one contact with a bounded send count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioCreateContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _UpdateContactCompleted(dex.Step[MutationResult[ContactWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioUpdateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Patch selected Contact fields while preserving other fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactCompleted()
        self._operation = new_update_contact_step(
            step_type="CreatioUpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Patch selected Contact fields while preserving other fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioUpdateContactPython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:creatio group-label:"Creatio"
# dex:explanation text:"Return the successful result."
class _DeleteContactCompleted(dex.Step[MutationResult[ContactWriteOutput]]):
    def get_step_type(self) -> str:
        return "CreatioDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactWriteOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Permanently delete one Contact by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="CreatioDeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "creatio",
                "groupLabel": "Creatio",
                "explanation": "Permanently delete one Contact by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CreatioDeleteContactPython"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        """Register the Creatio operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
