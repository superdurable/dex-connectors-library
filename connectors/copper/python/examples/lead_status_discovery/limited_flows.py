# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Copper metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.copper import (
    CompanyMetadata,
    Connection,
    CreateCompanyInput,
    CreateLeadInput,
    CreateOpportunityInput,
    CreatePersonInput,
    CreateProjectInput,
    CreateTaskInput,
    LeadMetadata,
    OpportunityMetadata,
    PersonMetadata,
    ProjectMetadata,
    TaskMetadata,
    new_create_company_step,
    new_create_lead_step,
    new_create_opportunity_step,
    new_create_person_step,
    new_create_project_step,
    new_create_task_step,
)

CONNECTION_NAME = "copper"


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _CreateCompanyCompleted(dex.Step[MutationResult[CompanyMetadata]]):
    def get_step_type(self) -> str:
        return "CopperCreateCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCompanyFlow(dex.Flow[CreateCompanyInput]):
    """Create a Copper company."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCompanyCompleted()
        self._operation = new_create_company_step(
            step_type="CopperCreateCompany",
            step_input_type=CreateCompanyInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Create a Copper company.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperCreateCompanyPython"

    def get_steps(self) -> dex.StepList[CreateCompanyInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _CreatePersonCompleted(dex.Step[MutationResult[PersonMetadata]]):
    def get_step_type(self) -> str:
        return "CopperCreatePersonCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PersonMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePersonFlow(dex.Flow[CreatePersonInput]):
    """Create a Copper person."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePersonCompleted()
        self._operation = new_create_person_step(
            step_type="CopperCreatePerson",
            step_input_type=CreatePersonInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Create a Copper person.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperCreatePersonPython"

    def get_steps(self) -> dex.StepList[CreatePersonInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _CreateTaskCompleted(dex.Step[MutationResult[TaskMetadata]]):
    def get_step_type(self) -> str:
        return "CopperCreateTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTaskFlow(dex.Flow[CreateTaskInput]):
    """Create a Copper task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTaskCompleted()
        self._operation = new_create_task_step(
            step_type="CopperCreateTask",
            step_input_type=CreateTaskInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Create a Copper task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperCreateTaskPython"

    def get_steps(self) -> dex.StepList[CreateTaskInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _CreateProjectCompleted(dex.Step[MutationResult[ProjectMetadata]]):
    def get_step_type(self) -> str:
        return "CopperCreateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProjectFlow(dex.Flow[CreateProjectInput]):
    """Create a Copper project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProjectCompleted()
        self._operation = new_create_project_step(
            step_type="CopperCreateProject",
            step_input_type=CreateProjectInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Create a Copper project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperCreateProjectPython"

    def get_steps(self) -> dex.StepList[CreateProjectInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _CreateOpportunityCompleted(dex.Step[MutationResult[OpportunityMetadata]]):
    def get_step_type(self) -> str:
        return "CopperCreateOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OpportunityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOpportunityFlow(dex.Flow[CreateOpportunityInput]):
    """Create a Copper opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOpportunityCompleted()
        self._operation = new_create_opportunity_step(
            step_type="CopperCreateOpportunity",
            step_input_type=CreateOpportunityInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Create a Copper opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperCreateOpportunityPython"

    def get_steps(self) -> dex.StepList[CreateOpportunityInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _CreateLeadCompleted(dex.Step[MutationResult[LeadMetadata]]):
    def get_step_type(self) -> str:
        return "CopperCreateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateLeadFlow(dex.Flow[CreateLeadInput]):
    """Create a Copper lead."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateLeadCompleted()
        self._operation = new_create_lead_step(
            step_type="CopperCreateLead",
            step_input_type=CreateLeadInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Create a Copper lead.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperCreateLeadPython"

    def get_steps(self) -> dex.StepList[CreateLeadInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
