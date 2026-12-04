// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.showapi;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.showapi.WeatherAreaLookup.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the weather area codes Flow with the static showapi connection. */
public final class WeatherAreaLookupWorker {
    private WeatherAreaLookupWorker() {}

    /** Start a Worker with the ShowAPI connection from the Dex project. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    new WeatherAreaLookupFlow(
                            WeatherAreaLookup.fromProject(storage.load(), "showapi")));
        }
    }

    private static void serve(WeatherAreaLookupFlow flow) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("showapi-weather-blobs")
                                                .toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** One provider query followed by completion with its weather area codes. */
    public static final class WeatherAreaLookupFlow implements Flow<LookupAreaCodesInput> {
        private final QueryStep<
                        LookupAreaCodesInput,
                        LookupAreaCodesInput,
                        AreaCodeMatches,
                        LookupAreaCodesResult>
                query;
        private final ReturnMatches complete = new ReturnMatches();

        /** Bind the operation during Worker registration. */
        public WeatherAreaLookupFlow(LookupAreaCodesOperation operation) {
            query =
                    new QueryStep<
                            LookupAreaCodesInput,
                            LookupAreaCodesInput,
                            AreaCodeMatches,
                            LookupAreaCodesResult>(
                            WeatherAreaLookup.newLookupAreaCodesStep(
                                            "LookupAreaCodes",
                                            LookupAreaCodesInput.class,
                                            new StepAnnotations(
                                                    "weather-area-lookup",
                                                    "Weather areas",
                                                    "Read the available weather area codes."),
                                            operation,
                                            new ConnectionRef("showapi", "showapi"),
                                            input -> input)
                                    .branch("found", ReturnMatches.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaShowAPIWeatherAreaLookup";
        }

        @Override
        public StepList<LookupAreaCodesInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:weather-area-lookup group-label:"Weather areas"
    // dex:explanation text:"Complete with the matching weather regions."
    public static final class ReturnMatches implements Step<LookupAreaCodesResult> {
        @Override
        public Class<LookupAreaCodesResult> getInputType() {
            return LookupAreaCodesResult.class;
        }

        @Override
        public StepDecision execute(Context context, LookupAreaCodesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
