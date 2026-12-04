// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one segment from Resend. */
public final class GetSegmentFlow implements Flow<GetSegmentInput> {
    private final QueryStep<GetSegmentInput, GetSegmentInput, Segment, GetSegmentResult> query;
    private final ReturnSegment complete = new ReturnSegment();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetSegmentFlow(Query<GetSegmentInput, Segment> operation) {
        query =
                new QueryStep<GetSegmentInput, GetSegmentInput, Segment, GetSegmentResult>(
                        ResendQueries.newGetSegmentStep(
                                        "GetSegment",
                                        GetSegmentInput.class,
                                        new StepAnnotations(
                                                "get-segment",
                                                "Resend segments",
                                                "Read one segment from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnSegment.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetSegment";
    }

    @Override
    public StepList<GetSegmentInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-segment group-label:"Resend segments"
    // dex:explanation text:"Return the Segment result."
    public static final class ReturnSegment implements Step<GetSegmentResult> {
        @Override
        public Class<GetSegmentResult> getInputType() {
            return GetSegmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSegmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
