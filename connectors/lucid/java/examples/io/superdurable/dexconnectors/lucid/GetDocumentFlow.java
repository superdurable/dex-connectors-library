// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.lucid.DocumentSteps.*;
import io.superdurable.dexconnectors.lucid.GetDocumentFlow.GetDocumentRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read selected metadata for one document. */
public final class GetDocumentFlow implements Flow<GetDocumentRequest> {
    /** Form input for this Lucid Flow. */
    public static final class GetDocumentRequest {
        /** Lucid document UUID. */
        public String id;

        /** Create a request for Dex Web. */
        public GetDocumentRequest() {}

        /** Select the document request. */
        public GetDocumentRequest(String id) {
            this.id = id;
        }
    }

    private final QueryStep<
                    GetDocumentRequest, GetDocumentInput, DocumentDetails, GetDocumentResult>
            query;
    private final ReturnDocumentDetails complete = new ReturnDocumentDetails();

    /** Bind the Lucid query when the Worker registers this Flow. */
    public GetDocumentFlow(Query<GetDocumentInput, DocumentDetails> operation) {
        query =
                new QueryStep<
                        GetDocumentRequest, GetDocumentInput, DocumentDetails, GetDocumentResult>(
                        DocumentSteps.newGetDocumentStep(
                                        "GetDocument",
                                        GetDocumentRequest.class,
                                        new StepAnnotations(
                                                "lucid",
                                                "Lucid",
                                                "Read selected metadata for one document."),
                                        operation,
                                        new ConnectionRef("lucid", "lucid"),
                                        input -> new GetDocumentInput(input.id))
                                .branch("found", ReturnDocumentDetails.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLucidGetDocument";
    }

    @Override
    public StepList<GetDocumentRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:lucid group-label:"Lucid"
    // dex:explanation text:"Return the Lucid result."
    public static final class ReturnDocumentDetails implements Step<GetDocumentResult> {
        @Override
        public Class<GetDocumentResult> getInputType() {
            return GetDocumentResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDocumentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
