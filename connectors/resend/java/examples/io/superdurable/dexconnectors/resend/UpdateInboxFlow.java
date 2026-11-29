// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update inbox in Resend. */
public final class UpdateInboxFlow implements Flow<UpdateInboxInput> {
    private final MutationStep<
                    UpdateInboxInput, UpdateInboxInput, InboxReference, UpdateInboxResult>
            action;
    private final ReturnInboxReference complete = new ReturnInboxReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateInboxFlow(Mutation<UpdateInboxInput, InboxReference> operation) {
        action =
                new MutationStep<
                        UpdateInboxInput, UpdateInboxInput, InboxReference, UpdateInboxResult>(
                        ResourceUpdateSteps.newUpdateInboxStep(
                                        "UpdateInbox",
                                        UpdateInboxInput.class,
                                        new StepAnnotations(
                                                "update-inbox",
                                                "Resend",
                                                "Update inbox in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateInbox";
    }

    @Override
    public StepList<UpdateInboxInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-inbox group-label:"Resend"
    // dex:explanation text:"Return the InboxReference result."
    public static final class ReturnInboxReference implements Step<UpdateInboxResult> {
        @Override
        public Class<UpdateInboxResult> getInputType() {
            return UpdateInboxResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateInboxResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
