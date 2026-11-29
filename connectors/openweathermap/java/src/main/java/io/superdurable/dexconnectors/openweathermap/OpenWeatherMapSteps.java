// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for OpenWeatherMap. */
public final class OpenWeatherMapSteps {
    private OpenWeatherMapSteps() {}

    /** Concrete Dex Step input for a GetCurrentWeather result. */
    public static final class GetCurrentWeatherResult extends QueryResult<CurrentWeatherOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCurrentWeatherResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CurrentWeatherOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCurrentWeather query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, WeatherInput, CurrentWeatherOutput, GetCurrentWeatherResult>
                    newGetCurrentWeatherStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<WeatherInput, CurrentWeatherOutput> operation,
                            ConnectionRef connection,
                            Function<I, WeatherInput> mapInput) {
        if (!"openweathermap".equals(connection.getProvider())) {
            throw new IllegalArgumentException("OpenWeatherMap connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCurrentWeatherResult::new);
    }

    /** Concrete Dex Step input for a GetForecast result. */
    public static final class GetForecastResult extends QueryResult<ForecastOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetForecastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ForecastOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetForecast query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, WeatherInput, ForecastOutput, GetForecastResult>
                    newGetForecastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<WeatherInput, ForecastOutput> operation,
                            ConnectionRef connection,
                            Function<I, WeatherInput> mapInput) {
        if (!"openweathermap".equals(connection.getProvider())) {
            throw new IllegalArgumentException("OpenWeatherMap connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetForecastResult::new);
    }
}
