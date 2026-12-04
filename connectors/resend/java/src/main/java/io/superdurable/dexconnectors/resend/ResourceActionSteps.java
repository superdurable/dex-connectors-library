// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.AccountReadsModels.DomainClaim;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class ResourceActionSteps {
    private ResourceActionSteps() {}

    /** Concrete Dex Step input for the stopAutomation result. */
    public static final class StopAutomationResult extends MutationResult<AutomationStatus> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public StopAutomationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationStatus value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the stopAutomation action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, StopAutomationInput, AutomationStatus, StopAutomationResult>
                    newStopAutomationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<StopAutomationInput, AutomationStatus> operation,
                            ConnectionRef connection,
                            Function<I, StopAutomationInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                StopAutomationResult::new);
    }

    /** Concrete Dex Step input for the addContactToSegment result. */
    public static final class AddContactToSegmentResult
            extends MutationResult<ContactSegmentReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public AddContactToSegmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactSegmentReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the addContactToSegment action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ContactSegmentInput,
                            ContactSegmentReference,
                            AddContactToSegmentResult>
                    newAddContactToSegmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ContactSegmentInput, ContactSegmentReference> operation,
                            ConnectionRef connection,
                            Function<I, ContactSegmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                AddContactToSegmentResult::new);
    }

    /** Concrete Dex Step input for the removeContactFromSegment result. */
    public static final class RemoveContactFromSegmentResult
            extends MutationResult<RemovedContactSegment> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public RemoveContactFromSegmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") RemovedContactSegment value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the removeContactFromSegment action to a named Resend connection and its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ContactSegmentInput,
                            RemovedContactSegment,
                            RemoveContactFromSegmentResult>
                    newRemoveContactFromSegmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ContactSegmentInput, RemovedContactSegment> operation,
                            ConnectionRef connection,
                            Function<I, ContactSegmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                RemoveContactFromSegmentResult::new);
    }

    /** Concrete Dex Step input for the publishTemplate result. */
    public static final class PublishTemplateResult extends MutationResult<TemplateReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public PublishTemplateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TemplateReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the publishTemplate action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, PublishTemplateInput, TemplateReference, PublishTemplateResult>
                    newPublishTemplateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<PublishTemplateInput, TemplateReference> operation,
                            ConnectionRef connection,
                            Function<I, PublishTemplateInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PublishTemplateResult::new);
    }

    /** Concrete Dex Step input for the cancelBroadcast result. */
    public static final class CancelBroadcastResult extends MutationResult<BroadcastReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CancelBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the cancelBroadcast action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CancelBroadcastInput, BroadcastReference, CancelBroadcastResult>
                    newCancelBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CancelBroadcastInput, BroadcastReference> operation,
                            ConnectionRef connection,
                            Function<I, CancelBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CancelBroadcastResult::new);
    }

    /** Concrete Dex Step input for the verifyDomain result. */
    public static final class VerifyDomainResult extends MutationResult<DomainReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public VerifyDomainResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the verifyDomain action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, VerifyDomainInput, DomainReference, VerifyDomainResult>
                    newVerifyDomainStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<VerifyDomainInput, DomainReference> operation,
                            ConnectionRef connection,
                            Function<I, VerifyDomainInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                VerifyDomainResult::new);
    }

    /** Concrete Dex Step input for the cancelScheduledEmail result. */
    public static final class CancelScheduledEmailResult extends MutationResult<EmailReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public CancelScheduledEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the cancelScheduledEmail action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            CancelScheduledEmailInput,
                            EmailReference,
                            CancelScheduledEmailResult>
                    newCancelScheduledEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CancelScheduledEmailInput, EmailReference> operation,
                            ConnectionRef connection,
                            Function<I, CancelScheduledEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CancelScheduledEmailResult::new);
    }

    /** Concrete Dex Step input for the verifyDomainClaim result. */
    public static final class VerifyDomainClaimResult extends MutationResult<DomainClaim> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public VerifyDomainClaimResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainClaim value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the verifyDomainClaim action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, VerifyDomainClaimInput, DomainClaim, VerifyDomainClaimResult>
                    newVerifyDomainClaimStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<VerifyDomainClaimInput, DomainClaim> operation,
                            ConnectionRef connection,
                            Function<I, VerifyDomainClaimInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                VerifyDomainClaimResult::new);
    }
}
