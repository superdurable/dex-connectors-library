// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for RongCloud. */
public final class RongCloudSteps {
    private RongCloudSteps() {}

    /** Concrete Dex Step input for a CheckUserOnline result. */
    public static final class CheckUserOnlineResult extends QueryResult<CheckUserOnlineOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CheckUserOnlineResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CheckUserOnlineOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CheckUserOnline query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, CheckUserOnlineInput, CheckUserOnlineOutput, CheckUserOnlineResult>
                    newCheckUserOnlineStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<CheckUserOnlineInput, CheckUserOnlineOutput> operation,
                            ConnectionRef connection,
                            Function<I, CheckUserOnlineInput> mapInput) {
        if (!"rongcloud".equals(connection.getProvider())) {
            throw new IllegalArgumentException("RongCloud connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CheckUserOnlineResult::new);
    }
}
