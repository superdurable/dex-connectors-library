// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jiguang;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Jiguang. */
public final class ApplicationTagSteps {
    private ApplicationTagSteps() {}

    /** Concrete Dex Step input for a ListApplicationTags result. */
    public static final class ListApplicationTagsResult extends QueryResult<ApplicationTags> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListApplicationTagsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ApplicationTags value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListApplicationTags query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListApplicationTagsInput, ApplicationTags, ListApplicationTagsResult>
                    newListApplicationTagsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListApplicationTagsInput, ApplicationTags> operation,
                            ConnectionRef connection,
                            Function<I, ListApplicationTagsInput> mapInput) {
        if (!"jiguang".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Jiguang connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListApplicationTagsResult::new);
    }
}
