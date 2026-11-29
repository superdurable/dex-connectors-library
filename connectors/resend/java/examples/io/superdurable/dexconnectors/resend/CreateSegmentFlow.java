// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateSegmentInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateSegmentResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.SegmentReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create segment in Resend. */
public final class CreateSegmentFlow implements Flow<CreateSegmentInput> {
    private final MutationStep<
                    CreateSegmentInput, CreateSegmentInput, SegmentReference, CreateSegmentResult>
            action;
    private final ReturnSegmentReference complete = new ReturnSegmentReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateSegmentFlow(Mutation<CreateSegmentInput, SegmentReference> operation) {
        action =
                new MutationStep<
                        CreateSegmentInput,
                        CreateSegmentInput,
                        SegmentReference,
                        CreateSegmentResult>(
                        ResourceCreationSteps.newCreateSegmentStep(
                                        "CreateSegment",
                                        CreateSegmentInput.class,
                                        new StepAnnotations(
                                                "create-segment",
                                                "Resend",
                                                "Create segment in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnSegmentReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateSegment";
    }

    @Override
    public StepList<CreateSegmentInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-segment group-label:"Resend"
    // dex:explanation text:"Return the SegmentReference result."
    public static final class ReturnSegmentReference implements Step<CreateSegmentResult> {
        @Override
        public Class<CreateSegmentResult> getInputType() {
            return CreateSegmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateSegmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
