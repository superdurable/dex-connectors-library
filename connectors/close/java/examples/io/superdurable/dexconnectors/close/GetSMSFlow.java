// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected sms from Close. */
public final class GetSMSFlow implements Flow<GetSMSFlow.GetSMSRequest> {
    /** Read the selected sms from Close. */
    public static final class GetSMSRequest {
        /** SMSID is the Close acti_ identifier. */
        public String smsId;
    }

    private final QueryStep<GetSMSRequest, GetSMSInput, SMSActivity, GetSMSResult> query;
    private final ReturnSMSActivity complete = new ReturnSMSActivity();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetSMSFlow(Query<GetSMSInput, SMSActivity> operation) {
        query =
                new QueryStep<GetSMSRequest, GetSMSInput, SMSActivity, GetSMSResult>(
                        CloseSteps.newGetSMSStep(
                                        "GetSMS",
                                        GetSMSRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected sms from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetSMSInput(input.smsId))
                                .branch("found", ReturnSMSActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetSMS";
    }

    @Override
    public StepList<GetSMSRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnSMSActivity implements Step<GetSMSResult> {
        @Override
        public Class<GetSMSResult> getInputType() {
            return GetSMSResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSMSResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
