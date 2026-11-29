// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.ContactReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxReference;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class ResourceCreationSteps {
    private ResourceCreationSteps() {}

    /** Concrete Dex Step input for the createContact result. */
    public static final class CreateContactResult extends MutationResult<ContactReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createContact action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateContactInput, ContactReference, CreateContactResult>
                    newCreateContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateContactInput, ContactReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateContactInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateContactResult::new);
    }

    /** Concrete Dex Step input for the createInbox result. */
    public static final class CreateInboxResult extends MutationResult<InboxReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateInboxResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createInbox action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateInboxInput, InboxReference, CreateInboxResult>
                    newCreateInboxStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateInboxInput, InboxReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateInboxInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateInboxResult::new);
    }

    /** Concrete Dex Step input for the createSuppression result. */
    public static final class CreateSuppressionResult extends MutationResult<SuppressionReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateSuppressionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SuppressionReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createSuppression action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            CreateSuppressionInput,
                            SuppressionReference,
                            CreateSuppressionResult>
                    newCreateSuppressionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateSuppressionInput, SuppressionReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateSuppressionInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateSuppressionResult::new);
    }

    /** Concrete Dex Step input for the batchAddSuppressions result. */
    public static final class BatchAddSuppressionsResult extends MutationResult<SuppressionBatch> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public BatchAddSuppressionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SuppressionBatch value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the batchAddSuppressions action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            BatchAddSuppressionsInput,
                            SuppressionBatch,
                            BatchAddSuppressionsResult>
                    newBatchAddSuppressionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<BatchAddSuppressionsInput, SuppressionBatch> operation,
                            ConnectionRef connection,
                            Function<I, BatchAddSuppressionsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                BatchAddSuppressionsResult::new);
    }

    /** Concrete Dex Step input for the sendBroadcast result. */
    public static final class SendBroadcastResult extends MutationResult<BroadcastReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SendBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the sendBroadcast action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, SendBroadcastInput, BroadcastReference, SendBroadcastResult>
                    newSendBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendBroadcastInput, BroadcastReference> operation,
                            ConnectionRef connection,
                            Function<I, SendBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendBroadcastResult::new);
    }
}
