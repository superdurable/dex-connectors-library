// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update inbox label in Resend. */
public final class UpdateInboxLabelFlow implements Flow<UpdateInboxLabelInput> {
    private final MutationStep<
                    UpdateInboxLabelInput,
                    UpdateInboxLabelInput,
                    InboxLabelReference,
                    UpdateInboxLabelResult>
            action;
    private final ReturnInboxLabelReference complete = new ReturnInboxLabelReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateInboxLabelFlow(Mutation<UpdateInboxLabelInput, InboxLabelReference> operation) {
        action =
                new MutationStep<
                        UpdateInboxLabelInput,
                        UpdateInboxLabelInput,
                        InboxLabelReference,
                        UpdateInboxLabelResult>(
                        ResourceUpdateSteps.newUpdateInboxLabelStep(
                                        "UpdateInboxLabel",
                                        UpdateInboxLabelInput.class,
                                        new StepAnnotations(
                                                "update-inbox-label",
                                                "Resend",
                                                "Update inbox label in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxLabelReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateInboxLabel";
    }

    @Override
    public StepList<UpdateInboxLabelInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-inbox-label group-label:"Resend"
    // dex:explanation text:"Return the InboxLabelReference result."
    public static final class ReturnInboxLabelReference implements Step<UpdateInboxLabelResult> {
        @Override
        public Class<UpdateInboxLabelResult> getInputType() {
            return UpdateInboxLabelResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateInboxLabelResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
