// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** List webhook events from Resend. */
public final class ListWebhookEventsFlow implements Flow<ListWebhookEventsInput> {
    private final QueryStep<
                    ListWebhookEventsInput,
                    ListWebhookEventsInput,
                    WebhookEventPage,
                    ListWebhookEventsResult>
            query;
    private final ReturnWebhookEventPage complete = new ReturnWebhookEventPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListWebhookEventsFlow(Query<ListWebhookEventsInput, WebhookEventPage> operation) {
        query =
                new QueryStep<
                        ListWebhookEventsInput,
                        ListWebhookEventsInput,
                        WebhookEventPage,
                        ListWebhookEventsResult>(
                        ResendQueries.newListWebhookEventsStep(
                                        "ListWebhookEvents",
                                        ListWebhookEventsInput.class,
                                        new StepAnnotations(
                                                "list-webhook-events",
                                                "Resend webhooks",
                                                "List webhook events from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnWebhookEventPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListWebhookEvents";
    }

    @Override
    public StepList<ListWebhookEventsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-webhook-events group-label:"Resend webhooks"
    // dex:explanation text:"Return the WebhookEventPage result."
    public static final class ReturnWebhookEventPage implements Step<ListWebhookEventsResult> {
        @Override
        public Class<ListWebhookEventsResult> getInputType() {
            return ListWebhookEventsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListWebhookEventsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
