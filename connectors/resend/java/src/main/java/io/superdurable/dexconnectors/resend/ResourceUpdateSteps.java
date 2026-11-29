// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceActionModels.DomainReference;
import io.superdurable.dexconnectors.resend.ResourceActionModels.EmailReference;
import io.superdurable.dexconnectors.resend.ResourceActionModels.TemplateReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class ResourceUpdateSteps {
    private ResourceUpdateSteps() {}

    /** Concrete Dex Step input for the updateContact result. */
    public static final class UpdateContactResult extends MutationResult<ContactReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateContact action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateContactInput, ContactReference, UpdateContactResult>
                    newUpdateContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateContactInput, ContactReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateContactInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateContactResult::new);
    }

    /** Concrete Dex Step input for the updateDomain result. */
    public static final class UpdateDomainResult extends MutationResult<DomainReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateDomainResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateDomain action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateDomainInput, DomainReference, UpdateDomainResult>
                    newUpdateDomainStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateDomainInput, DomainReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateDomainInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateDomainResult::new);
    }

    /** Concrete Dex Step input for the updateSegment result. */
    public static final class UpdateSegmentResult extends MutationResult<SegmentReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateSegmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SegmentReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateSegment action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateSegmentInput, SegmentReference, UpdateSegmentResult>
                    newUpdateSegmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateSegmentInput, SegmentReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateSegmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateSegmentResult::new);
    }

    /** Concrete Dex Step input for the updateTopic result. */
    public static final class UpdateTopicResult extends MutationResult<TopicReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateTopicResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TopicReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateTopic action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTopicInput, TopicReference, UpdateTopicResult>
                    newUpdateTopicStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTopicInput, TopicReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTopicInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateTopicResult::new);
    }

    /** Concrete Dex Step input for the updateInboxLabel result. */
    public static final class UpdateInboxLabelResult extends MutationResult<InboxLabelReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateInboxLabelResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxLabelReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateInboxLabel action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateInboxLabelInput, InboxLabelReference, UpdateInboxLabelResult>
                    newUpdateInboxLabelStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateInboxLabelInput, InboxLabelReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateInboxLabelInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateInboxLabelResult::new);
    }

    /** Concrete Dex Step input for the updateInbox result. */
    public static final class UpdateInboxResult extends MutationResult<InboxReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateInboxResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateInbox action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateInboxInput, InboxReference, UpdateInboxResult>
                    newUpdateInboxStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateInboxInput, InboxReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateInboxInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateInboxResult::new);
    }

    /** Concrete Dex Step input for the updateInboxAgent result. */
    public static final class UpdateInboxAgentResult extends MutationResult<InboxAgentReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateInboxAgentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxAgentReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateInboxAgent action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateInboxAgentInput, InboxAgentReference, UpdateInboxAgentResult>
                    newUpdateInboxAgentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateInboxAgentInput, InboxAgentReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateInboxAgentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateInboxAgentResult::new);
    }

    /** Concrete Dex Step input for the updateBroadcast result. */
    public static final class UpdateBroadcastResult extends MutationResult<BroadcastReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateBroadcast action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateBroadcastInput, BroadcastReference, UpdateBroadcastResult>
                    newUpdateBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateBroadcastInput, BroadcastReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateBroadcastResult::new);
    }

    /** Concrete Dex Step input for the updateWebhook result. */
    public static final class UpdateWebhookResult extends MutationResult<WebhookReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateWebhookResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateWebhook action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateWebhookInput, WebhookReference, UpdateWebhookResult>
                    newUpdateWebhookStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateWebhookInput, WebhookReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateWebhookInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateWebhookResult::new);
    }

    /** Concrete Dex Step input for the updateInboxDraft result. */
    public static final class UpdateInboxDraftResult extends MutationResult<InboxDraftReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateInboxDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxDraftReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateInboxDraft action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateInboxDraftInput, InboxDraftReference, UpdateInboxDraftResult>
                    newUpdateInboxDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateInboxDraftInput, InboxDraftReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateInboxDraftInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateInboxDraftResult::new);
    }

    /** Concrete Dex Step input for the updateEvent result. */
    public static final class UpdateEventResult extends MutationResult<EventReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateEvent action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateEventInput, EventReference, UpdateEventResult>
                    newUpdateEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateEventInput, EventReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateEventResult::new);
    }

    /** Concrete Dex Step input for the updateScheduledEmail result. */
    public static final class UpdateScheduledEmailResult extends MutationResult<EmailReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateScheduledEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateScheduledEmail action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            UpdateScheduledEmailInput,
                            EmailReference,
                            UpdateScheduledEmailResult>
                    newUpdateScheduledEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateScheduledEmailInput, EmailReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateScheduledEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateScheduledEmailResult::new);
    }

    /** Concrete Dex Step input for the updateContactProperty result. */
    public static final class UpdateContactPropertyResult
            extends MutationResult<ContactPropertyReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateContactPropertyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactPropertyReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the updateContactProperty action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            UpdateContactPropertyInput,
                            ContactPropertyReference,
                            UpdateContactPropertyResult>
                    newUpdateContactPropertyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateContactPropertyInput, ContactPropertyReference>
                                    operation,
                            ConnectionRef connection,
                            Function<I, UpdateContactPropertyInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateContactPropertyResult::new);
    }

    /** Concrete Dex Step input for the updateContactTopics result. */
    public static final class UpdateContactTopicsResult
            extends MutationResult<UpdatedContactTopics> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateContactTopicsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UpdatedContactTopics value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateContactTopics action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            UpdateContactTopicsInput,
                            UpdatedContactTopics,
                            UpdateContactTopicsResult>
                    newUpdateContactTopicsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateContactTopicsInput, UpdatedContactTopics> operation,
                            ConnectionRef connection,
                            Function<I, UpdateContactTopicsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateContactTopicsResult::new);
    }

    /** Concrete Dex Step input for the updateTemplate result. */
    public static final class UpdateTemplateResult extends MutationResult<TemplateReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateTemplateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TemplateReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateTemplate action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateTemplateInput, TemplateReference, UpdateTemplateResult>
                    newUpdateTemplateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTemplateInput, TemplateReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTemplateInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateTemplateResult::new);
    }

    /** Concrete Dex Step input for the updateAutomation result. */
    public static final class UpdateAutomationResult extends MutationResult<AutomationReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public UpdateAutomationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the updateAutomation action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateAutomationInput, AutomationReference, UpdateAutomationResult>
                    newUpdateAutomationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateAutomationInput, AutomationReference> operation,
                            ConnectionRef connection,
                            Function<I, UpdateAutomationInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateAutomationResult::new);
    }

    /** Concrete Dex Step input for the batchRemoveSuppressions result. */
    public static final class BatchRemoveSuppressionsResult
            extends MutationResult<RemovedSuppressionBatch> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public BatchRemoveSuppressionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") RemovedSuppressionBatch value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the batchRemoveSuppressions action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            BatchRemoveSuppressionsInput,
                            RemovedSuppressionBatch,
                            BatchRemoveSuppressionsResult>
                    newBatchRemoveSuppressionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<BatchRemoveSuppressionsInput, RemovedSuppressionBatch>
                                    operation,
                            ConnectionRef connection,
                            Function<I, BatchRemoveSuppressionsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                BatchRemoveSuppressionsResult::new);
    }
}
