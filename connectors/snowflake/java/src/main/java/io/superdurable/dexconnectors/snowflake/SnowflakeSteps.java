// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Snowflake. */
public final class SnowflakeSteps {
    private SnowflakeSteps() {}

    /** Concrete Dex Step input for a CancelStatement result. */
    public static final class CancelStatementResult extends MutationResult<StatementCancellation> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CancelStatementResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") StatementCancellation value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CancelStatement mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CancelStatementInput, StatementCancellation, CancelStatementResult>
                    newCancelStatementStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CancelStatementInput, StatementCancellation> operation,
                            ConnectionRef connection,
                            Function<I, CancelStatementInput> mapInput) {
        if (!"snowflake".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Snowflake connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CancelStatementResult::new);
    }
}
