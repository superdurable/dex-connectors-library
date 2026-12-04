// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.databind.node.JsonNodeFactory;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mongodb.AggregateDocumentsFlow.StatusRequest;
import io.superdurable.dexconnectors.mongodb.DocumentSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Count documents with the selected status. */
public final class AggregateDocumentsFlow implements Flow<StatusRequest> {
    /** Form input for this MongoDB Flow. */
    public static final class StatusRequest {
        /** Collection in the configured database. */
        public String collection;

        /** Exact status to match. */
        public String status;

        /** Create a request for Dex Web. */
        public StatusRequest() {}

        /** Select a collection and status. */
        public StatusRequest(String collection, String status) {
            this.collection = collection;
            this.status = status;
        }
    }

    private final QueryStep<
                    StatusRequest, AggregateDocumentsInput, DocumentSet, AggregateDocumentsResult>
            query;
    private final ReturnDocumentSet complete = new ReturnDocumentSet();

    /** Bind the MongoDB query when the Worker registers this Flow. */
    public AggregateDocumentsFlow(Query<AggregateDocumentsInput, DocumentSet> operation) {
        query =
                new QueryStep<
                        StatusRequest,
                        AggregateDocumentsInput,
                        DocumentSet,
                        AggregateDocumentsResult>(
                        DocumentSteps.newAggregateDocumentsStep(
                                        "AggregateDocuments",
                                        StatusRequest.class,
                                        new StepAnnotations(
                                                "documents",
                                                "MongoDB documents",
                                                "Count documents with the selected status."),
                                        operation,
                                        new ConnectionRef("mongodb", "mongodb"),
                                        input ->
                                                new AggregateDocumentsInput(
                                                        input.collection,
                                                        java.util.Arrays.asList(
                                                                JsonNodeFactory.instance
                                                                        .objectNode()
                                                                        .set(
                                                                                "$match",
                                                                                JsonNodeFactory
                                                                                        .instance
                                                                                        .objectNode()
                                                                                        .put(
                                                                                                "status",
                                                                                                input.status)),
                                                                JsonNodeFactory.instance
                                                                        .objectNode()
                                                                        .put("$count", "count"))))
                                .branch("aggregated", ReturnDocumentSet.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMongoDBAggregateDocuments";
    }

    @Override
    public StepList<StatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:documents group-label:"MongoDB documents"
    // dex:explanation text:"Return the MongoDB result."
    public static final class ReturnDocumentSet implements Step<AggregateDocumentsResult> {
        @Override
        public Class<AggregateDocumentsResult> getInputType() {
            return AggregateDocumentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, AggregateDocumentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
