// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one time entry by Harvest ID. */
public final class GetTimeEntryFlow implements Flow<GetTimeEntryInput> {
    private final QueryStep<GetTimeEntryInput, GetTimeEntryInput, TimeEntry, GetTimeEntryResult>
            query;
    private final ReturnTimeEntry complete = new ReturnTimeEntry();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetTimeEntryFlow(Query<GetTimeEntryInput, TimeEntry> operation) {
        query =
                new QueryStep<GetTimeEntryInput, GetTimeEntryInput, TimeEntry, GetTimeEntryResult>(
                        HarvestSteps.newGetTimeEntryStep(
                                        "GetTimeEntry",
                                        GetTimeEntryInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one time entry by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnTimeEntry.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetTimeEntry";
    }

    @Override
    public StepList<GetTimeEntryInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the time entry record."
    public static final class ReturnTimeEntry implements Step<GetTimeEntryResult> {
        @Override
        public Class<GetTimeEntryResult> getInputType() {
            return GetTimeEntryResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTimeEntryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
