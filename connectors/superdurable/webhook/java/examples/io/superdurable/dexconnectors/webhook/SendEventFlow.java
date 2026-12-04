// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webhook.WebhookSteps.*;

/** Deliver a signed JSON event to the configured HTTPS receiver. */
public final class SendEventFlow implements Flow<SendEventInput> {
    private final MutationStep<SendEventInput, SendEventInput, SendEventOutput, SendEventResult>
            write;
    private final ReturnSendEventOutput complete = new ReturnSendEventOutput();

    /** Bind the Webhook operation when the Worker registers this Flow. */
    public SendEventFlow(Mutation<SendEventInput, SendEventOutput> operation) {
        write =
                new MutationStep<SendEventInput, SendEventInput, SendEventOutput, SendEventResult>(
                        WebhookSteps.newSendEventStep(
                                        "SendEvent",
                                        SendEventInput.class,
                                        new StepAnnotations(
                                                "webhook",
                                                "Webhook",
                                                "Deliver a signed JSON event to the configured HTTPS receiver."),
                                        operation,
                                        new ConnectionRef("webhook", "webhook-form"),
                                        input -> input)
                                .branch("delivered", ReturnSendEventOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWebhookSendEvent";
    }

    @Override
    public StepList<SendEventInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:webhook group-label:"Webhook"
    // dex:explanation text:"Return the selected Webhook result."
    public static final class ReturnSendEventOutput implements Step<SendEventResult> {
        @Override
        public Class<SendEventResult> getInputType() {
            return SendEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
