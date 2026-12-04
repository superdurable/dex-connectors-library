// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.cainiao.QueryWaybillTraceFlow.WaybillRequest;
import io.superdurable.dexconnectors.cainiao.WaybillSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read tracking events for the requested waybill. */
public final class QueryWaybillTraceFlow implements Flow<WaybillRequest> {
    /** Form input for this Cainiao Flow. */
    public static final class WaybillRequest {
        /** CarrierCode is the carrier cp_code, such as YTO. */
        public String carrierCode;

        /** WaybillCode is the Cainiao electronic waybill number. */
        public String waybillCode;

        /** Construct an empty request for Dex Web. */
        public WaybillRequest() {}

        /** Select a waybill for the query. */
        public WaybillRequest(String carrierCode, String waybillCode) {
            this.carrierCode = carrierCode;
            this.waybillCode = waybillCode;
        }
    }

    private final QueryStep<
                    WaybillRequest, QueryWaybillTraceInput, WaybillTrace, QueryWaybillTraceResult>
            query;
    private final ReturnWaybillTrace complete = new ReturnWaybillTrace();

    /** Bind the Cainiao query when the Worker registers this Flow. */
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
                                                "Cainiao tracking",
                                                "Read tracking events for the requested waybill."),
                                        operation,
                                        new ConnectionRef("cainiao", "cainiao"),
                                        input ->
                                                new QueryWaybillTraceInput(
                                                        input.carrierCode, input.waybillCode))
                                .branch("found", ReturnWaybillTrace.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCainiaoQueryWaybillTrace";
    }

    @Override
    public StepList<WaybillRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tracking group-label:"Cainiao tracking"
    // dex:explanation text:"Return the Cainiao result."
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
