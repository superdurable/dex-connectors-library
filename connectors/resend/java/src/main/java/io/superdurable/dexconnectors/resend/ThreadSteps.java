// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.InboxesModels.InboxThreadReference;
import io.superdurable.dexconnectors.resend.ThreadModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class ThreadSteps {
    private ThreadSteps() {}

    /** Concrete Dex Step input for the updateInboxThread result. */
    public static final class UpdateInboxThreadResult extends MutationResult<InboxThreadReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateInboxThreadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateInboxThread action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            UpdateInboxThreadInput,
                            InboxThreadReference,
                            UpdateInboxThreadResult>
                    newUpdateInboxThreadStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateInboxThreadInput, InboxThreadReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateInboxThreadInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateInboxThreadResult::new);
    }

    /** Concrete Dex Step input for the addInboxThreadLabels result. */
    public static final class AddInboxThreadLabelsResult
            extends MutationResult<InboxThreadLabelList> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public AddInboxThreadLabelsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadLabelList value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the addInboxThreadLabels action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ChangeInboxThreadLabelsInput,
                            InboxThreadLabelList,
                            AddInboxThreadLabelsResult>
                    newAddInboxThreadLabelsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ChangeInboxThreadLabelsInput, InboxThreadLabelList> operation,
                            ConnectionRef connection,
                            Function<I, ChangeInboxThreadLabelsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                AddInboxThreadLabelsResult::new);
    }

    /** Concrete Dex Step input for the setInboxThreadLabels result. */
    public static final class SetInboxThreadLabelsResult
            extends MutationResult<InboxThreadLabelList> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SetInboxThreadLabelsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadLabelList value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the setInboxThreadLabels action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ChangeInboxThreadLabelsInput,
                            InboxThreadLabelList,
                            SetInboxThreadLabelsResult>
                    newSetInboxThreadLabelsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ChangeInboxThreadLabelsInput, InboxThreadLabelList> operation,
                            ConnectionRef connection,
                            Function<I, ChangeInboxThreadLabelsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SetInboxThreadLabelsResult::new);
    }

    /** Concrete Dex Step input for the removeInboxThreadLabel result. */
    public static final class RemoveInboxThreadLabelResult
            extends MutationResult<InboxThreadLabelList> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public RemoveInboxThreadLabelResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadLabelList value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the removeInboxThreadLabel action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            RemoveInboxThreadLabelInput,
                            InboxThreadLabelList,
                            RemoveInboxThreadLabelResult>
                    newRemoveInboxThreadLabelStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<RemoveInboxThreadLabelInput, InboxThreadLabelList> operation,
                            ConnectionRef connection,
                            Function<I, RemoveInboxThreadLabelInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                RemoveInboxThreadLabelResult::new);
    }
}
