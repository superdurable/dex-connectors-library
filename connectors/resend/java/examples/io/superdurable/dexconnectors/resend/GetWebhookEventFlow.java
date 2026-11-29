// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get webhook event from Resend. */
public final class GetWebhookEventFlow implements Flow<GetWebhookEventInput> {
    private final QueryStep<
                    GetWebhookEventInput, GetWebhookEventInput, WebhookEvent, GetWebhookEventResult>
            query;
    private final ReturnWebhookEvent complete = new ReturnWebhookEvent();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetWebhookEventFlow(Query<GetWebhookEventInput, WebhookEvent> operation) {
        query =
                new QueryStep<
                        GetWebhookEventInput,
                        GetWebhookEventInput,
                        WebhookEvent,
                        GetWebhookEventResult>(
                        ResendQueries.newGetWebhookEventStep(
                                        "GetWebhookEvent",
                                        GetWebhookEventInput.class,
                                        new StepAnnotations(
                                                "get-webhook-event",
                                                "Resend webhooks",
                                                "Get webhook event from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnWebhookEvent.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetWebhookEvent";
    }

    @Override
    public StepList<GetWebhookEventInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-webhook-event group-label:"Resend webhooks"
    // dex:explanation text:"Return the WebhookEvent result."
    public static final class ReturnWebhookEvent implements Step<GetWebhookEventResult> {
        @Override
        public Class<GetWebhookEventResult> getInputType() {
            return GetWebhookEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetWebhookEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
