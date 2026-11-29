// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.AccountReadsModels.DomainClaim;
import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceActionModels.DomainReference;
import io.superdurable.dexconnectors.resend.ResourceActionModels.TemplateReference;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.AutomationReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.ContactPropertyReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.ContactReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.EventReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxLabelReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.SegmentReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.TopicReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.WebhookReference;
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

    /** Concrete Dex Step input for the createDomain result. */
    public static final class CreateDomainResult extends MutationResult<DomainReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateDomainResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createDomain action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateDomainInput, DomainReference, CreateDomainResult>
                    newCreateDomainStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateDomainInput, DomainReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateDomainInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateDomainResult::new);
    }

    /** Concrete Dex Step input for the createDomainClaim result. */
    public static final class CreateDomainClaimResult extends MutationResult<DomainClaim> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateDomainClaimResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainClaim value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createDomainClaim action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateDomainClaimInput, DomainClaim, CreateDomainClaimResult>
                    newCreateDomainClaimStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateDomainClaimInput, DomainClaim> operation,
                            ConnectionRef connection,
                            Function<I, CreateDomainClaimInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateDomainClaimResult::new);
    }

    /** Concrete Dex Step input for the createInboxLabel result. */
    public static final class CreateInboxLabelResult extends MutationResult<InboxLabelReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateInboxLabelResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxLabelReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createInboxLabel action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateInboxLabelInput, InboxLabelReference, CreateInboxLabelResult>
                    newCreateInboxLabelStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateInboxLabelInput, InboxLabelReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateInboxLabelInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateInboxLabelResult::new);
    }

    /** Concrete Dex Step input for the createSegment result. */
    public static final class CreateSegmentResult extends MutationResult<SegmentReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateSegmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SegmentReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createSegment action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateSegmentInput, SegmentReference, CreateSegmentResult>
                    newCreateSegmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateSegmentInput, SegmentReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateSegmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateSegmentResult::new);
    }

    /** Concrete Dex Step input for the createTopic result. */
    public static final class CreateTopicResult extends MutationResult<TopicReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateTopicResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TopicReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createTopic action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTopicInput, TopicReference, CreateTopicResult>
                    newCreateTopicStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTopicInput, TopicReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateTopicInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTopicResult::new);
    }

    /** Concrete Dex Step input for the createContactProperty result. */
    public static final class CreateContactPropertyResult
            extends MutationResult<ContactPropertyReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateContactPropertyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactPropertyReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the createContactProperty action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            CreateContactPropertyInput,
                            ContactPropertyReference,
                            CreateContactPropertyResult>
                    newCreateContactPropertyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateContactPropertyInput, ContactPropertyReference>
                                    operation,
                            ConnectionRef connection,
                            Function<I, CreateContactPropertyInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateContactPropertyResult::new);
    }

    /** Concrete Dex Step input for the createWebhook result. */
    public static final class CreateWebhookResult extends MutationResult<WebhookReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateWebhookResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createWebhook action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateWebhookInput, WebhookReference, CreateWebhookResult>
                    newCreateWebhookStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateWebhookInput, WebhookReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateWebhookInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateWebhookResult::new);
    }

    /** Concrete Dex Step input for the createEvent result. */
    public static final class CreateEventResult extends MutationResult<EventReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createEvent action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateEventInput, EventReference, CreateEventResult>
                    newCreateEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateEventInput, EventReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateEventResult::new);
    }

    /** Concrete Dex Step input for the createBroadcast result. */
    public static final class CreateBroadcastResult extends MutationResult<BroadcastReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createBroadcast action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateBroadcastInput, BroadcastReference, CreateBroadcastResult>
                    newCreateBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateBroadcastInput, BroadcastReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateBroadcastResult::new);
    }

    /** Concrete Dex Step input for the createTemplate result. */
    public static final class CreateTemplateResult extends MutationResult<TemplateReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateTemplateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TemplateReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createTemplate action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateTemplateInput, TemplateReference, CreateTemplateResult>
                    newCreateTemplateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTemplateInput, TemplateReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateTemplateInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTemplateResult::new);
    }

    /** Concrete Dex Step input for the createAutomation result. */
    public static final class CreateAutomationResult extends MutationResult<AutomationReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CreateAutomationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the createAutomation action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateAutomationInput, AutomationReference, CreateAutomationResult>
                    newCreateAutomationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateAutomationInput, AutomationReference> operation,
                            ConnectionRef connection,
                            Function<I, CreateAutomationInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateAutomationResult::new);
    }
}
