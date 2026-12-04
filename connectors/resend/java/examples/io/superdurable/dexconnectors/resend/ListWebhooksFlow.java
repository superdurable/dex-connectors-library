// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** List webhooks from Resend. */
public final class ListWebhooksFlow implements Flow<ListWebhooksInput> {
    private final QueryStep<ListWebhooksInput, ListWebhooksInput, WebhookPage, ListWebhooksResult>
            query;
    private final ReturnWebhookPage complete = new ReturnWebhookPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListWebhooksFlow(Query<ListWebhooksInput, WebhookPage> operation) {
        query =
                new QueryStep<
                        ListWebhooksInput, ListWebhooksInput, WebhookPage, ListWebhooksResult>(
                        ResendQueries.newListWebhooksStep(
                                        "ListWebhooks",
                                        ListWebhooksInput.class,
                                        new StepAnnotations(
                                                "list-webhooks",
                                                "Resend webhooks",
                                                "List webhooks from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnWebhookPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListWebhooks";
    }

    @Override
    public StepList<ListWebhooksInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-webhooks group-label:"Resend webhooks"
    // dex:explanation text:"Return the WebhookPage result."
    public static final class ReturnWebhookPage implements Step<ListWebhooksResult> {
        @Override
        public Class<ListWebhooksResult> getInputType() {
            return ListWebhooksResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListWebhooksResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
