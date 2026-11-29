// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List segments from Resend. */
public final class ListSegmentsFlow implements Flow<ListSegmentsInput> {
    private final QueryStep<ListSegmentsInput, ListSegmentsInput, SegmentPage, ListSegmentsResult>
            query;
    private final ReturnSegmentPage complete = new ReturnSegmentPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListSegmentsFlow(Query<ListSegmentsInput, SegmentPage> operation) {
        query =
                new QueryStep<
                        ListSegmentsInput, ListSegmentsInput, SegmentPage, ListSegmentsResult>(
                        ResendQueries.newListSegmentsStep(
                                        "ListSegments",
                                        ListSegmentsInput.class,
                                        new StepAnnotations(
                                                "list-segments",
                                                "Resend segments",
                                                "List segments from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnSegmentPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListSegments";
    }

    @Override
    public StepList<ListSegmentsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-segments group-label:"Resend segments"
    // dex:explanation text:"Return the SegmentPage result."
    public static final class ReturnSegmentPage implements Step<ListSegmentsResult> {
        @Override
        public Class<ListSegmentsResult> getInputType() {
            return ListSegmentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSegmentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
