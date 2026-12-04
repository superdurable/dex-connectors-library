// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get inbox thread from Resend. */
public final class GetInboxThreadFlow implements Flow<GetInboxThreadInput> {
    private final QueryStep<
                    GetInboxThreadInput,
                    GetInboxThreadInput,
                    InboxThreadReference,
                    GetInboxThreadResult>
            query;
    private final ReturnInboxThreadReference complete = new ReturnInboxThreadReference();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetInboxThreadFlow(Query<GetInboxThreadInput, InboxThreadReference> operation) {
        query =
                new QueryStep<
                        GetInboxThreadInput,
                        GetInboxThreadInput,
                        InboxThreadReference,
                        GetInboxThreadResult>(
                        ResendQueries.newGetInboxThreadStep(
                                        "GetInboxThread",
                                        GetInboxThreadInput.class,
                                        new StepAnnotations(
                                                "get-inbox-thread",
                                                "Resend inboxes",
                                                "Get inbox thread from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnInboxThreadReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetInboxThread";
    }

    @Override
    public StepList<GetInboxThreadInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-inbox-thread group-label:"Resend inboxes"
    // dex:explanation text:"Return the InboxThreadReference result."
    public static final class ReturnInboxThreadReference implements Step<GetInboxThreadResult> {
        @Override
        public Class<GetInboxThreadResult> getInputType() {
            return GetInboxThreadResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInboxThreadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
