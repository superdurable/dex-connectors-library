// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.maps;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.maps.GeocodeAddressFlow.GeocodingRequest;
import io.superdurable.dexconnectors.maps.GeocodingSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Resolve a Chinese street address using Baidu Maps. */
public final class GeocodeAddressFlow implements Flow<GeocodingRequest> {
    /** Form input for this BaiduMaps Flow. */
    public static final class GeocodingRequest {
        /** Street address to geocode. */
        public String address;

        /** Optional city hint. */
        public String city;

        /** Create a request for Dex Web. */
        public GeocodingRequest() {}

        /** Select the address and optional city to look up. */
        public GeocodingRequest(String address, String city) {
            this.address = address;
            this.city = city;
        }
    }

    private final QueryStep<
                    GeocodingRequest,
                    GeocodeAddressInput,
                    GeocodeAddressOutput,
                    GeocodeAddressResult>
            query;
    private final ReturnGeocodeAddressOutput complete = new ReturnGeocodeAddressOutput();

    /** Bind the BaiduMaps query when the Worker registers this Flow. */
    public GeocodeAddressFlow(Query<GeocodeAddressInput, GeocodeAddressOutput> operation) {
        query =
                new QueryStep<
                        GeocodingRequest,
                        GeocodeAddressInput,
                        GeocodeAddressOutput,
                        GeocodeAddressResult>(
                        GeocodingSteps.newGeocodeAddressStep(
                                        "GeocodeAddress",
                                        GeocodingRequest.class,
                                        new StepAnnotations(
                                                "geocoding",
                                                "BaiduMaps geocoding",
                                                "Resolve a Chinese street address using Baidu"
                                                        + " Maps."),
                                        operation,
                                        new ConnectionRef("baidu-maps", "baidu-maps"),
                                        input -> new GeocodeAddressInput(input.address, input.city))
                                .branch("geocoded", ReturnGeocodeAddressOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBaiduMapsGeocodeAddress";
    }

    @Override
    public StepList<GeocodingRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:geocoding group-label:"BaiduMaps geocoding"
    // dex:explanation text:"Return the BaiduMaps result."
    public static final class ReturnGeocodeAddressOutput implements Step<GeocodeAddressResult> {
        @Override
        public Class<GeocodeAddressResult> getInputType() {
            return GeocodeAddressResult.class;
        }

        @Override
        public StepDecision execute(Context context, GeocodeAddressResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
