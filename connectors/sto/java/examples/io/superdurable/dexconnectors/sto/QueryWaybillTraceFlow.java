// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sto.QueryWaybillTraceFlow.WaybillRequest;
import io.superdurable.dexconnectors.sto.WaybillSteps.*;

/** Read tracking events for the requested waybill. */
public final class QueryWaybillTraceFlow implements Flow<WaybillRequest> {
    /** Form input for this STO Flow. */
    public static final class WaybillRequest {
        /** WaybillNo is the STO waybill number. */
        public String waybillNo;

        /** Construct an empty request for Dex Web. */
        public WaybillRequest() {}

        /** Select a waybill for the query. */
        public WaybillRequest(String waybillNo) {
            this.waybillNo = waybillNo;
        }
    }

    private final QueryStep<
                    WaybillRequest, QueryWaybillTraceInput, WaybillTrace, QueryWaybillTraceResult>
            query;
    private final ReturnWaybillTrace complete = new ReturnWaybillTrace();

    /** Bind the STO query when the Worker registers this Flow. */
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
                                                "STO tracking",
                                                "Read tracking events for the requested waybill."),
                                        operation,
                                        new ConnectionRef("sto", "sto"),
                                        input -> new QueryWaybillTraceInput(input.waybillNo))
                                .branch("found", ReturnWaybillTrace.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSTOQueryWaybillTrace";
    }

    @Override
    public StepList<WaybillRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tracking group-label:"STO tracking"
    // dex:explanation text:"Return the STO result."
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
