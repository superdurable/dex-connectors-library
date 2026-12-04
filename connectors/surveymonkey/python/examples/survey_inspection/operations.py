# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable SurveyMonkey resource Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.surveymonkey import (
    CollectorMetadata,
    CollectorsPage,
    Connection,
    CreateCollectorInput,
    CreateSurveyInput,
    DeleteCollectorInput,
    DeleteCollectorOutput,
    DeleteResponseInput,
    DeleteResponseOutput,
    DeleteSurveyInput,
    DeleteSurveyOutput,
    GetCollectorInput,
    GetSurveyInput,
    ListCollectorsInput,
    ListResponsesInput,
    ResponseIDsPage,
    SurveyMetadata,
    UpdateCollectorInput,
    UpdateSurveyInput,
    new_create_collector_step,
    new_create_survey_step,
    new_delete_collector_step,
    new_delete_response_step,
    new_delete_survey_step,
    new_get_collector_step,
    new_get_survey_step,
    new_list_collectors_step,
    new_list_responses_step,
    new_update_collector_step,
    new_update_survey_step,
)

CONNECTION_NAME = "surveymonkey"


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the found result."
class _GetSurveyCompleted(dex.Step[QueryResult[SurveyMetadata]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyGetSurveyCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SurveyMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSurveyFlow(dex.Flow[GetSurveyInput]):
    """Read one survey's metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSurveyCompleted()
        self._operation = new_get_survey_step(
            step_type="SurveyMonkeyGetSurvey",
            step_input_type=GetSurveyInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Read one survey's metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyGetSurveyPython"

    def get_steps(self) -> dex.StepList[GetSurveyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the created result."
class _CreateSurveyCompleted(dex.Step[MutationResult[SurveyMetadata]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyCreateSurveyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SurveyMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSurveyFlow(dex.Flow[CreateSurveyInput]):
    """Create an empty survey with a title."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSurveyCompleted()
        self._operation = new_create_survey_step(
            step_type="SurveyMonkeyCreateSurvey",
            step_input_type=CreateSurveyInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Create an empty survey with a title.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyCreateSurveyPython"

    def get_steps(self) -> dex.StepList[CreateSurveyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the updated result."
class _UpdateSurveyCompleted(dex.Step[MutationResult[SurveyMetadata]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyUpdateSurveyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SurveyMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSurveyFlow(dex.Flow[UpdateSurveyInput]):
    """Replace the survey title."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSurveyCompleted()
        self._operation = new_update_survey_step(
            step_type="SurveyMonkeyUpdateSurvey",
            step_input_type=UpdateSurveyInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Replace the survey title.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyUpdateSurveyPython"

    def get_steps(self) -> dex.StepList[UpdateSurveyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the deleted result."
class _DeleteSurveyCompleted(dex.Step[MutationResult[DeleteSurveyOutput]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyDeleteSurveyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteSurveyOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSurveyFlow(dex.Flow[DeleteSurveyInput]):
    """Delete a survey by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSurveyCompleted()
        self._operation = new_delete_survey_step(
            step_type="SurveyMonkeyDeleteSurvey",
            step_input_type=DeleteSurveyInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Delete a survey by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyDeleteSurveyPython"

    def get_steps(self) -> dex.StepList[DeleteSurveyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the listed result."
class _ListCollectorsCompleted(dex.Step[QueryResult[CollectorsPage]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyListCollectorsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CollectorsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCollectorsFlow(dex.Flow[ListCollectorsInput]):
    """List one page of a survey's collectors."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCollectorsCompleted()
        self._operation = new_list_collectors_step(
            step_type="SurveyMonkeyListCollectors",
            step_input_type=ListCollectorsInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "List one page of a survey's collectors.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyListCollectorsPython"

    def get_steps(self) -> dex.StepList[ListCollectorsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the found result."
class _GetCollectorCompleted(dex.Step[QueryResult[CollectorMetadata]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyGetCollectorCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CollectorMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCollectorFlow(dex.Flow[GetCollectorInput]):
    """Read a collector's metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCollectorCompleted()
        self._operation = new_get_collector_step(
            step_type="SurveyMonkeyGetCollector",
            step_input_type=GetCollectorInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Read a collector's metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyGetCollectorPython"

    def get_steps(self) -> dex.StepList[GetCollectorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the created result."
class _CreateCollectorCompleted(dex.Step[MutationResult[CollectorMetadata]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyCreateCollectorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CollectorMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCollectorFlow(dex.Flow[CreateCollectorInput]):
    """Create a named weblink collector."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCollectorCompleted()
        self._operation = new_create_collector_step(
            step_type="SurveyMonkeyCreateCollector",
            step_input_type=CreateCollectorInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Create a named weblink collector.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyCreateCollectorPython"

    def get_steps(self) -> dex.StepList[CreateCollectorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the updated result."
class _UpdateCollectorCompleted(dex.Step[MutationResult[CollectorMetadata]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyUpdateCollectorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CollectorMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCollectorFlow(dex.Flow[UpdateCollectorInput]):
    """Replace the collector name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCollectorCompleted()
        self._operation = new_update_collector_step(
            step_type="SurveyMonkeyUpdateCollector",
            step_input_type=UpdateCollectorInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Replace the collector name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyUpdateCollectorPython"

    def get_steps(self) -> dex.StepList[UpdateCollectorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the deleted result."
class _DeleteCollectorCompleted(dex.Step[MutationResult[DeleteCollectorOutput]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyDeleteCollectorCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteCollectorOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCollectorFlow(dex.Flow[DeleteCollectorInput]):
    """Delete a collector by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCollectorCompleted()
        self._operation = new_delete_collector_step(
            step_type="SurveyMonkeyDeleteCollector",
            step_input_type=DeleteCollectorInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Delete a collector by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyDeleteCollectorPython"

    def get_steps(self) -> dex.StepList[DeleteCollectorInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the listed result."
class _ListResponsesCompleted(dex.Step[QueryResult[ResponseIDsPage]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyListResponsesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ResponseIDsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListResponsesFlow(dex.Flow[ListResponsesInput]):
    """List one page of response IDs."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListResponsesCompleted()
        self._operation = new_list_responses_step(
            step_type="SurveyMonkeyListResponses",
            step_input_type=ListResponsesInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "List one page of response IDs.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyListResponsesPython"

    def get_steps(self) -> dex.StepList[ListResponsesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:surveymonkey group-label:"SurveyMonkey"
# dex:explanation text:"Return the deleted result."
class _DeleteResponseCompleted(dex.Step[MutationResult[DeleteResponseOutput]]):
    def get_step_type(self) -> str:
        return "SurveyMonkeyDeleteResponseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteResponseOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteResponseFlow(dex.Flow[DeleteResponseInput]):
    """Delete a response from its collector."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteResponseCompleted()
        self._operation = new_delete_response_step(
            step_type="SurveyMonkeyDeleteResponse",
            step_input_type=DeleteResponseInput,
            annotations={
                "groupId": "surveymonkey",
                "groupLabel": "SurveyMonkey",
                "explanation": "Delete a response from its collector.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SurveyMonkeyDeleteResponsePython"

    def get_steps(self) -> dex.StepList[DeleteResponseInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
