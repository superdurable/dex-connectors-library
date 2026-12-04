// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.LimitedWriteSteps.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.sdk.*;

/** Duplicate broadcast in Resend. */
public final class DuplicateBroadcastFlow implements Flow<DuplicateBroadcastInput> {
    private final MutationStep<
                    DuplicateBroadcastInput,
                    DuplicateBroadcastInput,
                    BroadcastReference,
                    DuplicateBroadcastResult>
            action;
    private final ReturnBroadcastReference complete = new ReturnBroadcastReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public DuplicateBroadcastFlow(Mutation<DuplicateBroadcastInput, BroadcastReference> operation) {
        action =
                new MutationStep<
                        DuplicateBroadcastInput,
                        DuplicateBroadcastInput,
                        BroadcastReference,
                        DuplicateBroadcastResult>(
                        LimitedWriteSteps.newDuplicateBroadcastStep(
                                        "DuplicateBroadcast",
                                        DuplicateBroadcastInput.class,
                                        new StepAnnotations(
                                                "duplicate-broadcast",
                                                "Resend",
                                                "Duplicate broadcast in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("duplicated", ReturnBroadcastReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDuplicateBroadcast";
    }

    @Override
    public StepList<DuplicateBroadcastInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:duplicate-broadcast group-label:"Resend"
    // dex:explanation text:"Return the BroadcastReference result."
    public static final class ReturnBroadcastReference implements Step<DuplicateBroadcastResult> {
        @Override
        public Class<DuplicateBroadcastResult> getInputType() {
            return DuplicateBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, DuplicateBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
