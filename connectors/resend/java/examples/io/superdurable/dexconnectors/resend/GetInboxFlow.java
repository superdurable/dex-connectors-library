// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get inbox from Resend. */
public final class GetInboxFlow implements Flow<GetInboxInput> {
    private final QueryStep<GetInboxInput, GetInboxInput, Inbox, GetInboxResult> query;
    private final ReturnInbox complete = new ReturnInbox();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetInboxFlow(Query<GetInboxInput, Inbox> operation) {
        query =
                new QueryStep<GetInboxInput, GetInboxInput, Inbox, GetInboxResult>(
                        ResendQueries.newGetInboxStep(
                                        "GetInbox",
                                        GetInboxInput.class,
                                        new StepAnnotations(
                                                "get-inbox",
                                                "Resend inboxes",
                                                "Get inbox from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnInbox.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetInbox";
    }

    @Override
    public StepList<GetInboxInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-inbox group-label:"Resend inboxes"
    // dex:explanation text:"Return the Inbox result."
    public static final class ReturnInbox implements Step<GetInboxResult> {
        @Override
        public Class<GetInboxResult> getInputType() {
            return GetInboxResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInboxResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
