// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get received email from Resend. */
public final class GetReceivedEmailFlow implements Flow<GetReceivedEmailInput> {
    private final QueryStep<
                    GetReceivedEmailInput,
                    GetReceivedEmailInput,
                    ReceivedEmail,
                    GetReceivedEmailResult>
            query;
    private final ReturnReceivedEmail complete = new ReturnReceivedEmail();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetReceivedEmailFlow(Query<GetReceivedEmailInput, ReceivedEmail> operation) {
        query =
                new QueryStep<
                        GetReceivedEmailInput,
                        GetReceivedEmailInput,
                        ReceivedEmail,
                        GetReceivedEmailResult>(
                        ResendQueries.newGetReceivedEmailStep(
                                        "GetReceivedEmail",
                                        GetReceivedEmailInput.class,
                                        new StepAnnotations(
                                                "get-received-email",
                                                "Resend email",
                                                "Get received email from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnReceivedEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetReceivedEmail";
    }

    @Override
    public StepList<GetReceivedEmailInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-received-email group-label:"Resend email"
    // dex:explanation text:"Return the ReceivedEmail result."
    public static final class ReturnReceivedEmail implements Step<GetReceivedEmailResult> {
        @Override
        public Class<GetReceivedEmailResult> getInputType() {
            return GetReceivedEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetReceivedEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
