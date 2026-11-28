// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kuaidibird.QueryTrackingFlow.WaybillRequest;
import io.superdurable.dexconnectors.kuaidibird.TrackingSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read tracking events for the requested waybill. */
public final class QueryTrackingFlow implements Flow<WaybillRequest> {
    /** Form input for this KuaidiBird Flow. */
    public static final class WaybillRequest {
        /** CarrierCode is the uppercase code from KuaidiBird's official carrier table. */
        public String carrierCode;

        /** TrackingNumber is the carrier waybill number, at most 30 characters. */
        public String trackingNumber;

        /** Construct an empty request for Dex Web. */
        public WaybillRequest() {}

        /** Select a waybill for the query. */
        public WaybillRequest(String carrierCode, String trackingNumber) {
            this.carrierCode = carrierCode;
            this.trackingNumber = trackingNumber;
        }
    }

    private final QueryStep<
                    WaybillRequest, QueryTrackingInput, QueryTrackingOutput, QueryTrackingResult>
            query;
    private final ReturnQueryTrackingOutput complete = new ReturnQueryTrackingOutput();

    /** Bind the KuaidiBird query when the Worker registers this Flow. */
    public QueryTrackingFlow(Query<QueryTrackingInput, QueryTrackingOutput> operation) {
        query =
                new QueryStep<
                        WaybillRequest,
                        QueryTrackingInput,
                        QueryTrackingOutput,
                        QueryTrackingResult>(
                        TrackingSteps.newQueryTrackingStep(
                                        "QueryTracking",
                                        WaybillRequest.class,
                                        new StepAnnotations(
                                                "tracking",
                                                "KuaidiBird tracking",
                                                "Read tracking events for the requested waybill."),
                                        operation,
                                        new ConnectionRef("kuaidibird", "kuaidibird"),
                                        input ->
                                                new QueryTrackingInput(
                                                        input.carrierCode, input.trackingNumber))
                                .branch("retrieved", ReturnQueryTrackingOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKuaidiBirdQueryTracking";
    }

    @Override
    public StepList<WaybillRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tracking group-label:"KuaidiBird tracking"
    // dex:explanation text:"Return the KuaidiBird result."
    public static final class ReturnQueryTrackingOutput implements Step<QueryTrackingResult> {
        @Override
        public Class<QueryTrackingResult> getInputType() {
            return QueryTrackingResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryTrackingResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
