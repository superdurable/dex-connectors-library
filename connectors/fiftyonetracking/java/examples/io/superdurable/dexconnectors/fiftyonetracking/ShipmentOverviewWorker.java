// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fiftyonetracking;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fiftyonetracking.ShipmentOverview.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the shipment overview Flow with the static fiftyonetracking connection. */
public final class ShipmentOverviewWorker {
    private ShipmentOverviewWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString token =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("FIFTYONETRACKING_API_KEY"),
                                "FIFTYONETRACKING_API_KEY is required"));
        ShipmentOverviewFlow flow =
                new ShipmentOverviewFlow(new GetShipmentStatusCountsOperation(call -> token));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("shipment-overview-blobs")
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

    /** Empty Flow input for reading the configured connection's shipment overview. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class ShipmentOverviewRequest {}

    /** Read the shipment overview and return the aggregate result. */
    public static final class ShipmentOverviewFlow implements Flow<ShipmentOverviewRequest> {
        private final QueryStep<
                        ShipmentOverviewRequest,
                        GetShipmentStatusCountsInput,
                        ShipmentStatusCounts,
                        GetShipmentStatusCountsResult>
                query;
        private final ReturnCount complete = new ReturnCount();

        /** Bind the operation during Worker registration. */
        public ShipmentOverviewFlow(GetShipmentStatusCountsOperation operation) {
            query =
                    new QueryStep<
                            ShipmentOverviewRequest,
                            GetShipmentStatusCountsInput,
                            ShipmentStatusCounts,
                            GetShipmentStatusCountsResult>(
                            ShipmentOverview.newGetShipmentStatusCountsStep(
                                            "GetShipmentStatusCounts",
                                            ShipmentOverviewRequest.class,
                                            new StepAnnotations(
                                                    "shipment-overview",
                                                    "Shipment overview",
                                                    "Read the shipment overview for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef(
                                                    "fiftyonetracking", "fiftyonetracking"),
                                            ignored -> new GetShipmentStatusCountsInput())
                                    .branch("counted", ReturnCount.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaFiftyOneTrackingShipmentOverview";
        }

        @Override
        public StepList<ShipmentOverviewRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:shipment-overview group-label:"Shipment overview"
    // dex:explanation text:"Complete with the provider's shipment overview."
    public static final class ReturnCount implements Step<GetShipmentStatusCountsResult> {
        @Override
        public Class<GetShipmentStatusCountsResult> getInputType() {
            return GetShipmentStatusCountsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetShipmentStatusCountsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
