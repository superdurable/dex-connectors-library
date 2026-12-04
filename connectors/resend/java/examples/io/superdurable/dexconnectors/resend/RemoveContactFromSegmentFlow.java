// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Remove contact from segment from Resend. */
public final class RemoveContactFromSegmentFlow implements Flow<ContactSegmentInput> {
    private final MutationStep<
                    ContactSegmentInput,
                    ContactSegmentInput,
                    RemovedContactSegment,
                    RemoveContactFromSegmentResult>
            action;
    private final ReturnRemovedContactSegment complete = new ReturnRemovedContactSegment();

    /** Bind the Resend action when the Worker registers this Flow. */
    public RemoveContactFromSegmentFlow(
            Mutation<ContactSegmentInput, RemovedContactSegment> operation) {
        action =
                new MutationStep<
                        ContactSegmentInput,
                        ContactSegmentInput,
                        RemovedContactSegment,
                        RemoveContactFromSegmentResult>(
                        ResourceActionSteps.newRemoveContactFromSegmentStep(
                                        "RemoveContactFromSegment",
                                        ContactSegmentInput.class,
                                        new StepAnnotations(
                                                "remove-contact-from-segment",
                                                "Resend",
                                                "Remove contact from segment from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("removed", ReturnRemovedContactSegment.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendRemoveContactFromSegment";
    }

    @Override
    public StepList<ContactSegmentInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:remove-contact-from-segment group-label:"Resend"
    // dex:explanation text:"Return the RemovedContactSegment result."
    public static final class ReturnRemovedContactSegment
            implements Step<RemoveContactFromSegmentResult> {
        @Override
        public Class<RemoveContactFromSegmentResult> getInputType() {
            return RemoveContactFromSegmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, RemoveContactFromSegmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
