// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingpp;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pingpp.ChargeStatusSteps.*;
import io.superdurable.dexconnectors.pingpp.GetChargeStatusFlow.ChargeStatusRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read the payment status of a single charge. */
public final class GetChargeStatusFlow implements Flow<ChargeStatusRequest> {
    /** Form input for this PingPP Flow. */
    public static final class ChargeStatusRequest {
        /** Charge identifier beginning with ch_. */
        public String chargeId;

        /** Create a request for Dex Web. */
        public ChargeStatusRequest() {}

        /** Select the charge status to read. */
        public ChargeStatusRequest(String chargeId) {
            this.chargeId = chargeId;
        }
    }

    private final QueryStep<
                    ChargeStatusRequest,
                    GetChargeStatusInput,
                    GetChargeStatusOutput,
                    GetChargeStatusResult>
            query;
    private final ReturnGetChargeStatusOutput complete = new ReturnGetChargeStatusOutput();

    /** Bind the PingPP query when the Worker registers this Flow. */
    public GetChargeStatusFlow(Query<GetChargeStatusInput, GetChargeStatusOutput> operation) {
        query =
                new QueryStep<
                        ChargeStatusRequest,
                        GetChargeStatusInput,
                        GetChargeStatusOutput,
                        GetChargeStatusResult>(
                        ChargeStatusSteps.newGetChargeStatusStep(
                                        "GetChargeStatus",
                                        ChargeStatusRequest.class,
                                        new StepAnnotations(
                                                "charges",
                                                "PingPP charge status",
                                                "Read the payment status of a single charge."),
                                        operation,
                                        new ConnectionRef("pingpp", "pingpp"),
                                        input -> new GetChargeStatusInput(input.chargeId))
                                .branch("fetched", ReturnGetChargeStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPingPPGetChargeStatus";
    }

    @Override
    public StepList<ChargeStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:charges group-label:"PingPP charge status"
    // dex:explanation text:"Return the PingPP result."
    public static final class ReturnGetChargeStatusOutput implements Step<GetChargeStatusResult> {
        @Override
        public Class<GetChargeStatusResult> getInputType() {
            return GetChargeStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetChargeStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
