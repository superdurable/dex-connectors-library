// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.easyapi.EasyAPISteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the shop metadata. */
public final class QueryShopFlow implements Flow<QueryShopInput> {
    private final QueryStep<QueryShopInput, QueryShopInput, ShopResult, QueryShopResult> query;
    private final ReturnShop complete = new ReturnShop();

    /** Bind the EasyAPI query when the Worker registers this Flow. */
    public QueryShopFlow(Query<QueryShopInput, ShopResult> operation) {
        query =
                new QueryStep<QueryShopInput, QueryShopInput, ShopResult, QueryShopResult>(
                        EasyAPISteps.newQueryShopStep(
                                        "QueryShop",
                                        QueryShopInput.class,
                                        new StepAnnotations(
                                                "shops", "Shops", "Read the shop metadata."),
                                        operation,
                                        new ConnectionRef("easyapi", "easyapi"),
                                        input -> input)
                                .branch("found", ReturnShop.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaEasyAPIQueryShop";
    }

    @Override
    public StepList<QueryShopInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:shops group-label:"Shops"
    // dex:explanation text:"Return the shop metadata."
    public static final class ReturnShop implements Step<QueryShopResult> {
        @Override
        public Class<QueryShopResult> getInputType() {
            return QueryShopResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryShopResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
