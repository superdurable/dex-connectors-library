// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.openweathermap.GetForecastFlow.GetForecastRequest;
import io.superdurable.dexconnectors.openweathermap.OpenWeatherMapSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the five-day forecast for the selected coordinates. */
public final class GetForecastFlow implements Flow<GetForecastRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetForecastRequest {
        /** Degrees north, from -90 through 90. */
        public double latitude;

        /** Degrees east, from -180 through 180. */
        public double longitude;

        /** Standard, metric or imperial units. Blank uses standard units. */
        public String units;
    }

    private final QueryStep<GetForecastRequest, WeatherInput, ForecastOutput, GetForecastResult>
            query;
    private final ReturnForecastOutput complete = new ReturnForecastOutput();

    /** Bind the OpenWeatherMap query when the Worker registers this Flow. */
    public GetForecastFlow(Query<WeatherInput, ForecastOutput> operation) {
        query =
                new QueryStep<GetForecastRequest, WeatherInput, ForecastOutput, GetForecastResult>(
                        OpenWeatherMapSteps.newGetForecastStep(
                                        "GetForecast",
                                        GetForecastRequest.class,
                                        new StepAnnotations(
                                                "get-forecast",
                                                "OpenWeatherMap weather",
                                                "Read the five-day forecast for the selected"
                                                    + " coordinates."),
                                        operation,
                                        new ConnectionRef("openweathermap", "openweathermap"),
                                        input ->
                                                new WeatherInput(
                                                        input.latitude,
                                                        input.longitude,
                                                        input.units))
                                .branch("found", ReturnForecastOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOpenWeatherMapGetForecast";
    }

    @Override
    public StepList<GetForecastRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-forecast group-label:"OpenWeatherMap weather"
    // dex:explanation text:"Return the OpenWeatherMap result."
    public static final class ReturnForecastOutput implements Step<GetForecastResult> {
        @Override
        public Class<GetForecastResult> getInputType() {
            return GetForecastResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetForecastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
