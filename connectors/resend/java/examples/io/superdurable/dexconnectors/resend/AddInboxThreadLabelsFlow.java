// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ThreadModels.*;
import io.superdurable.dexconnectors.resend.ThreadSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Add inbox thread labels in Resend. */
public final class AddInboxThreadLabelsFlow implements Flow<ChangeInboxThreadLabelsInput> {
    private final MutationStep<
                    ChangeInboxThreadLabelsInput,
                    ChangeInboxThreadLabelsInput,
                    InboxThreadLabelList,
                    AddInboxThreadLabelsResult>
            action;
    private final ReturnInboxThreadLabelList complete = new ReturnInboxThreadLabelList();

    /** Bind the Resend action when the Worker registers this Flow. */
    public AddInboxThreadLabelsFlow(
            Mutation<ChangeInboxThreadLabelsInput, InboxThreadLabelList> operation) {
        action =
                new MutationStep<
                        ChangeInboxThreadLabelsInput,
                        ChangeInboxThreadLabelsInput,
                        InboxThreadLabelList,
                        AddInboxThreadLabelsResult>(
                        ThreadSteps.newAddInboxThreadLabelsStep(
                                        "AddInboxThreadLabels",
                                        ChangeInboxThreadLabelsInput.class,
                                        new StepAnnotations(
                                                "add-inbox-thread-labels",
                                                "Resend",
                                                "Add inbox thread labels in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxThreadLabelList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendAddInboxThreadLabels";
    }

    @Override
    public StepList<ChangeInboxThreadLabelsInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:add-inbox-thread-labels group-label:"Resend"
    // dex:explanation text:"Return the InboxThreadLabelList result."
    public static final class ReturnInboxThreadLabelList
            implements Step<AddInboxThreadLabelsResult> {
        @Override
        public Class<AddInboxThreadLabelsResult> getInputType() {
            return AddInboxThreadLabelsResult.class;
        }

        @Override
        public StepDecision execute(Context context, AddInboxThreadLabelsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
