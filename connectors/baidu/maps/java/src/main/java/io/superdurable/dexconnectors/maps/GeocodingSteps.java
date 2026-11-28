// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.maps;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for BaiduMaps. */
public final class GeocodingSteps {
    private GeocodingSteps() {}

    /** Concrete Dex Step input for a GeocodeAddress result. */
    public static final class GeocodeAddressResult extends QueryResult<GeocodeAddressOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GeocodeAddressResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GeocodeAddressOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GeocodeAddress query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GeocodeAddressInput, GeocodeAddressOutput, GeocodeAddressResult>
                    newGeocodeAddressStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GeocodeAddressInput, GeocodeAddressOutput> operation,
                            ConnectionRef connection,
                            Function<I, GeocodeAddressInput> mapInput) {
        if (!"baidu-maps".equals(connection.getProvider())) {
            throw new IllegalArgumentException("BaiduMaps connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GeocodeAddressResult::new);
    }
}
