// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateBroadcastInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateBroadcastResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create broadcast in Resend. */
public final class CreateBroadcastFlow implements Flow<CreateBroadcastInput> {
    private final MutationStep<
                    CreateBroadcastInput,
                    CreateBroadcastInput,
                    BroadcastReference,
                    CreateBroadcastResult>
            action;
    private final ReturnBroadcastReference complete = new ReturnBroadcastReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateBroadcastFlow(Mutation<CreateBroadcastInput, BroadcastReference> operation) {
        action =
                new MutationStep<
                        CreateBroadcastInput,
                        CreateBroadcastInput,
                        BroadcastReference,
                        CreateBroadcastResult>(
                        ResourceCreationSteps.newCreateBroadcastStep(
                                        "CreateBroadcast",
                                        CreateBroadcastInput.class,
                                        new StepAnnotations(
                                                "create-broadcast",
                                                "Resend",
                                                "Create broadcast in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnBroadcastReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateBroadcast";
    }

    @Override
    public StepList<CreateBroadcastInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-broadcast group-label:"Resend"
    // dex:explanation text:"Return the BroadcastReference result."
    public static final class ReturnBroadcastReference implements Step<CreateBroadcastResult> {
        @Override
        public Class<CreateBroadcastResult> getInputType() {
            return CreateBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
