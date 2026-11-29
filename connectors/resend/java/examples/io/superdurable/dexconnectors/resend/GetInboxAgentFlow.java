// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get inbox agent from Resend. */
public final class GetInboxAgentFlow implements Flow<GetInboxAgentInput> {
    private final QueryStep<
                    GetInboxAgentInput, GetInboxAgentInput, InboxAgentSettings, GetInboxAgentResult>
            query;
    private final ReturnInboxAgentSettings complete = new ReturnInboxAgentSettings();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetInboxAgentFlow(Query<GetInboxAgentInput, InboxAgentSettings> operation) {
        query =
                new QueryStep<
                        GetInboxAgentInput,
                        GetInboxAgentInput,
                        InboxAgentSettings,
                        GetInboxAgentResult>(
                        ResendQueries.newGetInboxAgentStep(
                                        "GetInboxAgent",
                                        GetInboxAgentInput.class,
                                        new StepAnnotations(
                                                "get-inbox-agent",
                                                "Resend inboxes",
                                                "Get inbox agent from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnInboxAgentSettings.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetInboxAgent";
    }

    @Override
    public StepList<GetInboxAgentInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-inbox-agent group-label:"Resend inboxes"
    // dex:explanation text:"Return the InboxAgentSettings result."
    public static final class ReturnInboxAgentSettings implements Step<GetInboxAgentResult> {
        @Override
        public Class<GetInboxAgentResult> getInputType() {
            return GetInboxAgentResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInboxAgentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
