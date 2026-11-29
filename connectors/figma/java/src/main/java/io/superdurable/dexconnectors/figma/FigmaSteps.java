// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Figma. */
public final class FigmaSteps {
    private FigmaSteps() {}

    /** Concrete Dex Step input for a GetFile result. */
    public static final class GetFileResult extends QueryResult<File> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetFileResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") File value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetFile query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetFileInput, File, GetFileResult> newGetFileStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetFileInput, File> operation,
            ConnectionRef connection,
            Function<I, GetFileInput> mapInput) {
        if (!"figma".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Figma connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetFileResult::new);
    }

    /** Concrete Dex Step input for a GetFileComments result. */
    public static final class GetFileCommentsResult extends QueryResult<FileComments> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetFileCommentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FileComments value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetFileComments query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetFileCommentsInput, FileComments, GetFileCommentsResult>
                    newGetFileCommentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetFileCommentsInput, FileComments> operation,
                            ConnectionRef connection,
                            Function<I, GetFileCommentsInput> mapInput) {
        if (!"figma".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Figma connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetFileCommentsResult::new);
    }

    /** Concrete Dex Step input for a GetFileNodes result. */
    public static final class GetFileNodesResult extends QueryResult<FileNodes> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetFileNodesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FileNodes value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetFileNodes query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetFileNodesInput, FileNodes, GetFileNodesResult>
                    newGetFileNodesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetFileNodesInput, FileNodes> operation,
                            ConnectionRef connection,
                            Function<I, GetFileNodesInput> mapInput) {
        if (!"figma".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Figma connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetFileNodesResult::new);
    }
}
