// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update event in Resend. */
public final class UpdateEventFlow implements Flow<UpdateEventInput> {
    private final MutationStep<
                    UpdateEventInput, UpdateEventInput, EventReference, UpdateEventResult>
            action;
    private final ReturnEventReference complete = new ReturnEventReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateEventFlow(Mutation<UpdateEventInput, EventReference> operation) {
        action =
                new MutationStep<
                        UpdateEventInput, UpdateEventInput, EventReference, UpdateEventResult>(
                        ResourceUpdateSteps.newUpdateEventStep(
                                        "UpdateEvent",
                                        UpdateEventInput.class,
                                        new StepAnnotations(
                                                "update-event",
                                                "Resend",
                                                "Update event in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnEventReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateEvent";
    }

    @Override
    public StepList<UpdateEventInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-event group-label:"Resend"
    // dex:explanation text:"Return the EventReference result."
    public static final class ReturnEventReference implements Step<UpdateEventResult> {
        @Override
        public Class<UpdateEventResult> getInputType() {
            return UpdateEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
