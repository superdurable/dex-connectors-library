// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Webhook. */
public final class WebhookSteps {
    private WebhookSteps() {}

    /** Concrete Dex Step input for a SendEvent result. */
    public static final class SendEventResult extends MutationResult<SendEventOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SendEventOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SendEvent mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendEventInput, SendEventOutput, SendEventResult>
                    newSendEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendEventInput, SendEventOutput> operation,
                            ConnectionRef connection,
                            Function<I, SendEventInput> mapInput) {
        if (!"webhook".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Webhook connection provider is invalid");
        }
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
