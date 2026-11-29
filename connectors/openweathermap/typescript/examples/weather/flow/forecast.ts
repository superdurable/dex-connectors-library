// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { forecastJSONCodec, newGetForecastStep, type Connection, type ForecastOutput, type WeatherInput } from '@superdurable/connector-openweathermap';

const ConnectionName = 'openweathermap';

/** Read a forecast and preserve its timestamps across Steps. */
export class ForecastFlow implements Flow<WeatherInput> {
  private readonly complete = new CompleteForecast();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetForecastStep<WeatherInput>({
      stepType: 'ReadOpenWeatherMapForecast', connection, connectionName: ConnectionName,
      annotations: { groupId: 'weather', groupLabel: 'Weather', explanation: 'Read three-hour forecast points.' },
      mapToOperationInput: input => input, found: new StepRef('CompleteForecast'),
    });
  }
  getFlowType(): string { return 'OpenWeatherMapTypeScriptForecast'; }
  getSteps(): StepList<WeatherInput> { return StepList.startStep(this.read).otherSteps(this.complete); }
}

// dex:group group-id:weather group-label:"Weather"
// dex:explanation text:"Return the ordered forecast entries and their exact timestamps."
class CompleteForecast implements Step<QueryResult<ForecastOutput>> {
  readonly inputCodec = forecastJSONCodec<QueryResult<ForecastOutput>>();
  getStepType(): string { return 'CompleteForecast'; }
  execute(_context: Context, result: QueryResult<ForecastOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
