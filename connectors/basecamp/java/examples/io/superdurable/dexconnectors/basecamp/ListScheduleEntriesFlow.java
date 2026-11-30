// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List entries on the selected schedule. */
public final class ListScheduleEntriesFlow implements Flow<ListScheduleEntriesInput> {
    private final QueryStep<
                    ListScheduleEntriesInput,
                    ListScheduleEntriesInput,
                    ScheduleEntriesPage,
                    ScheduleEntriesPageResult>
            query;
    private final ReturnScheduleEntriesPage complete = new ReturnScheduleEntriesPage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListScheduleEntriesFlow(Query<ListScheduleEntriesInput, ScheduleEntriesPage> operation) {
        query =
                new QueryStep<
                        ListScheduleEntriesInput,
                        ListScheduleEntriesInput,
                        ScheduleEntriesPage,
                        ScheduleEntriesPageResult>(
                        ResourceSteps.newListScheduleEntriesStep(
                                        "ListScheduleEntries",
                                        ListScheduleEntriesInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List entries on the selected schedule."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnScheduleEntriesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListScheduleEntries";
    }

    @Override
    public StepList<ListScheduleEntriesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the page of resources to the caller."
    public static final class ReturnScheduleEntriesPage implements Step<ScheduleEntriesPageResult> {
        @Override
        public Class<ScheduleEntriesPageResult> getInputType() {
            return ScheduleEntriesPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ScheduleEntriesPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
