# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Jotform read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.jotform import (
    Connection,
    CreateFormInput,
    CreateSubmissionInput,
    FormMetadata,
    GetFormInput,
    GetSubmissionInput,
    ListFormSubmissionsInput,
    SubmissionsPage,
    UpdateFormTitleInput,
    UpdateSubmissionInput,
    WriteResult,
    new_create_form_step,
    new_create_submission_step,
    new_delete_form_step,
    new_delete_submission_step,
    new_get_form_step,
    new_list_form_submissions_step,
    new_update_form_title_step,
    new_update_submission_step,
)

CONNECTION_NAME = "jotform"


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the found result."
class _GetFormCompleted(dex.Step[QueryResult[FormMetadata]]):
    def get_step_type(self) -> str:
        return "JotformGetFormCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FormMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetFormFlow(dex.Flow[GetFormInput]):
    """Read Jotform form identity, title, and status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetFormCompleted()
        self._operation = new_get_form_step(
            step_type="JotformGetForm",
            step_input_type=GetFormInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Read Jotform form identity, title, and status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformGetFormPython"

    def get_steps(self) -> dex.StepList[GetFormInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the listed result."
class _ListFormSubmissionsCompleted(dex.Step[QueryResult[SubmissionsPage]]):
    def get_step_type(self) -> str:
        return "JotformListFormSubmissionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubmissionsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFormSubmissionsFlow(dex.Flow[ListFormSubmissionsInput]):
    """List one page of Jotform submission metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFormSubmissionsCompleted()
        self._operation = new_list_form_submissions_step(
            step_type="JotformListFormSubmissions",
            step_input_type=ListFormSubmissionsInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "List one page of Jotform submission metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformListFormSubmissionsPython"

    def get_steps(self) -> dex.StepList[ListFormSubmissionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the created result."
class _CreateFormCompleted(dex.Step[MutationResult[WriteResult]]):
    def get_step_type(self) -> str:
        return "JotformCreateFormCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFormFlow(dex.Flow[CreateFormInput]):
    """Create a titled Jotform form with the default questions."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFormCompleted()
        self._operation = new_create_form_step(
            step_type="JotformCreateForm",
            step_input_type=CreateFormInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Create a titled Jotform form with the default questions.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformCreateFormPython"

    def get_steps(self) -> dex.StepList[CreateFormInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the updated result."
class _UpdateFormTitleCompleted(dex.Step[MutationResult[WriteResult]]):
    def get_step_type(self) -> str:
        return "JotformUpdateFormTitleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateFormTitleFlow(dex.Flow[UpdateFormTitleInput]):
    """Replace the title of a Jotform form."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateFormTitleCompleted()
        self._operation = new_update_form_title_step(
            step_type="JotformUpdateFormTitle",
            step_input_type=UpdateFormTitleInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Replace the title of a Jotform form.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformUpdateFormTitlePython"

    def get_steps(self) -> dex.StepList[UpdateFormTitleInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the deleted result."
class _DeleteFormCompleted(dex.Step[MutationResult[WriteResult]]):
    def get_step_type(self) -> str:
        return "JotformDeleteFormCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFormFlow(dex.Flow[GetFormInput]):
    """Delete a Jotform form by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFormCompleted()
        self._operation = new_delete_form_step(
            step_type="JotformDeleteForm",
            step_input_type=GetFormInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Delete a Jotform form by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformDeleteFormPython"

    def get_steps(self) -> dex.StepList[GetFormInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the created result."
class _CreateSubmissionCompleted(dex.Step[MutationResult[WriteResult]]):
    def get_step_type(self) -> str:
        return "JotformCreateSubmissionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSubmissionFlow(dex.Flow[CreateSubmissionInput]):
    """Submit answers to a Jotform form."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSubmissionCompleted()
        self._operation = new_create_submission_step(
            step_type="JotformCreateSubmission",
            step_input_type=CreateSubmissionInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Submit answers to a Jotform form.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformCreateSubmissionPython"

    def get_steps(self) -> dex.StepList[CreateSubmissionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the updated result."
class _UpdateSubmissionCompleted(dex.Step[MutationResult[WriteResult]]):
    def get_step_type(self) -> str:
        return "JotformUpdateSubmissionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSubmissionFlow(dex.Flow[UpdateSubmissionInput]):
    """Replace selected answers on a Jotform submission."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSubmissionCompleted()
        self._operation = new_update_submission_step(
            step_type="JotformUpdateSubmission",
            step_input_type=UpdateSubmissionInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Replace selected answers on a Jotform submission.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformUpdateSubmissionPython"

    def get_steps(self) -> dex.StepList[UpdateSubmissionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:jotform group-label:"Jotform"
# dex:explanation text:"Return the deleted result."
class _DeleteSubmissionCompleted(dex.Step[MutationResult[WriteResult]]):
    def get_step_type(self) -> str:
        return "JotformDeleteSubmissionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[WriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSubmissionFlow(dex.Flow[GetSubmissionInput]):
    """Delete a Jotform submission by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSubmissionCompleted()
        self._operation = new_delete_submission_step(
            step_type="JotformDeleteSubmission",
            step_input_type=GetSubmissionInput,
            annotations={
                "groupId": "jotform",
                "groupLabel": "Jotform",
                "explanation": "Delete a Jotform submission by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "JotformDeleteSubmissionPython"

    def get_steps(self) -> dex.StepList[GetSubmissionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
