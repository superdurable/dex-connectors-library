// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.hootsuite.HootsuiteSteps.SchedulePostResult;
import io.superdurable.dexconnectors.hootsuite.SchedulePostFlow.Request;
import io.superdurable.dexconnectors.sdk.*;

/** Schedule one Hootsuite text post. */
public final class SchedulePostFlow implements Flow<Request> {
    /** Input for this Hootsuite operation. */
    public static final class Request {
        /** Message text; the destination network may impose a smaller limit. */
        public String text;

        /** Decimal profile ID returned by listing social profiles. */
        public String socialProfileId;

        /** RFC 3339 UTC send time ending in Z. */
        public String scheduledSendTime;
    }

    private final MutationStep<Request, SchedulePostInput, ScheduledPostReceipt, SchedulePostResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public SchedulePostFlow(Mutation<SchedulePostInput, ScheduledPostReceipt> operation) {
        read =
                new MutationStep<
                        Request, SchedulePostInput, ScheduledPostReceipt, SchedulePostResult>(
                        HootsuiteSteps.newSchedulePostStep(
                                        "SchedulePost",
                                        Request.class,
                                        new StepAnnotations(
                                                "hootsuite",
                                                "Hootsuite",
                                                "Schedule one Hootsuite text post."),
                                        operation,
                                        new ConnectionRef("hootsuite", "hootsuite"),
                                        input ->
                                                new SchedulePostInput(
                                                        input.text,
                                                        input.socialProfileId,
                                                        input.scheduledSendTime))
                                .branch("scheduled", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHootsuiteSchedulePost";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:hootsuite group-label:"Hootsuite"
    // dex:explanation text:"Return the Hootsuite schedulePost result."
    public static final class ReturnResult implements Step<SchedulePostResult> {
        @Override
        public Class<SchedulePostResult> getInputType() {
            return SchedulePostResult.class;
        }

        @Override
        public StepDecision execute(Context context, SchedulePostResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
