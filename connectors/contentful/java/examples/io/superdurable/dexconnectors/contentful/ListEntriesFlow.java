// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of published entries. */
public final class ListEntriesFlow implements Flow<ListEntriesInput> {
    private final QueryStep<
                    ListEntriesInput, ListEntriesInput, ListEntriesOutput, ListEntriesResult>
            query;
    private final ReturnListEntriesOutput complete = new ReturnListEntriesOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public ListEntriesFlow(Query<ListEntriesInput, ListEntriesOutput> operation) {
        query =
                new QueryStep<
                        ListEntriesInput, ListEntriesInput, ListEntriesOutput, ListEntriesResult>(
                        ContentfulSteps.newListEntriesStep(
                                        "ListEntries",
                                        ListEntriesInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "List one page of published entries."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("listed", ReturnListEntriesOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulListEntries";
    }

    @Override
    public StepList<ListEntriesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:contentful group-label:"Contentful"
    // dex:explanation text:"Return the listEntries result."
    public static final class ReturnListEntriesOutput implements Step<ListEntriesResult> {
        @Override
        public Class<ListEntriesResult> getInputType() {
            return ListEntriesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEntriesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
