// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.meituan.OrderStatusSteps.*;
import io.superdurable.dexconnectors.meituan.QueryOrderStatusFlow.QueryOrderStatusRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read the current status of a Meituan delivery order. */
public final class QueryOrderStatusFlow implements Flow<QueryOrderStatusRequest> {
    /** Form input for this Meituan Flow. */
    public static final class QueryOrderStatusRequest {
        /** Delivery activity ID. */
        public long deliveryId;

        /** Meituan's order identifier. */
        public String meituanOrderId;

        /** Construct a selection for Dex Web. */
        public QueryOrderStatusRequest() {}

        /** Select one delivery order. */
        public QueryOrderStatusRequest(long deliveryId, String meituanOrderId) {
            this.deliveryId = deliveryId;
            this.meituanOrderId = meituanOrderId;
        }
    }

    private final QueryStep<
                    QueryOrderStatusRequest,
                    QueryOrderStatusInput,
                    OrderStatusResult,
                    QueryOrderStatusResult>
            query;
    private final ReturnOrderStatusResult complete = new ReturnOrderStatusResult();

    /** Bind the Meituan query when the Worker registers this Flow. */
    public QueryOrderStatusFlow(Query<QueryOrderStatusInput, OrderStatusResult> operation) {
        query =
                new QueryStep<
                        QueryOrderStatusRequest,
                        QueryOrderStatusInput,
                        OrderStatusResult,
                        QueryOrderStatusResult>(
                        OrderStatusSteps.newQueryOrderStatusStep(
                                        "QueryOrderStatus",
                                        QueryOrderStatusRequest.class,
                                        new StepAnnotations(
                                                "meituan",
                                                "Meituan",
                                                "Read the selected order status."),
                                        operation,
                                        new ConnectionRef("meituan", "meituan"),
                                        input ->
                                                new QueryOrderStatusInput(
                                                        input.deliveryId, input.meituanOrderId))
                                .branch("found", ReturnOrderStatusResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMeituanQueryOrderStatus";
    }

    @Override
    public StepList<QueryOrderStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:meituan group-label:"Meituan"
    // dex:explanation text:"Return the Meituan result."
    public static final class ReturnOrderStatusResult implements Step<QueryOrderStatusResult> {
        @Override
        public Class<QueryOrderStatusResult> getInputType() {
            return QueryOrderStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryOrderStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
