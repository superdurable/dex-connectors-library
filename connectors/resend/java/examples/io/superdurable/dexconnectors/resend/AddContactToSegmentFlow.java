// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Add contact to segment from Resend. */
public final class AddContactToSegmentFlow implements Flow<ContactSegmentInput> {
    private final MutationStep<
                    ContactSegmentInput,
                    ContactSegmentInput,
                    ContactSegmentReference,
                    AddContactToSegmentResult>
            action;
    private final ReturnContactSegmentReference complete = new ReturnContactSegmentReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public AddContactToSegmentFlow(
            Mutation<ContactSegmentInput, ContactSegmentReference> operation) {
        action =
                new MutationStep<
                        ContactSegmentInput,
                        ContactSegmentInput,
                        ContactSegmentReference,
                        AddContactToSegmentResult>(
                        ResourceActionSteps.newAddContactToSegmentStep(
                                        "AddContactToSegment",
                                        ContactSegmentInput.class,
                                        new StepAnnotations(
                                                "add-contact-to-segment",
                                                "Resend",
                                                "Add contact to segment from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("added", ReturnContactSegmentReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendAddContactToSegment";
    }

    @Override
    public StepList<ContactSegmentInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:add-contact-to-segment group-label:"Resend"
    // dex:explanation text:"Return the ContactSegmentReference result."
    public static final class ReturnContactSegmentReference
            implements Step<AddContactToSegmentResult> {
        @Override
        public Class<AddContactToSegmentResult> getInputType() {
            return AddContactToSegmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, AddContactToSegmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
