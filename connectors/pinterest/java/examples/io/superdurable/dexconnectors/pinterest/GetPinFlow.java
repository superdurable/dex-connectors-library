// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.GetPinFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.GetPinResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest getPin once using the named project connection. */
public final class GetPinFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Numeric Pin identity. */
        public String pinId;
    }

    private final QueryStep<Request, GetPinInput, Pin, GetPinResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetPinFlow(Query<GetPinInput, Pin> operation) {
        read =
                new QueryStep<Request, GetPinInput, Pin, GetPinResult>(
                        PinterestSteps.newGetPinStep(
                                        "GetPin",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest", "Pinterest", "Read Pinterest getPin."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input -> new GetPinInput(input.pinId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestGetPin";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pinterest group-label:"Pinterest"
    // dex:explanation text:"Return the Pinterest getPin result."
    public static final class ReturnResult implements Step<GetPinResult> {
        @Override
        public Class<GetPinResult> getInputType() {
            return GetPinResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetPinResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
