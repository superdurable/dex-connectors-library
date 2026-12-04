// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceActionModels.TemplateReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.AutomationReference;
import io.superdurable.dexconnectors.resend.WebhooksModels.WebhookEvent;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class LimitedWriteSteps {
    private LimitedWriteSteps() {}

    /** Concrete Dex Step input for the duplicateTemplate result. */
    public static final class DuplicateTemplateResult extends MutationResult<TemplateReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DuplicateTemplateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TemplateReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the duplicateTemplate action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DuplicateTemplateInput, TemplateReference, DuplicateTemplateResult>
                    newDuplicateTemplateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DuplicateTemplateInput, TemplateReference> operation,
                            ConnectionRef connection,
                            Function<I, DuplicateTemplateInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DuplicateTemplateResult::new);
    }

    /** Concrete Dex Step input for the duplicateAutomation result. */
    public static final class DuplicateAutomationResult
            extends MutationResult<AutomationReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DuplicateAutomationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the duplicateAutomation action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            DuplicateAutomationInput,
                            AutomationReference,
                            DuplicateAutomationResult>
                    newDuplicateAutomationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DuplicateAutomationInput, AutomationReference> operation,
                            ConnectionRef connection,
                            Function<I, DuplicateAutomationInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DuplicateAutomationResult::new);
    }

    /** Concrete Dex Step input for the duplicateBroadcast result. */
    public static final class DuplicateBroadcastResult extends MutationResult<BroadcastReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DuplicateBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the duplicateBroadcast action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            DuplicateBroadcastInput,
                            BroadcastReference,
                            DuplicateBroadcastResult>
                    newDuplicateBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DuplicateBroadcastInput, BroadcastReference> operation,
                            ConnectionRef connection,
                            Function<I, DuplicateBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DuplicateBroadcastResult::new);
    }

    /** Concrete Dex Step input for the replayWebhookEvent result. */
    public static final class ReplayWebhookEventResult extends MutationResult<WebhookEvent> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ReplayWebhookEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookEvent value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the replayWebhookEvent action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, ReplayWebhookEventInput, WebhookEvent, ReplayWebhookEventResult>
                    newReplayWebhookEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ReplayWebhookEventInput, WebhookEvent> operation,
                            ConnectionRef connection,
                            Function<I, ReplayWebhookEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReplayWebhookEventResult::new);
    }

    /** Concrete Dex Step input for the sendEvent result. */
    public static final class SendEventResult extends MutationResult<EventSendReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SendEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventSendReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the sendEvent action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendEventInput, EventSendReference, SendEventResult>
                    newSendEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendEventInput, EventSendReference> operation,
                            ConnectionRef connection,
                            Function<I, SendEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendEventResult::new);
    }
}
