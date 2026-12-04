// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** List webhook event attempts from Resend. */
public final class ListWebhookEventAttemptsFlow implements Flow<ListWebhookEventAttemptsInput> {
    private final QueryStep<
                    ListWebhookEventAttemptsInput,
                    ListWebhookEventAttemptsInput,
                    WebhookEventAttemptPage,
                    ListWebhookEventAttemptsResult>
            query;
    private final ReturnWebhookEventAttemptPage complete = new ReturnWebhookEventAttemptPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListWebhookEventAttemptsFlow(
            Query<ListWebhookEventAttemptsInput, WebhookEventAttemptPage> operation) {
        query =
                new QueryStep<
                        ListWebhookEventAttemptsInput,
                        ListWebhookEventAttemptsInput,
                        WebhookEventAttemptPage,
                        ListWebhookEventAttemptsResult>(
                        ResendQueries.newListWebhookEventAttemptsStep(
                                        "ListWebhookEventAttempts",
                                        ListWebhookEventAttemptsInput.class,
                                        new StepAnnotations(
                                                "list-webhook-event-attempts",
                                                "Resend webhooks",
                                                "List webhook event attempts from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnWebhookEventAttemptPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListWebhookEventAttempts";
    }

    @Override
    public StepList<ListWebhookEventAttemptsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-webhook-event-attempts group-label:"Resend webhooks"
    // dex:explanation text:"Return the WebhookEventAttemptPage result."
    public static final class ReturnWebhookEventAttemptPage
            implements Step<ListWebhookEventAttemptsResult> {
        @Override
        public Class<ListWebhookEventAttemptsResult> getInputType() {
            return ListWebhookEventAttemptsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListWebhookEventAttemptsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
