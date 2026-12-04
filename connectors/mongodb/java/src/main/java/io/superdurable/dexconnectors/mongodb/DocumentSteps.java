// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for MongoDB. */
public final class DocumentSteps {
    private DocumentSteps() {}

    /** Concrete Dex Step input for a FindDocuments result. */
    public static final class FindDocumentsResult extends QueryResult<DocumentSet> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public FindDocumentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DocumentSet value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the FindDocuments query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, FindDocumentsInput, DocumentSet, FindDocumentsResult>
                    newFindDocumentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<FindDocumentsInput, DocumentSet> operation,
                            ConnectionRef connection,
                            Function<I, FindDocumentsInput> mapInput) {
        if (!"mongodb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("MongoDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                FindDocumentsResult::new);
    }

    /** Concrete Dex Step input for a AggregateDocuments result. */
    public static final class AggregateDocumentsResult extends QueryResult<DocumentSet> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public AggregateDocumentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DocumentSet value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the AggregateDocuments query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, AggregateDocumentsInput, DocumentSet, AggregateDocumentsResult>
                    newAggregateDocumentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<AggregateDocumentsInput, DocumentSet> operation,
                            ConnectionRef connection,
                            Function<I, AggregateDocumentsInput> mapInput) {
        if (!"mongodb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("MongoDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                AggregateDocumentsResult::new);
    }
}
