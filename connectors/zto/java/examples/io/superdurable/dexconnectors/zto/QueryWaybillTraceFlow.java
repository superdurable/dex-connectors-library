// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.zto.QueryWaybillTraceFlow.WaybillRequest;
import io.superdurable.dexconnectors.zto.WaybillSteps.*;

/** Read tracking events for the requested waybill. */
public final class QueryWaybillTraceFlow implements Flow<WaybillRequest> {
    /** Form input for this ZTO Flow. */
    public static final class WaybillRequest {
        /** BillCode is the ZTO waybill number. */
        public String billCode;

        /** Construct an empty request for Dex Web. */
        public WaybillRequest() {}

        /** Select a waybill for the query. */
        public WaybillRequest(String billCode) {
            this.billCode = billCode;
        }
    }

    private final QueryStep<
                    WaybillRequest, QueryWaybillTraceInput, WaybillTrace, QueryWaybillTraceResult>
            query;
    private final ReturnWaybillTrace complete = new ReturnWaybillTrace();

    /** Bind the ZTO query when the Worker registers this Flow. */
    public QueryWaybillTraceFlow(Query<QueryWaybillTraceInput, WaybillTrace> operation) {
        query =
                new QueryStep<
                        WaybillRequest,
                        QueryWaybillTraceInput,
                        WaybillTrace,
                        QueryWaybillTraceResult>(
                        WaybillSteps.newQueryWaybillTraceStep(
                                        "QueryWaybillTrace",
                                        WaybillRequest.class,
                                        new StepAnnotations(
                                                "tracking",
                                                "ZTO tracking",
                                                "Read tracking events for the requested waybill."),
                                        operation,
                                        new ConnectionRef("zto", "zto"),
                                        input -> new QueryWaybillTraceInput(input.billCode))
                                .branch("found", ReturnWaybillTrace.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaZTOQueryWaybillTrace";
    }

    @Override
    public StepList<WaybillRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tracking group-label:"ZTO tracking"
    // dex:explanation text:"Return the ZTO result."
    public static final class ReturnWaybillTrace implements Step<QueryWaybillTraceResult> {
        @Override
        public Class<QueryWaybillTraceResult> getInputType() {
            return QueryWaybillTraceResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryWaybillTraceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
