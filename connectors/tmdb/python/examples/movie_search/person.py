# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Search TMDB and fetch details for the first matching person."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.tmdb import (
    Connection,
    GetPersonInput,
    PeoplePage,
    Person,
    SearchPeopleInput,
    new_get_person_step,
    new_search_people_step,
)

CONNECTION_NAME = "tmdb"


# dex:group group-id:catalog group-label:"TMDB"
# dex:explanation text:"Choose the first matching person or complete an empty search."
class _SelectPerson(dex.Step[QueryResult[PeoplePage]]):
    def get_step_type(self) -> str:
        return "SelectFirstPerson"

    def execute(self, context: dex.Context, input: QueryResult[PeoplePage]) -> dex.StepDecision:
        if not input.value.results:
            return dex.graceful_complete()
        return dex.go_to(dex.StepRef("GetPerson"), GetPersonInput(input.value.results[0].id))


# dex:group group-id:catalog group-label:"TMDB"
# dex:explanation text:"Return the selected person details."
class _ReturnPerson(dex.Step[QueryResult[Person]]):
    def get_step_type(self) -> str:
        return "ReturnPerson"

    def execute(self, context: dex.Context, input: QueryResult[Person]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class FindPersonFlow(dex.Flow[SearchPeopleInput]):
    """Search TMDB and fetch details for the first matching person."""

    def __init__(self, connection: Connection) -> None:
        self._select = _SelectPerson()
        self._complete = _ReturnPerson()
        self._search = new_search_people_step(
            step_type="SearchPeople",
            step_input_type=SearchPeopleInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={"groupId": "catalog", "groupLabel": "TMDB", "explanation": "Search for a person."},
            searched=self._select,
        )
        self._lookup = new_get_person_step(
            step_type="GetPerson",
            step_input_type=GetPersonInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={"groupId": "catalog", "groupLabel": "TMDB", "explanation": "Read person details."},
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonTMDBFindPerson"

    def get_steps(self) -> dex.StepList[SearchPeopleInput]:
        return dex.StepList.start_step(self._search).other_steps(self._select, self._lookup, self._complete)
