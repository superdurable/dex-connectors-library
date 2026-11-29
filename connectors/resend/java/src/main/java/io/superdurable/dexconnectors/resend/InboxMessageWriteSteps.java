// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxDraftReference;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class InboxMessageWriteSteps {
    private InboxMessageWriteSteps() {}

    /** Concrete Dex Step input for the replyInboxThreadEmail result. */
    public static final class ReplyInboxThreadEmailResult
            extends MutationResult<SentInboxThreadEmail> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ReplyInboxThreadEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentInboxThreadEmail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the replyInboxThreadEmail action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ReplyInboxThreadEmailInput,
                            SentInboxThreadEmail,
                            ReplyInboxThreadEmailResult>
                    newReplyInboxThreadEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ReplyInboxThreadEmailInput, SentInboxThreadEmail> operation,
                            ConnectionRef connection,
                            Function<I, ReplyInboxThreadEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReplyInboxThreadEmailResult::new);
    }

    /** Concrete Dex Step input for the forwardInboxThreadEmail result. */
    public static final class ForwardInboxThreadEmailResult
            extends MutationResult<SentInboxThreadEmail> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ForwardInboxThreadEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentInboxThreadEmail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the forwardInboxThreadEmail action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ForwardInboxThreadEmailInput,
                            SentInboxThreadEmail,
                            ForwardInboxThreadEmailResult>
                    newForwardInboxThreadEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ForwardInboxThreadEmailInput, SentInboxThreadEmail> operation,
                            ConnectionRef connection,
                            Function<I, ForwardInboxThreadEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ForwardInboxThreadEmailResult::new);
    }

    /** Concrete Dex Step input for the createInboxDraft result. */
    public static final class CreateInboxDraftResult extends MutationResult<InboxDraftReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateInboxDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxDraftReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createInboxDraft action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateInboxDraftInput, InboxDraftReference, CreateInboxDraftResult>
                    newCreateInboxDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateInboxDraftInput, InboxDraftReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateInboxDraftInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateInboxDraftResult::new);
    }

    /** Concrete Dex Step input for the sendInboxDraft result. */
    public static final class SendInboxDraftResult extends MutationResult<SentInboxDraft> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SendInboxDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentInboxDraft value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the sendInboxDraft action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendInboxDraftInput, SentInboxDraft, SendInboxDraftResult>
                    newSendInboxDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendInboxDraftInput, SentInboxDraft> operation,
                            ConnectionRef connection,
                            Function<I, SendInboxDraftInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendInboxDraftResult::new);
    }
}
