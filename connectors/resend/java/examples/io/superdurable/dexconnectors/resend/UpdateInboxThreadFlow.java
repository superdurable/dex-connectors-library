// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxesModels.InboxThreadReference;
import io.superdurable.dexconnectors.resend.ThreadModels.*;
import io.superdurable.dexconnectors.resend.ThreadSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update inbox thread in Resend. */
public final class UpdateInboxThreadFlow implements Flow<UpdateInboxThreadInput> {
    private final MutationStep<
                    UpdateInboxThreadInput,
                    UpdateInboxThreadInput,
                    InboxThreadReference,
                    UpdateInboxThreadResult>
            action;
    private final ReturnInboxThreadReference complete = new ReturnInboxThreadReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateInboxThreadFlow(Mutation<UpdateInboxThreadInput, InboxThreadReference> operation) {
        action =
                new MutationStep<
                        UpdateInboxThreadInput,
                        UpdateInboxThreadInput,
                        InboxThreadReference,
                        UpdateInboxThreadResult>(
                        ThreadSteps.newUpdateInboxThreadStep(
                                        "UpdateInboxThread",
                                        UpdateInboxThreadInput.class,
                                        new StepAnnotations(
                                                "update-inbox-thread",
                                                "Resend",
                                                "Update inbox thread in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxThreadReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateInboxThread";
    }

    @Override
    public StepList<UpdateInboxThreadInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-inbox-thread group-label:"Resend"
    // dex:explanation text:"Return the InboxThreadReference result."
    public static final class ReturnInboxThreadReference implements Step<UpdateInboxThreadResult> {
        @Override
        public Class<UpdateInboxThreadResult> getInputType() {
            return UpdateInboxThreadResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateInboxThreadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
