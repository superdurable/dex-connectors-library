// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.feihan;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.feihan.FeihanSteps.*;
import io.superdurable.dexconnectors.feihan.QueryRechargeOrderFlow.QueryRechargeOrderRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read the current status of a Feihan recharge order. */
public final class QueryRechargeOrderFlow implements Flow<QueryRechargeOrderRequest> {
    /** Form input for this Feihan Flow. */
    public static final class QueryRechargeOrderRequest {
        /** Merchant order identifier. */
        public String merchantOrderId;

        /** Construct an empty form for Dex Web. */
        public QueryRechargeOrderRequest() {}

        /** Select the order to inspect. */
        public QueryRechargeOrderRequest(String merchantOrderId) {
            this.merchantOrderId = merchantOrderId;
        }
    }

    private final QueryStep<
                    QueryRechargeOrderRequest,
                    QueryRechargeOrderInput,
                    RechargeOrderResult,
                    QueryRechargeOrderResult>
            query;
    private final ReturnRechargeOrderResult complete = new ReturnRechargeOrderResult();

    /** Bind the Feihan query when the Worker registers this Flow. */
    public QueryRechargeOrderFlow(Query<QueryRechargeOrderInput, RechargeOrderResult> operation) {
        query =
                new QueryStep<
                        QueryRechargeOrderRequest,
                        QueryRechargeOrderInput,
                        RechargeOrderResult,
                        QueryRechargeOrderResult>(
                        FeihanSteps.newQueryRechargeOrderStep(
                                        "QueryRechargeOrder",
                                        QueryRechargeOrderRequest.class,
                                        new StepAnnotations(
                                                "feihan",
                                                "Feihan",
                                                "Read the selected order status."),
                                        operation,
                                        new ConnectionRef("feihan", "feihan"),
                                        input -> new QueryRechargeOrderInput(input.merchantOrderId))
                                .branch("found", ReturnRechargeOrderResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFeihanQueryRechargeOrder";
    }

    @Override
    public StepList<QueryRechargeOrderRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:feihan group-label:"Feihan"
    // dex:explanation text:"Return the Feihan result."
    public static final class ReturnRechargeOrderResult implements Step<QueryRechargeOrderResult> {
        @Override
        public Class<QueryRechargeOrderResult> getInputType() {
            return QueryRechargeOrderResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryRechargeOrderResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
