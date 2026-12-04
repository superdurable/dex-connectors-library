// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of subscription metadata. */
public final class ListSubscriptionsFlow implements Flow<ListSubscriptionsInput> {
    private final QueryStep<
                    ListSubscriptionsInput,
                    ListSubscriptionsInput,
                    SubscriptionPage,
                    ListSubscriptionsResult>
            query;
    private final ReturnSubscriptionPage complete = new ReturnSubscriptionPage();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public ListSubscriptionsFlow(Query<ListSubscriptionsInput, SubscriptionPage> operation) {
        query =
                new QueryStep<
                        ListSubscriptionsInput,
                        ListSubscriptionsInput,
                        SubscriptionPage,
                        ListSubscriptionsResult>(
                        ChargebeeSteps.newListSubscriptionsStep(
                                        "ListSubscriptions",
                                        ListSubscriptionsInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "List a page of subscription metadata."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("listed", ReturnSubscriptionPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeListSubscriptions";
    }

    @Override
    public StepList<ListSubscriptionsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the listSubscriptions result."
    public static final class ReturnSubscriptionPage implements Step<ListSubscriptionsResult> {
        @Override
        public Class<ListSubscriptionsResult> getInputType() {
            return ListSubscriptionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSubscriptionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
