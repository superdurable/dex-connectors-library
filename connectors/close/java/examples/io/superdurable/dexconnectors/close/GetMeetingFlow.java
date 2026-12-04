// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected meeting from Close. */
public final class GetMeetingFlow implements Flow<GetMeetingFlow.GetMeetingRequest> {
    /** Read the selected meeting from Close. */
    public static final class GetMeetingRequest {
        /** MeetingID is the Close acti_ identifier. */
        public String meetingId;
    }

    private final QueryStep<GetMeetingRequest, GetMeetingInput, MeetingActivity, GetMeetingResult>
            query;
    private final ReturnMeetingActivity complete = new ReturnMeetingActivity();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetMeetingFlow(Query<GetMeetingInput, MeetingActivity> operation) {
        query =
                new QueryStep<
                        GetMeetingRequest, GetMeetingInput, MeetingActivity, GetMeetingResult>(
                        CloseSteps.newGetMeetingStep(
                                        "GetMeeting",
                                        GetMeetingRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected meeting from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetMeetingInput(input.meetingId))
                                .branch("found", ReturnMeetingActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetMeeting";
    }

    @Override
    public StepList<GetMeetingRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnMeetingActivity implements Step<GetMeetingResult> {
        @Override
        public Class<GetMeetingResult> getInputType() {
            return GetMeetingResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetMeetingResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
