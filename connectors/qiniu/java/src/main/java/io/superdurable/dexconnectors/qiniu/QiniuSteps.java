// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Qiniu. */
public final class QiniuSteps {
    private QiniuSteps() {}

    /** Concrete Dex Step input for a ListBuckets result. */
    public static final class ListBucketsResult extends QueryResult<ListBucketsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListBucketsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListBucketsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListBuckets query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListBucketsInput, ListBucketsOutput, ListBucketsResult>
                    newListBucketsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBucketsInput, ListBucketsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListBucketsInput> mapInput) {
        if (!"qiniu".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Qiniu connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListBucketsResult::new);
    }
}
