// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class ResourceDeletionSteps {
    private ResourceDeletionSteps() {}

    /** Concrete Dex Step input for the deleteContact result. */
    public static final class DeleteContactResult extends MutationResult<DeletedContact> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedContact value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteContact deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteContactInput, DeletedContact, DeleteContactResult>
                    newDeleteContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteContactInput, DeletedContact> operation,
                            ConnectionRef connection,
                            Function<I, DeleteContactInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteContactResult::new);
    }

    /** Concrete Dex Step input for the deleteDomain result. */
    public static final class DeleteDomainResult extends MutationResult<DeletedDomain> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteDomainResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedDomain value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteDomain deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteDomainInput, DeletedDomain, DeleteDomainResult>
                    newDeleteDomainStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteDomainInput, DeletedDomain> operation,
                            ConnectionRef connection,
                            Function<I, DeleteDomainInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteDomainResult::new);
    }

    /** Concrete Dex Step input for the deleteTopic result. */
    public static final class DeleteTopicResult extends MutationResult<DeletedTopic> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteTopicResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedTopic value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteTopic deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteTopicInput, DeletedTopic, DeleteTopicResult>
                    newDeleteTopicStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteTopicInput, DeletedTopic> operation,
                            ConnectionRef connection,
                            Function<I, DeleteTopicInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteTopicResult::new);
    }

    /** Concrete Dex Step input for the deleteSegment result. */
    public static final class DeleteSegmentResult extends MutationResult<DeletedSegment> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteSegmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedSegment value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteSegment deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteSegmentInput, DeletedSegment, DeleteSegmentResult>
                    newDeleteSegmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteSegmentInput, DeletedSegment> operation,
                            ConnectionRef connection,
                            Function<I, DeleteSegmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteSegmentResult::new);
    }

    /** Concrete Dex Step input for the deleteContactProperty result. */
    public static final class DeleteContactPropertyResult
            extends MutationResult<DeletedContactProperty> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteContactPropertyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedContactProperty value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the deleteContactProperty deletion to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            DeleteContactPropertyInput,
                            DeletedContactProperty,
                            DeleteContactPropertyResult>
                    newDeleteContactPropertyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteContactPropertyInput, DeletedContactProperty> operation,
                            ConnectionRef connection,
                            Function<I, DeleteContactPropertyInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteContactPropertyResult::new);
    }

    /** Concrete Dex Step input for the deleteBroadcast result. */
    public static final class DeleteBroadcastResult extends MutationResult<DeletedBroadcast> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedBroadcast value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteBroadcast deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteBroadcastInput, DeletedBroadcast, DeleteBroadcastResult>
                    newDeleteBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteBroadcastInput, DeletedBroadcast> operation,
                            ConnectionRef connection,
                            Function<I, DeleteBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteBroadcastResult::new);
    }

    /** Concrete Dex Step input for the deleteTemplate result. */
    public static final class DeleteTemplateResult extends MutationResult<DeletedTemplate> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteTemplateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedTemplate value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteTemplate deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteTemplateInput, DeletedTemplate, DeleteTemplateResult>
                    newDeleteTemplateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteTemplateInput, DeletedTemplate> operation,
                            ConnectionRef connection,
                            Function<I, DeleteTemplateInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteTemplateResult::new);
    }

    /** Concrete Dex Step input for the deleteSuppression result. */
    public static final class DeleteSuppressionResult extends MutationResult<DeletedSuppression> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteSuppressionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedSuppression value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteSuppression deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteSuppressionInput, DeletedSuppression, DeleteSuppressionResult>
                    newDeleteSuppressionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteSuppressionInput, DeletedSuppression> operation,
                            ConnectionRef connection,
                            Function<I, DeleteSuppressionInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteSuppressionResult::new);
    }

    /** Concrete Dex Step input for the deleteWebhook result. */
    public static final class DeleteWebhookResult extends MutationResult<DeletedWebhook> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteWebhookResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedWebhook value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteWebhook deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteWebhookInput, DeletedWebhook, DeleteWebhookResult>
                    newDeleteWebhookStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteWebhookInput, DeletedWebhook> operation,
                            ConnectionRef connection,
                            Function<I, DeleteWebhookInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteWebhookResult::new);
    }

    /** Concrete Dex Step input for the deleteEvent result. */
    public static final class DeleteEventResult extends MutationResult<DeletedEvent> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedEvent value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteEvent deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteEventInput, DeletedEvent, DeleteEventResult>
                    newDeleteEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteEventInput, DeletedEvent> operation,
                            ConnectionRef connection,
                            Function<I, DeleteEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteEventResult::new);
    }

    /** Concrete Dex Step input for the deleteAutomation result. */
    public static final class DeleteAutomationResult extends MutationResult<DeletedAutomation> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteAutomationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedAutomation value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteAutomation deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteAutomationInput, DeletedAutomation, DeleteAutomationResult>
                    newDeleteAutomationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteAutomationInput, DeletedAutomation> operation,
                            ConnectionRef connection,
                            Function<I, DeleteAutomationInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteAutomationResult::new);
    }

    /** Concrete Dex Step input for the deleteInbox result. */
    public static final class DeleteInboxResult extends MutationResult<DeletedInbox> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteInboxResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedInbox value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteInbox deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteInboxInput, DeletedInbox, DeleteInboxResult>
                    newDeleteInboxStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteInboxInput, DeletedInbox> operation,
                            ConnectionRef connection,
                            Function<I, DeleteInboxInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteInboxResult::new);
    }

    /** Concrete Dex Step input for the deleteInboxLabel result. */
    public static final class DeleteInboxLabelResult extends MutationResult<DeletedInboxLabel> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteInboxLabelResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedInboxLabel value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteInboxLabel deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteInboxLabelInput, DeletedInboxLabel, DeleteInboxLabelResult>
                    newDeleteInboxLabelStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteInboxLabelInput, DeletedInboxLabel> operation,
                            ConnectionRef connection,
                            Function<I, DeleteInboxLabelInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteInboxLabelResult::new);
    }

    /** Concrete Dex Step input for the deleteInboxThread result. */
    public static final class DeleteInboxThreadResult extends MutationResult<DeletedInboxThread> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteInboxThreadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedInboxThread value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteInboxThread deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteInboxThreadInput, DeletedInboxThread, DeleteInboxThreadResult>
                    newDeleteInboxThreadStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteInboxThreadInput, DeletedInboxThread> operation,
                            ConnectionRef connection,
                            Function<I, DeleteInboxThreadInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteInboxThreadResult::new);
    }

    /** Concrete Dex Step input for the deleteInboxDraft result. */
    public static final class DeleteInboxDraftResult extends MutationResult<DeletedInboxDraft> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public DeleteInboxDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedInboxDraft value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deleteInboxDraft deletion to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteInboxDraftInput, DeletedInboxDraft, DeleteInboxDraftResult>
                    newDeleteInboxDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteInboxDraftInput, DeletedInboxDraft> operation,
                            ConnectionRef connection,
                            Function<I, DeleteInboxDraftInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteInboxDraftResult::new);
    }
}
