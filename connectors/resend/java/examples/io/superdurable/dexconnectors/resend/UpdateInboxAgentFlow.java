// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update inbox agent in Resend. */
public final class UpdateInboxAgentFlow implements Flow<UpdateInboxAgentInput> {
    private final MutationStep<
                    UpdateInboxAgentInput,
                    UpdateInboxAgentInput,
                    InboxAgentReference,
                    UpdateInboxAgentResult>
            action;
    private final ReturnInboxAgentReference complete = new ReturnInboxAgentReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateInboxAgentFlow(Mutation<UpdateInboxAgentInput, InboxAgentReference> operation) {
        action =
                new MutationStep<
                        UpdateInboxAgentInput,
                        UpdateInboxAgentInput,
                        InboxAgentReference,
                        UpdateInboxAgentResult>(
                        ResourceUpdateSteps.newUpdateInboxAgentStep(
                                        "UpdateInboxAgent",
                                        UpdateInboxAgentInput.class,
                                        new StepAnnotations(
                                                "update-inbox-agent",
                                                "Resend",
                                                "Update inbox agent in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxAgentReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateInboxAgent";
    }

    @Override
    public StepList<UpdateInboxAgentInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-inbox-agent group-label:"Resend"
    // dex:explanation text:"Return the InboxAgentReference result."
    public static final class ReturnInboxAgentReference implements Step<UpdateInboxAgentResult> {
        @Override
        public Class<UpdateInboxAgentResult> getInputType() {
            return UpdateInboxAgentResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateInboxAgentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
