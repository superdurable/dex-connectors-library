// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Cancel broadcast from Resend. */
public final class CancelBroadcastFlow implements Flow<CancelBroadcastInput> {
    private final MutationStep<
                    CancelBroadcastInput,
                    CancelBroadcastInput,
                    BroadcastReference,
                    CancelBroadcastResult>
            action;
    private final ReturnBroadcastReference complete = new ReturnBroadcastReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CancelBroadcastFlow(Mutation<CancelBroadcastInput, BroadcastReference> operation) {
        action =
                new MutationStep<
                        CancelBroadcastInput,
                        CancelBroadcastInput,
                        BroadcastReference,
                        CancelBroadcastResult>(
                        ResourceActionSteps.newCancelBroadcastStep(
                                        "CancelBroadcast",
                                        CancelBroadcastInput.class,
                                        new StepAnnotations(
                                                "cancel-broadcast",
                                                "Resend",
                                                "Cancel broadcast from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("cancelled", ReturnBroadcastReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCancelBroadcast";
    }

    @Override
    public StepList<CancelBroadcastInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:cancel-broadcast group-label:"Resend"
    // dex:explanation text:"Return the BroadcastReference result."
    public static final class ReturnBroadcastReference implements Step<CancelBroadcastResult> {
        @Override
        public Class<CancelBroadcastResult> getInputType() {
            return CancelBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, CancelBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
