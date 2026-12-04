// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jinshuju;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.jinshuju.FormDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the form lookup Flow with the static jinshuju connection. */
public final class FormDirectoryWorker {
    private FormDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            FormDirectoryFlow flow =
                    new FormDirectoryFlow(FormDirectory.fromProject(storage.load(), "jinshuju"));
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("forms-blobs").toString(),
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

    /** One provider query followed by completion with its form catalog. */
    public static final class FormDirectoryFlow implements Flow<ListFormsPageInput> {
        private final QueryStep<
                        ListFormsPageInput,
                        ListFormsPageInput,
                        ListFormsPageOutput,
                        ListFormsPageResult>
                query;
        private final ReturnForms complete = new ReturnForms();

        /** Bind the operation during Worker registration. */
        public FormDirectoryFlow(ListFormsPageOperation operation) {
            query =
                    new QueryStep<
                            ListFormsPageInput,
                            ListFormsPageInput,
                            ListFormsPageOutput,
                            ListFormsPageResult>(
                            FormDirectory.newListFormsPageStep(
                                            "ListFormsPage",
                                            ListFormsPageInput.class,
                                            new StepAnnotations(
                                                    "form-directory",
                                                    "Form catalog",
                                                    "Read the available form catalog."),
                                            operation,
                                            new ConnectionRef("jinshuju", "jinshuju"),
                                            input -> input)
                                    .branch("listed", ReturnForms.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaJinshujuFormDirectory";
        }

        @Override
        public StepList<ListFormsPageInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:form-directory group-label:"Form catalog"
    // dex:explanation text:"Complete with the provider's visible form catalog."
    public static final class ReturnForms implements Step<ListFormsPageResult> {
        @Override
        public Class<ListFormsPageResult> getInputType() {
            return ListFormsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListFormsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
