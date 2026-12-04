// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update segment in Resend. */
public final class UpdateSegmentFlow implements Flow<UpdateSegmentInput> {
    private final MutationStep<
                    UpdateSegmentInput, UpdateSegmentInput, SegmentReference, UpdateSegmentResult>
            action;
    private final ReturnSegmentReference complete = new ReturnSegmentReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateSegmentFlow(Mutation<UpdateSegmentInput, SegmentReference> operation) {
        action =
                new MutationStep<
                        UpdateSegmentInput,
                        UpdateSegmentInput,
                        SegmentReference,
                        UpdateSegmentResult>(
                        ResourceUpdateSteps.newUpdateSegmentStep(
                                        "UpdateSegment",
                                        UpdateSegmentInput.class,
                                        new StepAnnotations(
                                                "update-segment",
                                                "Resend",
                                                "Update segment in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnSegmentReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateSegment";
    }

    @Override
    public StepList<UpdateSegmentInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-segment group-label:"Resend"
    // dex:explanation text:"Return the SegmentReference result."
    public static final class ReturnSegmentReference implements Step<UpdateSegmentResult> {
        @Override
        public Class<UpdateSegmentResult> getInputType() {
            return UpdateSegmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateSegmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
