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

    /** Concrete Dex Step input for an updateTask result. */
    public static final class UpdateTaskResult extends MutationResult<UpdateTaskOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UpdateTaskOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateTask Mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTaskInput, UpdateTaskOutput, UpdateTaskResult>
                    newUpdateTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTaskInput, UpdateTaskOutput> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTaskInput> mapInput) {
        if (!"asana".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Asana connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateTaskResult::new);
    }

    /** Concrete Dex Step input for a createTask result. */
    public static final class CreateTaskResult extends MutationResult<CreateTaskOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CreateTaskOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createTask Mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTaskInput, CreateTaskOutput, CreateTaskResult>
                    newCreateTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTaskInput, CreateTaskOutput> operation,
                            ConnectionRef connection,
                            Function<I, CreateTaskInput> mapInput) {
        if (!"asana".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Asana connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTaskResult::new);
    }

    /** Concrete Dex Step input for a addComment result. */
    public static final class AddCommentResult extends MutationResult<AddCommentOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public AddCommentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AddCommentOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the addComment Mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, AddCommentInput, AddCommentOutput, AddCommentResult>
                    newAddCommentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<AddCommentInput, AddCommentOutput> operation,
                            ConnectionRef connection,
                            Function<I, AddCommentInput> mapInput) {
        if (!"asana".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Asana connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                AddCommentResult::new);
    }
}
