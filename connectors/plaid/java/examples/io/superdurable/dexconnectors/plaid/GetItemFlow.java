// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.plaid.PlaidSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the identity and products for the linked Item. */
public final class GetItemFlow implements Flow<GetItemInput> {
    private final QueryStep<GetItemInput, GetItemInput, ItemSummary, GetItemResult> query;
    private final ReturnItemSummary complete = new ReturnItemSummary();

    /** Bind the Plaid query when the Worker registers this Flow. */
    public GetItemFlow(Query<GetItemInput, ItemSummary> operation) {
        query =
                new QueryStep<GetItemInput, GetItemInput, ItemSummary, GetItemResult>(
                        PlaidSteps.newGetItemStep(
                                        "GetItem",
                                        GetItemInput.class,
                                        new StepAnnotations(
                                                "plaid",
                                                "Plaid",
                                                "Read the identity and products for the linked"
                                                        + " Item."),
                                        operation,
                                        new ConnectionRef("plaid", "plaid"),
                                        input -> input)
                                .branch("found", ReturnItemSummary.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPlaidGetItem";
    }

    @Override
    public StepList<GetItemInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:plaid group-label:"Plaid"
    // dex:explanation text:"Return the selected Plaid result."
    public static final class ReturnItemSummary implements Step<GetItemResult> {
        @Override
        public Class<GetItemResult> getInputType() {
            return GetItemResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetItemResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
