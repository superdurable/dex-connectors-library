// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List contact segments from Resend. */
public final class ListContactSegmentsFlow implements Flow<ListContactSegmentsInput> {
    private final QueryStep<
                    ListContactSegmentsInput,
                    ListContactSegmentsInput,
                    SegmentPage,
                    ListContactSegmentsResult>
            query;
    private final ReturnSegmentPage complete = new ReturnSegmentPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListContactSegmentsFlow(Query<ListContactSegmentsInput, SegmentPage> operation) {
        query =
                new QueryStep<
                        ListContactSegmentsInput,
                        ListContactSegmentsInput,
                        SegmentPage,
                        ListContactSegmentsResult>(
                        ResendQueries.newListContactSegmentsStep(
                                        "ListContactSegments",
                                        ListContactSegmentsInput.class,
                                        new StepAnnotations(
                                                "list-contact-segments",
                                                "Resend contacts",
                                                "List contact segments from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnSegmentPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListContactSegments";
    }

    @Override
    public StepList<ListContactSegmentsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-contact-segments group-label:"Resend contacts"
    // dex:explanation text:"Return the SegmentPage result."
    public static final class ReturnSegmentPage implements Step<ListContactSegmentsResult> {
        @Override
        public Class<ListContactSegmentsResult> getInputType() {
            return ListContactSegmentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListContactSegmentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
