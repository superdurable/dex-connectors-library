// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.LimitedWriteSteps.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.WebhookEvent;
import io.superdurable.dexconnectors.sdk.*;

/** Replay webhook event in Resend. */
public final class ReplayWebhookEventFlow implements Flow<ReplayWebhookEventInput> {
    private final MutationStep<
                    ReplayWebhookEventInput,
                    ReplayWebhookEventInput,
                    WebhookEvent,
                    ReplayWebhookEventResult>
            action;
    private final ReturnWebhookEvent complete = new ReturnWebhookEvent();

    /** Bind the Resend action when the Worker registers this Flow. */
    public ReplayWebhookEventFlow(Mutation<ReplayWebhookEventInput, WebhookEvent> operation) {
        action =
                new MutationStep<
                        ReplayWebhookEventInput,
                        ReplayWebhookEventInput,
                        WebhookEvent,
                        ReplayWebhookEventResult>(
                        LimitedWriteSteps.newReplayWebhookEventStep(
                                        "ReplayWebhookEvent",
                                        ReplayWebhookEventInput.class,
                                        new StepAnnotations(
                                                "replay-webhook-event",
                                                "Resend",
                                                "Replay webhook event in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("replayed", ReturnWebhookEvent.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendReplayWebhookEvent";
    }

    @Override
    public StepList<ReplayWebhookEventInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:replay-webhook-event group-label:"Resend"
    // dex:explanation text:"Return the WebhookEvent result."
    public static final class ReturnWebhookEvent implements Step<ReplayWebhookEventResult> {
        @Override
        public Class<ReplayWebhookEventResult> getInputType() {
            return ReplayWebhookEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, ReplayWebhookEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
