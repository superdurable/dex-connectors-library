// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.jdlogistics.QueryWaybillTraceFlow.WaybillRequest;
import io.superdurable.dexconnectors.jdlogistics.WaybillSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read tracking events for the requested waybill. */
public final class QueryWaybillTraceFlow implements Flow<WaybillRequest> {
    /** Form input for this JDLogistics Flow. */
    public static final class WaybillRequest {
        /** WaybillNo is the authorized JD Logistics waybill number. */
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

    /** Bind the JDLogistics query when the Worker registers this Flow. */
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
                                                "JDLogistics tracking",
                                                "Read tracking events for the requested waybill."),
                                        operation,
                                        new ConnectionRef("jdlogistics", "jdlogistics"),
                                        input -> new QueryWaybillTraceInput(input.waybillNo))
                                .branch("found", ReturnWaybillTrace.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaJDLogisticsQueryWaybillTrace";
    }

    @Override
    public StepList<WaybillRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tracking group-label:"JDLogistics tracking"
    // dex:explanation text:"Return the JDLogistics result."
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
