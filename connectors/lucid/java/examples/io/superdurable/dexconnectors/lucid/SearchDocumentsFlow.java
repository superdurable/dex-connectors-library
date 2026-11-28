// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.lucid.DocumentSteps.*;
import io.superdurable.dexconnectors.lucid.SearchDocumentsFlow.SearchDocumentsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Search accessible documents by keywords. */
public final class SearchDocumentsFlow implements Flow<SearchDocumentsRequest> {
    /** Form input for this Lucid Flow. */
    public static final class SearchDocumentsRequest {
        /** Search terms of one to 400 characters after trimming. */
        public String keywords;

        /** Opaque cursor from the previous page. Blank selects the first page. */
        public String pageToken = "";

        /** Create a request for Dex Web. */
        public SearchDocumentsRequest() {}

        /** Select the document request. */
        public SearchDocumentsRequest(String keywords, String pageToken) {
            this.keywords = keywords;
            this.pageToken = pageToken;
        }
    }

    private final QueryStep<
                    SearchDocumentsRequest,
                    SearchDocumentsInput,
                    DocumentsPage,
                    SearchDocumentsResult>
            query;
    private final ReturnDocumentsPage complete = new ReturnDocumentsPage();

    /** Bind the Lucid query when the Worker registers this Flow. */
    public SearchDocumentsFlow(Query<SearchDocumentsInput, DocumentsPage> operation) {
        query =
                new QueryStep<
                        SearchDocumentsRequest,
                        SearchDocumentsInput,
                        DocumentsPage,
                        SearchDocumentsResult>(
                        DocumentSteps.newSearchDocumentsStep(
                                        "SearchDocuments",
                                        SearchDocumentsRequest.class,
                                        new StepAnnotations(
                                                "lucid",
                                                "Lucid",
                                                "Search accessible documents by keywords."),
                                        operation,
                                        new ConnectionRef("lucid", "lucid"),
                                        input ->
                                                new SearchDocumentsInput(
                                                        input.keywords, input.pageToken))
                                .branch("listed", ReturnDocumentsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLucidSearchDocuments";
    }

    @Override
    public StepList<SearchDocumentsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:lucid group-label:"Lucid"
    // dex:explanation text:"Return the Lucid result."
    public static final class ReturnDocumentsPage implements Step<SearchDocumentsResult> {
        @Override
        public Class<SearchDocumentsResult> getInputType() {
            return SearchDocumentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchDocumentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
