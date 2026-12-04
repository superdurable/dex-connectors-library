// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close meeting. */
public final class DeleteMeetingFlow implements Flow<DeleteMeetingFlow.DeleteMeetingRequest> {
    /** Delete the selected Close meeting. */
    public static final class DeleteMeetingRequest {
        /** MeetingID identifies the activity. */
        public String meetingId;
    }

    private final MutationStep<
                    DeleteMeetingRequest, DeleteMeetingInput, DeletedMeeting, DeleteMeetingResult>
            deletion;
    private final ReturnDeletedMeeting complete = new ReturnDeletedMeeting();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteMeetingFlow(Mutation<DeleteMeetingInput, DeletedMeeting> operation) {
        deletion =
                new MutationStep<
                        DeleteMeetingRequest,
                        DeleteMeetingInput,
                        DeletedMeeting,
                        DeleteMeetingResult>(
                        CloseSteps.newDeleteMeetingStep(
                                        "DeleteMeeting",
                                        DeleteMeetingRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close meeting."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteMeetingInput(input.meetingId))
                                .branch("deleted", ReturnDeletedMeeting.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteMeeting";
    }

    @Override
    public StepList<DeleteMeetingRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedMeeting implements Step<DeleteMeetingResult> {
        @Override
        public Class<DeleteMeetingResult> getInputType() {
            return DeleteMeetingResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteMeetingResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
