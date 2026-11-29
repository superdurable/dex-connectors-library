// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.openweathermap.GetCurrentWeatherFlow.GetCurrentWeatherRequest;
import io.superdurable.dexconnectors.openweathermap.OpenWeatherMapSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read current weather for the selected coordinates. */
public final class GetCurrentWeatherFlow implements Flow<GetCurrentWeatherRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetCurrentWeatherRequest {
        /** Degrees north, from -90 through 90. */
        public double latitude;

        /** Degrees east, from -180 through 180. */
        public double longitude;

        /** Standard, metric or imperial units. Blank uses standard units. */
        public String units;
    }

    private final QueryStep<
                    GetCurrentWeatherRequest,
                    WeatherInput,
                    CurrentWeatherOutput,
                    GetCurrentWeatherResult>
            query;
    private final ReturnCurrentWeatherOutput complete = new ReturnCurrentWeatherOutput();

    /** Bind the OpenWeatherMap query when the Worker registers this Flow. */
    public GetCurrentWeatherFlow(Query<WeatherInput, CurrentWeatherOutput> operation) {
        query =
                new QueryStep<
                        GetCurrentWeatherRequest,
                        WeatherInput,
                        CurrentWeatherOutput,
                        GetCurrentWeatherResult>(
                        OpenWeatherMapSteps.newGetCurrentWeatherStep(
                                        "GetCurrentWeather",
                                        GetCurrentWeatherRequest.class,
                                        new StepAnnotations(
                                                "get-current-weather",
                                                "OpenWeatherMap weather",
                                                "Read current weather for the selected"
                                                    + " coordinates."),
                                        operation,
                                        new ConnectionRef("openweathermap", "openweathermap"),
                                        input ->
                                                new WeatherInput(
                                                        input.latitude,
                                                        input.longitude,
                                                        input.units))
                                .branch("found", ReturnCurrentWeatherOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOpenWeatherMapGetCurrentWeather";
    }

    @Override
    public StepList<GetCurrentWeatherRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-current-weather group-label:"OpenWeatherMap weather"
    // dex:explanation text:"Return the OpenWeatherMap result."
    public static final class ReturnCurrentWeatherOutput implements Step<GetCurrentWeatherResult> {
        @Override
        public Class<GetCurrentWeatherResult> getInputType() {
            return GetCurrentWeatherResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCurrentWeatherResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
