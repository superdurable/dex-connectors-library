// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ThreadModels.*;
import io.superdurable.dexconnectors.resend.ThreadSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Remove inbox thread label in Resend. */
public final class RemoveInboxThreadLabelFlow implements Flow<RemoveInboxThreadLabelInput> {
    private final MutationStep<
                    RemoveInboxThreadLabelInput,
                    RemoveInboxThreadLabelInput,
                    InboxThreadLabelList,
                    RemoveInboxThreadLabelResult>
            action;
    private final ReturnInboxThreadLabelList complete = new ReturnInboxThreadLabelList();

    /** Bind the Resend action when the Worker registers this Flow. */
    public RemoveInboxThreadLabelFlow(
            Mutation<RemoveInboxThreadLabelInput, InboxThreadLabelList> operation) {
        action =
                new MutationStep<
                        RemoveInboxThreadLabelInput,
                        RemoveInboxThreadLabelInput,
                        InboxThreadLabelList,
                        RemoveInboxThreadLabelResult>(
                        ThreadSteps.newRemoveInboxThreadLabelStep(
                                        "RemoveInboxThreadLabel",
                                        RemoveInboxThreadLabelInput.class,
                                        new StepAnnotations(
                                                "remove-inbox-thread-label",
                                                "Resend",
                                                "Remove inbox thread label in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxThreadLabelList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendRemoveInboxThreadLabel";
    }

    @Override
    public StepList<RemoveInboxThreadLabelInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:remove-inbox-thread-label group-label:"Resend"
    // dex:explanation text:"Return the InboxThreadLabelList result."
    public static final class ReturnInboxThreadLabelList
            implements Step<RemoveInboxThreadLabelResult> {
        @Override
        public Class<RemoveInboxThreadLabelResult> getInputType() {
            return RemoveInboxThreadLabelResult.class;
        }

        @Override
        public StepDecision execute(Context context, RemoveInboxThreadLabelResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
