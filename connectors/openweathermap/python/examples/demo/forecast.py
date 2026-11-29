# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read a five-day OpenWeatherMap forecast using the named project connection."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.openweathermap import Connection, ForecastOutput, WeatherInput, new_get_forecast_step

CONNECTION_NAME = "openweathermap"


# dex:group group-id:weather group-label:"Weather"
# dex:explanation text:"Return the ordered forecast entries and their UTC timestamps."
class _ReturnForecast(dex.Step[QueryResult[ForecastOutput]]):
    def get_step_type(self) -> str:
        return "ReturnForecast"

    def execute(self, context: dex.Context, input: QueryResult[ForecastOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ForecastFlow(dex.Flow[WeatherInput]):
    """Read the three-hour forecast points for the supplied coordinates."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _ReturnForecast()
        self._read = new_get_forecast_step(
            step_type="ReadForecast",
            step_input_type=WeatherInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            annotations={
                "groupId": "weather",
                "groupLabel": "Weather",
                "explanation": "Read forecast points.",
            },
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "OpenWeatherMapPythonForecast"

    def get_steps(self) -> dex.StepList[WeatherInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
