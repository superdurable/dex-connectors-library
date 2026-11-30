// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fxiaoke;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fxiaoke.ObjectCatalog.ListObjectMetadataResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read FXiaoke listObjectMetadata once using the named project connection. */
public final class ListObjectMetadataFlow implements Flow<ListObjectMetadataFlow.Request> {
    /** Start an object listing for the configured employee with an empty request. */
    @com.fasterxml.jackson.annotation.JsonAutoDetect
    public static final class Request {}

    private final QueryStep<
                    Request,
                    ListObjectMetadataInput,
                    ListObjectMetadataOutput,
                    ListObjectMetadataResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListObjectMetadataFlow(
            Query<ListObjectMetadataInput, ListObjectMetadataOutput> operation) {
        read =
                new QueryStep<
                        Request,
                        ListObjectMetadataInput,
                        ListObjectMetadataOutput,
                        ListObjectMetadataResult>(
                        ObjectCatalog.newListObjectMetadataStep(
                                        "ListObjectMetadata",
                                        Request.class,
                                        new StepAnnotations(
                                                "fxiaoke",
                                                "FXiaoke",
                                                "Read FXiaoke listObjectMetadata."),
                                        operation,
                                        new ConnectionRef("fxiaoke", "fxiaoke"),
                                        input -> new ListObjectMetadataInput())
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFXiaokeListObjectMetadata";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:fxiaoke group-label:"FXiaoke"
    // dex:explanation text:"Return the FXiaoke listObjectMetadata result."
    public static final class ReturnResult implements Step<ListObjectMetadataResult> {
        @Override
        public Class<ListObjectMetadataResult> getInputType() {
            return ListObjectMetadataResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListObjectMetadataResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
