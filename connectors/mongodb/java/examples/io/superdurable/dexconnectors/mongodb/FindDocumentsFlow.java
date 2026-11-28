// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.databind.node.JsonNodeFactory;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mongodb.DocumentSteps.*;
import io.superdurable.dexconnectors.mongodb.FindDocumentsFlow.StatusRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Find documents with the selected status. */
public final class FindDocumentsFlow implements Flow<StatusRequest> {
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

    private final QueryStep<StatusRequest, FindDocumentsInput, DocumentSet, FindDocumentsResult>
            query;
    private final ReturnDocumentSet complete = new ReturnDocumentSet();

    /** Bind the MongoDB query when the Worker registers this Flow. */
    public FindDocumentsFlow(Query<FindDocumentsInput, DocumentSet> operation) {
        query =
                new QueryStep<StatusRequest, FindDocumentsInput, DocumentSet, FindDocumentsResult>(
                        DocumentSteps.newFindDocumentsStep(
                                        "FindDocuments",
                                        StatusRequest.class,
                                        new StepAnnotations(
                                                "documents",
                                                "MongoDB documents",
                                                "Find documents with the selected status."),
                                        operation,
                                        new ConnectionRef("mongodb", "mongodb"),
                                        input ->
                                                new FindDocumentsInput(
                                                        input.collection,
                                                        JsonNodeFactory.instance
                                                                .objectNode()
                                                                .put("status", input.status)))
                                .branch("found", ReturnDocumentSet.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMongoDBFindDocuments";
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
    public static final class ReturnDocumentSet implements Step<FindDocumentsResult> {
        @Override
        public Class<FindDocumentsResult> getInputType() {
            return FindDocumentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, FindDocumentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
