// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kuaidi100.QueryTrackingFlow.WaybillRequest;
import io.superdurable.dexconnectors.kuaidi100.TrackingSteps.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.Optional;

/** Read tracking events for the requested waybill. */
public final class QueryTrackingFlow implements Flow<WaybillRequest> {
    /** Form input for this Kuaidi100 Flow. */
    public static final class WaybillRequest {
        /** CarrierCode is the lowercase code from Kuaidi100's official carrier-code table. */
        public String carrierCode;

        /** TrackingNumber is the 6–32 character carrier waybill number. */
        public String trackingNumber;

        /**
         * Phone is the sender or recipient phone for carriers such as SF Express and ZTO; it is
         * never returned.
         */
        private final Optional<String> phone;

        /** Select a waybill and, for carriers requiring it, a verification phone. */
        public WaybillRequest(
                @JsonProperty("carrierCode") String carrierCode,
                @JsonProperty("trackingNumber") String trackingNumber,
                @JsonProperty("phone") String phone) {
            this.carrierCode = carrierCode;
            this.trackingNumber = trackingNumber;
            this.phone = Optional.ofNullable(phone);
        }

        /** Return the verification value when supplied. */
        public String getPhone() {
            return phone.orElse("");
        }
    }

    private final QueryStep<
                    WaybillRequest, QueryTrackingInput, QueryTrackingOutput, QueryTrackingResult>
            query;
    private final ReturnQueryTrackingOutput complete = new ReturnQueryTrackingOutput();

    /** Bind the Kuaidi100 query when the Worker registers this Flow. */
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
                                                "Kuaidi100 tracking",
                                                "Read tracking events for the requested waybill."),
                                        operation,
                                        new ConnectionRef("kuaidi100", "kuaidi100"),
                                        input ->
                                                new QueryTrackingInput(
                                                        input.carrierCode,
                                                        input.trackingNumber,
                                                        input.getPhone()))
                                .branch("retrieved", ReturnQueryTrackingOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKuaidi100QueryTracking";
    }

    @Override
    public StepList<WaybillRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tracking group-label:"Kuaidi100 tracking"
    // dex:explanation text:"Return the Kuaidi100 result."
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
