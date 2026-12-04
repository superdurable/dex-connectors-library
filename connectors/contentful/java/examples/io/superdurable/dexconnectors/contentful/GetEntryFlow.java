// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a published entry. */
public final class GetEntryFlow implements Flow<GetEntryInput> {
    private final QueryStep<GetEntryInput, GetEntryInput, GetEntryOutput, GetEntryResult> query;
    private final ReturnGetEntryOutput complete = new ReturnGetEntryOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public GetEntryFlow(Query<GetEntryInput, GetEntryOutput> operation) {
        query =
                new QueryStep<GetEntryInput, GetEntryInput, GetEntryOutput, GetEntryResult>(
                        ContentfulSteps.newGetEntryStep(
                                        "GetEntry",
                                        GetEntryInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "Read a published entry."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("found", ReturnGetEntryOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulGetEntry";
    }

    @Override
    public StepList<GetEntryInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:contentful group-label:"Contentful"
    // dex:explanation text:"Return the getEntry result."
    public static final class ReturnGetEntryOutput implements Step<GetEntryResult> {
        @Override
        public Class<GetEntryResult> getInputType() {
            return GetEntryResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEntryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
