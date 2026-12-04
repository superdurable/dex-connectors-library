// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close meeting fields. */
public final class UpdateMeetingFlow implements Flow<UpdateMeetingInput> {
    private final MutationStep<
                    UpdateMeetingInput, UpdateMeetingInput, MeetingActivity, UpdateMeetingResult>
            replacement;
    private final ReturnMeetingActivity complete = new ReturnMeetingActivity();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateMeetingFlow(Mutation<UpdateMeetingInput, MeetingActivity> operation) {
        replacement =
                new MutationStep<
                        UpdateMeetingInput,
                        UpdateMeetingInput,
                        MeetingActivity,
                        UpdateMeetingResult>(
                        CloseSteps.newUpdateMeetingStep(
                                        "UpdateMeeting",
                                        UpdateMeetingInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close meeting fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnMeetingActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateMeeting";
    }

    @Override
    public StepList<UpdateMeetingInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnMeetingActivity implements Step<UpdateMeetingResult> {
        @Override
        public Class<UpdateMeetingResult> getInputType() {
            return UpdateMeetingResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateMeetingResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
