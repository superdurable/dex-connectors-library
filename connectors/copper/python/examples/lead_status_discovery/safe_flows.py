# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Copper metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.copper import (
    CompanyMetadata,
    Connection,
    DeleteCompanyInput,
    DeleteCompanyOutput,
    DeleteLeadInput,
    DeleteLeadOutput,
    DeleteOpportunityInput,
    DeleteOpportunityOutput,
    DeletePersonInput,
    DeletePersonOutput,
    DeleteProjectInput,
    DeleteProjectOutput,
    DeleteTaskInput,
    DeleteTaskOutput,
    LeadMetadata,
    OpportunityMetadata,
    PersonMetadata,
    ProjectMetadata,
    TaskMetadata,
    UpdateCompanyInput,
    UpdateLeadInput,
    UpdateOpportunityInput,
    UpdatePersonInput,
    UpdateProjectInput,
    UpdateTaskInput,
    new_delete_company_step,
    new_delete_lead_step,
    new_delete_opportunity_step,
    new_delete_person_step,
    new_delete_project_step,
    new_delete_task_step,
    new_update_company_step,
    new_update_lead_step,
    new_update_opportunity_step,
    new_update_person_step,
    new_update_project_step,
    new_update_task_step,
)

CONNECTION_NAME = "copper"


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _UpdateCompanyCompleted(dex.Step[MutationResult[CompanyMetadata]]):
    def get_step_type(self) -> str:
        return "CopperUpdateCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCompanyFlow(dex.Flow[UpdateCompanyInput]):
    """Update a Copper company."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCompanyCompleted()
        self._operation = new_update_company_step(
            step_type="CopperUpdateCompany",
            step_input_type=UpdateCompanyInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Update a Copper company.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperUpdateCompanyPython"

    def get_steps(self) -> dex.StepList[UpdateCompanyInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _DeleteCompanyCompleted(dex.Step[MutationResult[DeleteCompanyOutput]]):
    def get_step_type(self) -> str:
        return "CopperDeleteCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteCompanyOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCompanyFlow(dex.Flow[DeleteCompanyInput]):
    """Delete a Copper company."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCompanyCompleted()
        self._operation = new_delete_company_step(
            step_type="CopperDeleteCompany",
            step_input_type=DeleteCompanyInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Delete a Copper company.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperDeleteCompanyPython"

    def get_steps(self) -> dex.StepList[DeleteCompanyInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _UpdatePersonCompleted(dex.Step[MutationResult[PersonMetadata]]):
    def get_step_type(self) -> str:
        return "CopperUpdatePersonCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PersonMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdatePersonFlow(dex.Flow[UpdatePersonInput]):
    """Update a Copper person."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdatePersonCompleted()
        self._operation = new_update_person_step(
            step_type="CopperUpdatePerson",
            step_input_type=UpdatePersonInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Update a Copper person.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperUpdatePersonPython"

    def get_steps(self) -> dex.StepList[UpdatePersonInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _DeletePersonCompleted(dex.Step[MutationResult[DeletePersonOutput]]):
    def get_step_type(self) -> str:
        return "CopperDeletePersonCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletePersonOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePersonFlow(dex.Flow[DeletePersonInput]):
    """Delete a Copper person."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePersonCompleted()
        self._operation = new_delete_person_step(
            step_type="CopperDeletePerson",
            step_input_type=DeletePersonInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Delete a Copper person.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperDeletePersonPython"

    def get_steps(self) -> dex.StepList[DeletePersonInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _UpdateTaskCompleted(dex.Step[MutationResult[TaskMetadata]]):
    def get_step_type(self) -> str:
        return "CopperUpdateTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTaskFlow(dex.Flow[UpdateTaskInput]):
    """Update a Copper task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTaskCompleted()
        self._operation = new_update_task_step(
            step_type="CopperUpdateTask",
            step_input_type=UpdateTaskInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Update a Copper task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperUpdateTaskPython"

    def get_steps(self) -> dex.StepList[UpdateTaskInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _DeleteTaskCompleted(dex.Step[MutationResult[DeleteTaskOutput]]):
    def get_step_type(self) -> str:
        return "CopperDeleteTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteTaskOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTaskFlow(dex.Flow[DeleteTaskInput]):
    """Delete a Copper task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTaskCompleted()
        self._operation = new_delete_task_step(
            step_type="CopperDeleteTask",
            step_input_type=DeleteTaskInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Delete a Copper task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperDeleteTaskPython"

    def get_steps(self) -> dex.StepList[DeleteTaskInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _UpdateProjectCompleted(dex.Step[MutationResult[ProjectMetadata]]):
    def get_step_type(self) -> str:
        return "CopperUpdateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProjectFlow(dex.Flow[UpdateProjectInput]):
    """Update a Copper project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProjectCompleted()
        self._operation = new_update_project_step(
            step_type="CopperUpdateProject",
            step_input_type=UpdateProjectInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Update a Copper project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperUpdateProjectPython"

    def get_steps(self) -> dex.StepList[UpdateProjectInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _DeleteProjectCompleted(dex.Step[MutationResult[DeleteProjectOutput]]):
    def get_step_type(self) -> str:
        return "CopperDeleteProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteProjectOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteProjectFlow(dex.Flow[DeleteProjectInput]):
    """Delete a Copper project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteProjectCompleted()
        self._operation = new_delete_project_step(
            step_type="CopperDeleteProject",
            step_input_type=DeleteProjectInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Delete a Copper project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperDeleteProjectPython"

    def get_steps(self) -> dex.StepList[DeleteProjectInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _UpdateOpportunityCompleted(dex.Step[MutationResult[OpportunityMetadata]]):
    def get_step_type(self) -> str:
        return "CopperUpdateOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OpportunityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOpportunityFlow(dex.Flow[UpdateOpportunityInput]):
    """Update a Copper opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOpportunityCompleted()
        self._operation = new_update_opportunity_step(
            step_type="CopperUpdateOpportunity",
            step_input_type=UpdateOpportunityInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Update a Copper opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperUpdateOpportunityPython"

    def get_steps(self) -> dex.StepList[UpdateOpportunityInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _DeleteOpportunityCompleted(dex.Step[MutationResult[DeleteOpportunityOutput]]):
    def get_step_type(self) -> str:
        return "CopperDeleteOpportunityCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DeleteOpportunityOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOpportunityFlow(dex.Flow[DeleteOpportunityInput]):
    """Delete a Copper opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOpportunityCompleted()
        self._operation = new_delete_opportunity_step(
            step_type="CopperDeleteOpportunity",
            step_input_type=DeleteOpportunityInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Delete a Copper opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperDeleteOpportunityPython"

    def get_steps(self) -> dex.StepList[DeleteOpportunityInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _UpdateLeadCompleted(dex.Step[MutationResult[LeadMetadata]]):
    def get_step_type(self) -> str:
        return "CopperUpdateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateLeadFlow(dex.Flow[UpdateLeadInput]):
    """Update a Copper lead."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateLeadCompleted()
        self._operation = new_update_lead_step(
            step_type="CopperUpdateLead",
            step_input_type=UpdateLeadInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Update a Copper lead.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperUpdateLeadPython"

    def get_steps(self) -> dex.StepList[UpdateLeadInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:copper group-label:"Copper"
# dex:explanation text:"Return the successful result."
class _DeleteLeadCompleted(dex.Step[MutationResult[DeleteLeadOutput]]):
    def get_step_type(self) -> str:
        return "CopperDeleteLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteLeadOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteLeadFlow(dex.Flow[DeleteLeadInput]):
    """Delete a Copper lead."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteLeadCompleted()
        self._operation = new_delete_lead_step(
            step_type="CopperDeleteLead",
            step_input_type=DeleteLeadInput,
            annotations={
                "groupId": "copper",
                "groupLabel": "Copper",
                "explanation": "Delete a Copper lead.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "CopperDeleteLeadPython"

    def get_steps(self) -> dex.StepList[DeleteLeadInput]:
        """Register the Copper operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
