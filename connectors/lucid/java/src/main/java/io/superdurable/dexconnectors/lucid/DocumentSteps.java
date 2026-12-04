// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Lucid. */
public final class DocumentSteps {
    private DocumentSteps() {}

    /** Concrete Dex Step input for a ListDocuments result. */
    public static final class ListDocumentsResult extends QueryResult<DocumentsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDocumentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DocumentsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListDocuments query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDocumentsInput, DocumentsPage, ListDocumentsResult>
                    newListDocumentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDocumentsInput, DocumentsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListDocumentsInput> mapInput) {
        if (!"lucid".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lucid connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDocumentsResult::new);
    }

    /** Concrete Dex Step input for a GetDocument result. */
    public static final class GetDocumentResult extends QueryResult<DocumentDetails> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetDocumentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DocumentDetails value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetDocument query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetDocumentInput, DocumentDetails, GetDocumentResult>
                    newGetDocumentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetDocumentInput, DocumentDetails> operation,
                            ConnectionRef connection,
                            Function<I, GetDocumentInput> mapInput) {
        if (!"lucid".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lucid connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetDocumentResult::new);
    }

    /** Concrete Dex Step input for a SearchDocuments result. */
    public static final class SearchDocumentsResult extends QueryResult<DocumentsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchDocumentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DocumentsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchDocuments query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchDocumentsInput, DocumentsPage, SearchDocumentsResult>
                    newSearchDocumentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchDocumentsInput, DocumentsPage> operation,
                            ConnectionRef connection,
                            Function<I, SearchDocumentsInput> mapInput) {
        if (!"lucid".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lucid connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchDocumentsResult::new);
    }
}
