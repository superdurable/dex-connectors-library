// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.EmailDeliveryModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class EmailDeliverySteps {
    private EmailDeliverySteps() {}

    /** Concrete Dex Step input for the sendEmail result. */
    public static final class SendEmailResult extends MutationResult<SentEmail> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SendEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentEmail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the sendEmail action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendEmailInput, SentEmail, SendEmailResult>
                    newSendEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendEmailInput, SentEmail> operation,
                            ConnectionRef connection,
                            Function<I, SendEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendEmailResult::new);
    }

    /** Concrete Dex Step input for the sendBatchEmails result. */
    public static final class SendBatchEmailsResult extends MutationResult<SentEmailPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SendBatchEmailsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentEmailPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the sendBatchEmails action to a named Resend connection and its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, SendBatchEmailsInput, SentEmailPage, SendBatchEmailsResult>
                    newSendBatchEmailsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendBatchEmailsInput, SentEmailPage> operation,
                            ConnectionRef connection,
                            Function<I, SendBatchEmailsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendBatchEmailsResult::new);
    }
}
