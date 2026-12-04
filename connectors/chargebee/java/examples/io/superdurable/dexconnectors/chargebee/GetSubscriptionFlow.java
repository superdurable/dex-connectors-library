// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one subscription by its Chargebee ID. */
public final class GetSubscriptionFlow implements Flow<GetSubscriptionInput> {
    private final QueryStep<
                    GetSubscriptionInput,
                    GetSubscriptionInput,
                    SubscriptionStatus,
                    GetSubscriptionResult>
            query;
    private final ReturnSubscriptionStatus complete = new ReturnSubscriptionStatus();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public GetSubscriptionFlow(Query<GetSubscriptionInput, SubscriptionStatus> operation) {
        query =
                new QueryStep<
                        GetSubscriptionInput,
                        GetSubscriptionInput,
                        SubscriptionStatus,
                        GetSubscriptionResult>(
                        ChargebeeSteps.newGetSubscriptionStep(
                                        "GetSubscription",
                                        GetSubscriptionInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "Read one subscription by its Chargebee ID."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("found", ReturnSubscriptionStatus.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeGetSubscription";
    }

    @Override
    public StepList<GetSubscriptionInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the getSubscription result."
    public static final class ReturnSubscriptionStatus implements Step<GetSubscriptionResult> {
        @Override
        public Class<GetSubscriptionResult> getInputType() {
            return GetSubscriptionResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSubscriptionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
