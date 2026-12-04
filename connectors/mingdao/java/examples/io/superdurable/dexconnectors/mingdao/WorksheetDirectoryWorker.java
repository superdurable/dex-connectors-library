// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mingdao;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.mingdao.WorksheetDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the worksheet lookup Flow with the static mingdao connection. */
public final class WorksheetDirectoryWorker {
    private WorksheetDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            WorksheetDirectoryFlow flow =
                    new WorksheetDirectoryFlow(
                            WorksheetDirectory.fromProject(storage.load(), "mingdao"));
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("worksheets-blobs")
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
    }

    /** One provider query followed by completion with its worksheet catalog. */
    public static final class WorksheetDirectoryFlow implements Flow<ListWorksheetsInput> {
        private final QueryStep<
                        ListWorksheetsInput,
                        ListWorksheetsInput,
                        ListWorksheetsOutput,
                        ListWorksheetsResult>
                query;
        private final ReturnWorksheets complete = new ReturnWorksheets();

        /** Bind the operation during Worker registration. */
        public WorksheetDirectoryFlow(ListWorksheetsOperation operation) {
            query =
                    new QueryStep<
                            ListWorksheetsInput,
                            ListWorksheetsInput,
                            ListWorksheetsOutput,
                            ListWorksheetsResult>(
                            WorksheetDirectory.newListWorksheetsStep(
                                            "ListWorksheets",
                                            ListWorksheetsInput.class,
                                            new StepAnnotations(
                                                    "worksheet-directory",
                                                    "Worksheet catalog",
                                                    "Read the available worksheet catalog."),
                                            operation,
                                            new ConnectionRef("mingdao", "mingdao"),
                                            input -> input)
                                    .branch("listed", ReturnWorksheets.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaMingdaoWorksheetDirectory";
        }

        @Override
        public StepList<ListWorksheetsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:worksheet-directory group-label:"Worksheet catalog"
    // dex:explanation text:"Complete with the provider's visible worksheet catalog."
    public static final class ReturnWorksheets implements Step<ListWorksheetsResult> {
        @Override
        public Class<ListWorksheetsResult> getInputType() {
            return ListWorksheetsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListWorksheetsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
