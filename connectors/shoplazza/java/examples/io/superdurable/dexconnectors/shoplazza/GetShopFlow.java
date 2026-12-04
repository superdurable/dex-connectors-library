// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.shoplazza.ShoplazzaSteps.*;

/** Read the connected store’s identity and billing currency. */
public final class GetShopFlow implements Flow<GetShopInput> {
    private final QueryStep<GetShopInput, GetShopInput, GetShopOutput, GetShopResult> query;
    private final ReturnGetShopOutput complete = new ReturnGetShopOutput();

    /** Bind the Shoplazza query when the Worker registers this Flow. */
    public GetShopFlow(Query<GetShopInput, GetShopOutput> operation) {
        query =
                new QueryStep<GetShopInput, GetShopInput, GetShopOutput, GetShopResult>(
                        ShoplazzaSteps.newGetShopStep(
                                        "GetShop",
                                        GetShopInput.class,
                                        new StepAnnotations(
                                                "shoplazza",
                                                "Shoplazza",
                                                "Read the connected store’s identity and billing"
                                                    + " currency."),
                                        operation,
                                        new ConnectionRef("shoplazza", "shoplazza"),
                                        input -> input)
                                .branch("found", ReturnGetShopOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaShoplazzaGetShop";
    }

    @Override
    public StepList<GetShopInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:shoplazza group-label:"Shoplazza"
    // dex:explanation text:"Return the getShop result."
    public static final class ReturnGetShopOutput implements Step<GetShopResult> {
        @Override
        public Class<GetShopResult> getInputType() {
            return GetShopResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetShopResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
