// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shengshu;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Vidu. */
public final class TaskStatusSteps {
    private TaskStatusSteps() {}

    /** Concrete Dex Step input for a GetTaskStatus result. */
    public static final class GetTaskStatusResult extends QueryResult<GetTaskStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTaskStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetTaskStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTaskStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTaskStatusInput, GetTaskStatusOutput, GetTaskStatusResult>
                    newGetTaskStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTaskStatusInput, GetTaskStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetTaskStatusInput> mapInput) {
        if (!"shengshu".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Vidu connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTaskStatusResult::new);
    }
}
