// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of time entries. */
public final class ListTimeEntriesFlow implements Flow<ListTimeEntriesInput> {
    private final QueryStep<
                    ListTimeEntriesInput,
                    ListTimeEntriesInput,
                    TimeEntryPage,
                    ListTimeEntriesResult>
            query;
    private final ReturnTimeEntryPage complete = new ReturnTimeEntryPage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListTimeEntriesFlow(Query<ListTimeEntriesInput, TimeEntryPage> operation) {
        query =
                new QueryStep<
                        ListTimeEntriesInput,
                        ListTimeEntriesInput,
                        TimeEntryPage,
                        ListTimeEntriesResult>(
                        HarvestSteps.newListTimeEntriesStep(
                                        "ListTimeEntries",
                                        ListTimeEntriesInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one page of time entries."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnTimeEntryPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListTimeEntries";
    }

    @Override
    public StepList<ListTimeEntriesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of time entries."
    public static final class ReturnTimeEntryPage implements Step<ListTimeEntriesResult> {
        @Override
        public Class<ListTimeEntriesResult> getInputType() {
            return ListTimeEntriesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTimeEntriesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
