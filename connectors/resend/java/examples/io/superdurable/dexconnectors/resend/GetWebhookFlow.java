// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get webhook from Resend. */
public final class GetWebhookFlow implements Flow<GetWebhookInput> {
    private final QueryStep<GetWebhookInput, GetWebhookInput, Webhook, GetWebhookResult> query;
    private final ReturnWebhook complete = new ReturnWebhook();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetWebhookFlow(Query<GetWebhookInput, Webhook> operation) {
        query =
                new QueryStep<GetWebhookInput, GetWebhookInput, Webhook, GetWebhookResult>(
                        ResendQueries.newGetWebhookStep(
                                        "GetWebhook",
                                        GetWebhookInput.class,
                                        new StepAnnotations(
                                                "get-webhook",
                                                "Resend webhooks",
                                                "Get webhook from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnWebhook.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetWebhook";
    }

    @Override
    public StepList<GetWebhookInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-webhook group-label:"Resend webhooks"
    // dex:explanation text:"Return the Webhook result."
    public static final class ReturnWebhook implements Step<GetWebhookResult> {
        @Override
        public Class<GetWebhookResult> getInputType() {
            return GetWebhookResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetWebhookResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
