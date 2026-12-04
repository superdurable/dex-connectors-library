// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Lambda. */
public final class LambdaSteps {
    private LambdaSteps() {}

    /** Concrete Dex Step input for a GetFunction result. */
    public static final class GetFunctionResult extends QueryResult<FunctionDetails> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetFunctionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FunctionDetails value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetFunction query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetFunctionInput, FunctionDetails, GetFunctionResult>
                    newGetFunctionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetFunctionInput, FunctionDetails> operation,
                            ConnectionRef connection,
                            Function<I, GetFunctionInput> mapInput) {
        if (!"amazon-lambda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lambda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetFunctionResult::new);
    }

    /** Concrete Dex Step input for a ListFunctions result. */
    public static final class ListFunctionsResult extends QueryResult<FunctionPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListFunctionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FunctionPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListFunctions query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListFunctionsInput, FunctionPage, ListFunctionsResult>
                    newListFunctionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListFunctionsInput, FunctionPage> operation,
                            ConnectionRef connection,
                            Function<I, ListFunctionsInput> mapInput) {
        if (!"amazon-lambda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lambda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListFunctionsResult::new);
    }

    /** Concrete Dex Step input for a UpdateFunctionDescription result. */
    public static final class UpdateFunctionDescriptionResult
            extends MutationResult<FunctionDetails> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateFunctionDescriptionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FunctionDetails value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the UpdateFunctionDescription mutation to a named connection and configure its branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            UpdateFunctionDescriptionInput,
                            FunctionDetails,
                            UpdateFunctionDescriptionResult>
                    newUpdateFunctionDescriptionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateFunctionDescriptionInput, FunctionDetails> operation,
                            ConnectionRef connection,
                            Function<I, UpdateFunctionDescriptionInput> mapInput) {
        if (!"amazon-lambda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lambda connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateFunctionDescriptionResult::new);
    }

    /** Concrete Dex Step input for a DeleteFunction result. */
    public static final class DeleteFunctionResult extends MutationResult<FunctionWriteResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteFunctionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FunctionWriteResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteFunction mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteFunctionInput, FunctionWriteResult, DeleteFunctionResult>
                    newDeleteFunctionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteFunctionInput, FunctionWriteResult> operation,
                            ConnectionRef connection,
                            Function<I, DeleteFunctionInput> mapInput) {
        if (!"amazon-lambda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lambda connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteFunctionResult::new);
    }
}
