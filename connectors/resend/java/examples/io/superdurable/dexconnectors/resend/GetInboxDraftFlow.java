// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get inbox draft from Resend. */
public final class GetInboxDraftFlow implements Flow<GetInboxDraftInput> {
    private final QueryStep<GetInboxDraftInput, GetInboxDraftInput, InboxDraft, GetInboxDraftResult>
            query;
    private final ReturnInboxDraft complete = new ReturnInboxDraft();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetInboxDraftFlow(Query<GetInboxDraftInput, InboxDraft> operation) {
        query =
                new QueryStep<
                        GetInboxDraftInput, GetInboxDraftInput, InboxDraft, GetInboxDraftResult>(
                        ResendQueries.newGetInboxDraftStep(
                                        "GetInboxDraft",
                                        GetInboxDraftInput.class,
                                        new StepAnnotations(
                                                "get-inbox-draft",
                                                "Resend inbox messages",
                                                "Get inbox draft from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnInboxDraft.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetInboxDraft";
    }

    @Override
    public StepList<GetInboxDraftInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-inbox-draft group-label:"Resend inbox messages"
    // dex:explanation text:"Return the InboxDraft result."
    public static final class ReturnInboxDraft implements Step<GetInboxDraftResult> {
        @Override
        public Class<GetInboxDraftResult> getInputType() {
            return GetInboxDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInboxDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
