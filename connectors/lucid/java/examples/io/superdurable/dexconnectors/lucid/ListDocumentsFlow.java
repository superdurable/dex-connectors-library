// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.lucid.DocumentSteps.*;
import io.superdurable.dexconnectors.lucid.ListDocumentsFlow.ListDocumentsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of accessible documents. */
public final class ListDocumentsFlow implements Flow<ListDocumentsRequest> {
    /** Form input for this Lucid Flow. */
    public static final class ListDocumentsRequest {
        /** Opaque cursor from the previous page. Blank selects the first page. */
        public String pageToken;

        /** Create a request for Dex Web. */
        public ListDocumentsRequest() {}

        /** Select the document request. */
        public ListDocumentsRequest(String pageToken) {
            this.pageToken = pageToken;
        }
    }

    private final QueryStep<
                    ListDocumentsRequest, ListDocumentsInput, DocumentsPage, ListDocumentsResult>
            query;
    private final ReturnDocumentsPage complete = new ReturnDocumentsPage();

    /** Bind the Lucid query when the Worker registers this Flow. */
    public ListDocumentsFlow(Query<ListDocumentsInput, DocumentsPage> operation) {
        query =
                new QueryStep<
                        ListDocumentsRequest,
                        ListDocumentsInput,
                        DocumentsPage,
                        ListDocumentsResult>(
                        DocumentSteps.newListDocumentsStep(
                                        "ListDocuments",
                                        ListDocumentsRequest.class,
                                        new StepAnnotations(
                                                "lucid",
                                                "Lucid",
                                                "List one page of accessible documents."),
                                        operation,
                                        new ConnectionRef("lucid", "lucid"),
                                        input -> new ListDocumentsInput(input.pageToken))
                                .branch("listed", ReturnDocumentsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLucidListDocuments";
    }

    @Override
    public StepList<ListDocumentsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:lucid group-label:"Lucid"
    // dex:explanation text:"Return the Lucid result."
    public static final class ReturnDocumentsPage implements Step<ListDocumentsResult> {
        @Override
        public Class<ListDocumentsResult> getInputType() {
            return ListDocumentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDocumentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
