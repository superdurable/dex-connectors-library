// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.seventeentrack;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.seventeentrack.ShipmentList.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the shipment list Flow with the static seventeentrack connection. */
public final class ShipmentListWorker {
    private ShipmentListWorker() {}

    /** Start a Worker using the project’s named 17TRACK connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(address, ShipmentList.fromProject(storage.load(), "seventeentrack"));
        }
    }

    private static void serve(String address, ListTrackedShipmentsOperation operation)
            throws Exception {
        ShipmentListFlow flow = new ShipmentListFlow(operation);
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("shipment-list-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Select the 17TRACK shipment page to read. */
    public static final class ShipmentListRequest {
        /** One-based page number. Zero selects the first page. */
        public long pageNumber;

        /** Restore the selection from Dex. */
        public ShipmentListRequest() {}

        /** Select the one-based shipment page. */
        public ShipmentListRequest(long pageNumber) {
            this.pageNumber = pageNumber;
        }
    }

    /** Read the shipment list and return the shipment page. */
    public static final class ShipmentListFlow implements Flow<ShipmentListRequest> {
        private final QueryStep<
                        ShipmentListRequest,
                        ListTrackedShipmentsInput,
                        TrackedShipmentPage,
                        ListTrackedShipmentsResult>
                query;
        private final ReturnShipmentPage complete = new ReturnShipmentPage();

        /** Bind the operation during Worker registration. */
        public ShipmentListFlow(ListTrackedShipmentsOperation operation) {
            query =
                    new QueryStep<
                            ShipmentListRequest,
                            ListTrackedShipmentsInput,
                            TrackedShipmentPage,
                            ListTrackedShipmentsResult>(
                            ShipmentList.newListTrackedShipmentsStep(
                                            "ListTrackedShipments",
                                            ShipmentListRequest.class,
                                            new StepAnnotations(
                                                    "shipment-list",
                                                    "Shipment list",
                                                    "Read the shipment list for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("seventeentrack", "seventeentrack"),
                                            selection ->
                                                    new ListTrackedShipmentsInput(
                                                            selection.pageNumber))
                                    .branch("listed", ReturnShipmentPage.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaSeventeenTrackShipmentList";
        }

        @Override
        public StepList<ShipmentListRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:shipment-list group-label:"Shipment list"
    // dex:explanation text:"Complete with the provider's shipment list."
    public static final class ReturnShipmentPage implements Step<ListTrackedShipmentsResult> {
        @Override
        public Class<ListTrackedShipmentsResult> getInputType() {
            return ListTrackedShipmentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTrackedShipmentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
