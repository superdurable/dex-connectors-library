// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update broadcast in Resend. */
public final class UpdateBroadcastFlow implements Flow<UpdateBroadcastInput> {
    private final MutationStep<
                    UpdateBroadcastInput,
                    UpdateBroadcastInput,
                    BroadcastReference,
                    UpdateBroadcastResult>
            action;
    private final ReturnBroadcastReference complete = new ReturnBroadcastReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateBroadcastFlow(Mutation<UpdateBroadcastInput, BroadcastReference> operation) {
        action =
                new MutationStep<
                        UpdateBroadcastInput,
                        UpdateBroadcastInput,
                        BroadcastReference,
                        UpdateBroadcastResult>(
                        ResourceUpdateSteps.newUpdateBroadcastStep(
                                        "UpdateBroadcast",
                                        UpdateBroadcastInput.class,
                                        new StepAnnotations(
                                                "update-broadcast",
                                                "Resend",
                                                "Update broadcast in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnBroadcastReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateBroadcast";
    }

    @Override
    public StepList<UpdateBroadcastInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-broadcast group-label:"Resend"
    // dex:explanation text:"Return the BroadcastReference result."
    public static final class ReturnBroadcastReference implements Step<UpdateBroadcastResult> {
        @Override
        public Class<UpdateBroadcastResult> getInputType() {
            return UpdateBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
