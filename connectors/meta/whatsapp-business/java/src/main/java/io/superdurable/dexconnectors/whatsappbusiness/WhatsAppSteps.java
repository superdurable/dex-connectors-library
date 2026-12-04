// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for WhatsApp. */
public final class WhatsAppSteps {
    private WhatsAppSteps() {}

    /** Concrete Dex Step input for a ListPhoneNumbers result. */
    public static final class ListPhoneNumbersResult extends QueryResult<PhoneNumbersPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListPhoneNumbersResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PhoneNumbersPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListPhoneNumbers query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListPhoneNumbersInput, PhoneNumbersPage, ListPhoneNumbersResult>
                    newListPhoneNumbersStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListPhoneNumbersInput, PhoneNumbersPage> operation,
                            ConnectionRef connection,
                            Function<I, ListPhoneNumbersInput> mapInput) {
        if (!"whatsapp-business".equals(connection.getProvider())) {
            throw new IllegalArgumentException("WhatsApp connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListPhoneNumbersResult::new);
    }

    /** Concrete Dex Step input for a SendTextMessage result. */
    public static final class SendTextMessageResult extends MutationResult<SentMessage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendTextMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SendTextMessage mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendTextMessageInput, SentMessage, SendTextMessageResult>
                    newSendTextMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendTextMessageInput, SentMessage> operation,
                            ConnectionRef connection,
                            Function<I, SendTextMessageInput> mapInput) {
        if (!"whatsapp-business".equals(connection.getProvider())) {
            throw new IllegalArgumentException("WhatsApp connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendTextMessageResult::new);
    }

    /** Concrete Dex Step input for a SendTemplateMessage result. */
    public static final class SendTemplateMessageResult extends MutationResult<SentMessage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendTemplateMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the SendTemplateMessage mutation to a named connection and configure its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, SendTemplateMessageInput, SentMessage, SendTemplateMessageResult>
                    newSendTemplateMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendTemplateMessageInput, SentMessage> operation,
                            ConnectionRef connection,
                            Function<I, SendTemplateMessageInput> mapInput) {
        if (!"whatsapp-business".equals(connection.getProvider())) {
            throw new IllegalArgumentException("WhatsApp connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendTemplateMessageResult::new);
    }
}
