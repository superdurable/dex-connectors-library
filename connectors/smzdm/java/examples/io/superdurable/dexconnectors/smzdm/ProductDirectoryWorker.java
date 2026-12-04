// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.smzdm;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.smzdm.ProductDirectory.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the product lookup Flow with the static smzdm connection. */
public final class ProductDirectoryWorker {
    private ProductDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            ProductDirectoryFlow flow =
                    new ProductDirectoryFlow(ProductDirectory.fromProject(storage.load(), "smzdm"));
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("product-blobs").toString(),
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

    /** One provider query followed by completion with its product catalog. */
    public static final class ProductDirectoryFlow implements Flow<SearchProductsInput> {
        private final QueryStep<
                        SearchProductsInput, SearchProductsInput, ProductPage, SearchProductsResult>
                query;
        private final ReturnProducts complete = new ReturnProducts();

        /** Bind the operation during Worker registration. */
        public ProductDirectoryFlow(SearchProductsOperation operation) {
            query =
                    new QueryStep<
                            SearchProductsInput,
                            SearchProductsInput,
                            ProductPage,
                            SearchProductsResult>(
                            ProductDirectory.newSearchProductsStep(
                                            "SearchProducts",
                                            SearchProductsInput.class,
                                            new StepAnnotations(
                                                    "product-directory",
                                                    "product catalog",
                                                    "Read the available product catalog."),
                                            operation,
                                            new ConnectionRef("smzdm", "smzdm"),
                                            input -> input)
                                    .branch("listed", ReturnProducts.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaSMZDMProductDirectory";
        }

        @Override
        public StepList<SearchProductsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:product-directory group-label:"product catalog"
    // dex:explanation text:"Complete with the provider's visible product catalog."
    public static final class ReturnProducts implements Step<SearchProductsResult> {
        @Override
        public Class<SearchProductsResult> getInputType() {
            return SearchProductsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchProductsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
