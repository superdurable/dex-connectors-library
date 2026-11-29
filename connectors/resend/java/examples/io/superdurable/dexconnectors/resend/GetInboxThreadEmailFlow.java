// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get inbox thread email from Resend. */
public final class GetInboxThreadEmailFlow implements Flow<GetInboxThreadEmailInput> {
    private final QueryStep<
                    GetInboxThreadEmailInput,
                    GetInboxThreadEmailInput,
                    InboxThreadEmail,
                    GetInboxThreadEmailResult>
            query;
    private final ReturnInboxThreadEmail complete = new ReturnInboxThreadEmail();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetInboxThreadEmailFlow(Query<GetInboxThreadEmailInput, InboxThreadEmail> operation) {
        query =
                new QueryStep<
                        GetInboxThreadEmailInput,
                        GetInboxThreadEmailInput,
                        InboxThreadEmail,
                        GetInboxThreadEmailResult>(
                        ResendQueries.newGetInboxThreadEmailStep(
                                        "GetInboxThreadEmail",
                                        GetInboxThreadEmailInput.class,
                                        new StepAnnotations(
                                                "get-inbox-thread-email",
                                                "Resend inbox messages",
                                                "Get inbox thread email from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnInboxThreadEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetInboxThreadEmail";
    }

    @Override
    public StepList<GetInboxThreadEmailInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-inbox-thread-email group-label:"Resend inbox messages"
    // dex:explanation text:"Return the InboxThreadEmail result."
    public static final class ReturnInboxThreadEmail implements Step<GetInboxThreadEmailResult> {
        @Override
        public Class<GetInboxThreadEmailResult> getInputType() {
            return GetInboxThreadEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInboxThreadEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
