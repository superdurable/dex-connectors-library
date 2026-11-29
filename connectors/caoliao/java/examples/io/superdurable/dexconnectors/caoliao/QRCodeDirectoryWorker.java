// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.caoliao;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.caoliao.QRCodeDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the QR code lookup Flow with the static caoliao connection. */
public final class QRCodeDirectoryWorker {
    private QRCodeDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        QRCodeDirectoryFlow flow =
                new QRCodeDirectoryFlow(
                        QRCodeDirectory.fromProject(
                                io.superdurable.dexconnectors.sdk.projectconfig
                                        .ProjectConfigurationLoader.loadFromEnvironment(
                                        System.getenv(), null),
                                "caoliao"));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("qr-code-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** One provider query followed by completion with its QR code catalog. */
    public static final class QRCodeDirectoryFlow implements Flow<ListQRCodesInput> {
        private final QueryStep<
                        ListQRCodesInput, ListQRCodesInput, ListQRCodesOutput, ListQRCodesResult>
                query;
        private final ReturnQRCodes complete = new ReturnQRCodes();

        /** Bind the operation during Worker registration. */
        public QRCodeDirectoryFlow(ListQRCodesOperation operation) {
            query =
                    new QueryStep<
                            ListQRCodesInput,
                            ListQRCodesInput,
                            ListQRCodesOutput,
                            ListQRCodesResult>(
                            QRCodeDirectory.newListQRCodesStep(
                                            "ListQRCodes",
                                            ListQRCodesInput.class,
                                            new StepAnnotations(
                                                    "qr-code-directory",
                                                    "QR code catalog",
                                                    "Read the available QR code catalog."),
                                            operation,
                                            new ConnectionRef("caoliao", "caoliao"),
                                            input -> input)
                                    .branch("listed", ReturnQRCodes.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaCaoliaoQRCodeDirectory";
        }

        @Override
        public StepList<ListQRCodesInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:qr-code-directory group-label:"QR code catalog"
    // dex:explanation text:"Complete with the provider's visible QR code catalog."
    public static final class ReturnQRCodes implements Step<ListQRCodesResult> {
        @Override
        public Class<ListQRCodesResult> getInputType() {
            return ListQRCodesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListQRCodesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
