// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateEventInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateEventResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.EventReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create event in Resend. */
public final class CreateEventFlow implements Flow<CreateEventInput> {
    private final MutationStep<
                    CreateEventInput, CreateEventInput, EventReference, CreateEventResult>
            action;
    private final ReturnEventReference complete = new ReturnEventReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateEventFlow(Mutation<CreateEventInput, EventReference> operation) {
        action =
                new MutationStep<
                        CreateEventInput, CreateEventInput, EventReference, CreateEventResult>(
                        ResourceCreationSteps.newCreateEventStep(
                                        "CreateEvent",
                                        CreateEventInput.class,
                                        new StepAnnotations(
                                                "create-event",
                                                "Resend",
                                                "Create event in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnEventReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateEvent";
    }

    @Override
    public StepList<CreateEventInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-event group-label:"Resend"
    // dex:explanation text:"Return the EventReference result."
    public static final class ReturnEventReference implements Step<CreateEventResult> {
        @Override
        public Class<CreateEventResult> getInputType() {
            return CreateEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
