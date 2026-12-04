// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ThreadModels.*;
import io.superdurable.dexconnectors.resend.ThreadSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Set inbox thread labels in Resend. */
public final class SetInboxThreadLabelsFlow implements Flow<ChangeInboxThreadLabelsInput> {
    private final MutationStep<
                    ChangeInboxThreadLabelsInput,
                    ChangeInboxThreadLabelsInput,
                    InboxThreadLabelList,
                    SetInboxThreadLabelsResult>
            action;
    private final ReturnInboxThreadLabelList complete = new ReturnInboxThreadLabelList();

    /** Bind the Resend action when the Worker registers this Flow. */
    public SetInboxThreadLabelsFlow(
            Mutation<ChangeInboxThreadLabelsInput, InboxThreadLabelList> operation) {
        action =
                new MutationStep<
                        ChangeInboxThreadLabelsInput,
                        ChangeInboxThreadLabelsInput,
                        InboxThreadLabelList,
                        SetInboxThreadLabelsResult>(
                        ThreadSteps.newSetInboxThreadLabelsStep(
                                        "SetInboxThreadLabels",
                                        ChangeInboxThreadLabelsInput.class,
                                        new StepAnnotations(
                                                "set-inbox-thread-labels",
                                                "Resend",
                                                "Set inbox thread labels in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxThreadLabelList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSetInboxThreadLabels";
    }

    @Override
    public StepList<ChangeInboxThreadLabelsInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:set-inbox-thread-labels group-label:"Resend"
    // dex:explanation text:"Return the InboxThreadLabelList result."
    public static final class ReturnInboxThreadLabelList
            implements Step<SetInboxThreadLabelsResult> {
        @Override
        public Class<SetInboxThreadLabelsResult> getInputType() {
            return SetInboxThreadLabelsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SetInboxThreadLabelsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
