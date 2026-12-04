// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete segment from Resend. */
public final class DeleteSegmentFlow implements Flow<DeleteSegmentInput> {
    private final MutationStep<
                    DeleteSegmentInput, DeleteSegmentInput, DeletedSegment, DeleteSegmentResult>
            deletion;
    private final ReturnDeletedSegment complete = new ReturnDeletedSegment();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteSegmentFlow(Mutation<DeleteSegmentInput, DeletedSegment> operation) {
        deletion =
                new MutationStep<
                        DeleteSegmentInput,
                        DeleteSegmentInput,
                        DeletedSegment,
                        DeleteSegmentResult>(
                        ResourceDeletionSteps.newDeleteSegmentStep(
                                        "DeleteSegment",
                                        DeleteSegmentInput.class,
                                        new StepAnnotations(
                                                "delete-segment",
                                                "Resend",
                                                "Delete segment from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedSegment.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteSegment";
    }

    @Override
    public StepList<DeleteSegmentInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-segment group-label:"Resend"
    // dex:explanation text:"Return the DeletedSegment result."
    public static final class ReturnDeletedSegment implements Step<DeleteSegmentResult> {
        @Override
        public Class<DeleteSegmentResult> getInputType() {
            return DeleteSegmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteSegmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
