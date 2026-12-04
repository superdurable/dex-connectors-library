// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected email from Close. */
public final class GetEmailFlow implements Flow<GetEmailFlow.GetEmailRequest> {
    /** Read the selected email from Close. */
    public static final class GetEmailRequest {
        /** EmailID is the Close acti_ identifier. */
        public String emailId;
    }

    private final QueryStep<GetEmailRequest, GetEmailInput, EmailActivity, GetEmailResult> query;
    private final ReturnEmailActivity complete = new ReturnEmailActivity();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetEmailFlow(Query<GetEmailInput, EmailActivity> operation) {
        query =
                new QueryStep<GetEmailRequest, GetEmailInput, EmailActivity, GetEmailResult>(
                        CloseSteps.newGetEmailStep(
                                        "GetEmail",
                                        GetEmailRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected email from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetEmailInput(input.emailId))
                                .branch("found", ReturnEmailActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetEmail";
    }

    @Override
    public StepList<GetEmailRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnEmailActivity implements Step<GetEmailResult> {
        @Override
        public Class<GetEmailResult> getInputType() {
            return GetEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
