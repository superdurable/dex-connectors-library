# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Search TMDB and fetch details for the first matching series."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.tmdb import (
    Connection,
    GetTVInput,
    SearchTVInput,
    TVPage,
    TVSeries,
    new_get_tv_step,
    new_search_tv_step,
)

CONNECTION_NAME = "tmdb"


# dex:group group-id:catalog group-label:"TMDB"
# dex:explanation text:"Choose the first matching series or complete an empty search."
class _SelectSeries(dex.Step[QueryResult[TVPage]]):
    def get_step_type(self) -> str:
        return "SelectFirstSeries"

    def execute(self, context: dex.Context, input: QueryResult[TVPage]) -> dex.StepDecision:
        if not input.value.results:
            return dex.graceful_complete()
        return dex.go_to(dex.StepRef("GetTV"), GetTVInput(input.value.results[0].id))


# dex:group group-id:catalog group-label:"TMDB"
# dex:explanation text:"Return the selected series details."
class _ReturnSeries(dex.Step[QueryResult[TVSeries]]):
    def get_step_type(self) -> str:
        return "ReturnSeries"

    def execute(self, context: dex.Context, input: QueryResult[TVSeries]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class FindSeriesFlow(dex.Flow[SearchTVInput]):
    """Search TMDB and fetch details for the first matching series."""

    def __init__(self, connection: Connection) -> None:
        self._select = _SelectSeries()
        self._complete = _ReturnSeries()
        self._search = new_search_tv_step(
            step_type="SearchTV",
            step_input_type=SearchTVInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={"groupId": "catalog", "groupLabel": "TMDB", "explanation": "Search for a series."},
            searched=self._select,
        )
        self._lookup = new_get_tv_step(
            step_type="GetTV",
            step_input_type=GetTVInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={"groupId": "catalog", "groupLabel": "TMDB", "explanation": "Read series details."},
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonTMDBFindSeries"

    def get_steps(self) -> dex.StepList[SearchTVInput]:
        return dex.StepList.start_step(self._search).other_steps(self._select, self._lookup, self._complete)
