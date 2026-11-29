// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Asana. */
public final class AsanaSteps {
    private AsanaSteps() {}

    /** Concrete Dex Step input for a GetTask result. */
    public static final class GetTaskResult extends QueryResult<Task> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Task value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTask query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetTaskInput, Task, GetTaskResult> newGetTaskStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetTaskInput, Task> operation,
            ConnectionRef connection,
            Function<I, GetTaskInput> mapInput) {
        if (!"asana".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Asana connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTaskResult::new);
    }

    /** Concrete Dex Step input for a ListTasks result. */
    public static final class ListTasksResult extends QueryResult<ListTasksOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListTasksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListTasksOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListTasks query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTasksInput, ListTasksOutput, ListTasksResult>
                    newListTasksStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTasksInput, ListTasksOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListTasksInput> mapInput) {
        if (!"asana".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Asana connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTasksResult::new);
    }
}
