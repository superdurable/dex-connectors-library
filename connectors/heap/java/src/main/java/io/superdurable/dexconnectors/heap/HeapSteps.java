// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Heap. */
public final class HeapSteps {
    private HeapSteps() {}

    /** Concrete Dex Step input for a SetUserProperties result. */
    public static final class SetUserPropertiesResult extends MutationResult<UserPropertiesResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SetUserPropertiesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserPropertiesResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the SetUserProperties mutation to a named connection and configure its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            SetUserPropertiesInput,
                            UserPropertiesResult,
                            SetUserPropertiesResult>
                    newSetUserPropertiesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SetUserPropertiesInput, UserPropertiesResult> operation,
                            ConnectionRef connection,
                            Function<I, SetUserPropertiesInput> mapInput) {
        if (!"heap".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Heap connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SetUserPropertiesResult::new);
    }

    /** Concrete Dex Step input for a SetAccountProperties result. */
    public static final class SetAccountPropertiesResult
            extends MutationResult<AccountPropertiesResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SetAccountPropertiesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AccountPropertiesResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the SetAccountProperties mutation to a named connection and configure its branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            SetAccountPropertiesInput,
                            AccountPropertiesResult,
                            SetAccountPropertiesResult>
                    newSetAccountPropertiesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SetAccountPropertiesInput, AccountPropertiesResult> operation,
                            ConnectionRef connection,
                            Function<I, SetAccountPropertiesInput> mapInput) {
        if (!"heap".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Heap connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SetAccountPropertiesResult::new);
    }

    /** Concrete Dex Step input for a TrackEvent result. */
    public static final class TrackEventResult extends MutationResult<EventTracked> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public TrackEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventTracked value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the TrackEvent mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, TrackEventInput, EventTracked, TrackEventResult>
                    newTrackEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<TrackEventInput, EventTracked> operation,
                            ConnectionRef connection,
                            Function<I, TrackEventInput> mapInput) {
        if (!"heap".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Heap connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TrackEventResult::new);
    }
}
