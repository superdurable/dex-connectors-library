// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected call from Close. */
public final class GetCallFlow implements Flow<GetCallFlow.GetCallRequest> {
    /** Read the selected call from Close. */
    public static final class GetCallRequest {
        /** CallID is the Close acti_ identifier. */
        public String callId;
    }

    private final QueryStep<GetCallRequest, GetCallInput, CallActivity, GetCallResult> query;
    private final ReturnCallActivity complete = new ReturnCallActivity();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetCallFlow(Query<GetCallInput, CallActivity> operation) {
        query =
                new QueryStep<GetCallRequest, GetCallInput, CallActivity, GetCallResult>(
                        CloseSteps.newGetCallStep(
                                        "GetCall",
                                        GetCallRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected call from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetCallInput(input.callId))
                                .branch("found", ReturnCallActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetCall";
    }

    @Override
    public StepList<GetCallRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnCallActivity implements Step<GetCallResult> {
        @Override
        public Class<GetCallResult> getInputType() {
            return GetCallResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCallResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
