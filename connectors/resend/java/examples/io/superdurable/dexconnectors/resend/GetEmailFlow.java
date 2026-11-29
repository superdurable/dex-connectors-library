// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one email from Resend. */
public final class GetEmailFlow implements Flow<GetEmailInput> {
    private final QueryStep<GetEmailInput, GetEmailInput, Email, GetEmailResult> query;
    private final ReturnEmail complete = new ReturnEmail();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetEmailFlow(Query<GetEmailInput, Email> operation) {
        query =
                new QueryStep<GetEmailInput, GetEmailInput, Email, GetEmailResult>(
                        ResendQueries.newGetEmailStep(
                                        "GetEmail",
                                        GetEmailInput.class,
                                        new StepAnnotations(
                                                "get-email",
                                                "Resend emails",
                                                "Read one email from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetEmail";
    }

    @Override
    public StepList<GetEmailInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-email group-label:"Resend emails"
    // dex:explanation text:"Return the Email result."
    public static final class ReturnEmail implements Step<GetEmailResult> {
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
