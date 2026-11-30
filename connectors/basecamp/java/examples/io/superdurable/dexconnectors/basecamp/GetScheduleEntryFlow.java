// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected schedule entry. */
public final class GetScheduleEntryFlow implements Flow<GetScheduleEntryInput> {
    private final QueryStep<
                    GetScheduleEntryInput,
                    GetScheduleEntryInput,
                    ScheduleEntry,
                    ScheduleEntryResult>
            query;
    private final ReturnScheduleEntry complete = new ReturnScheduleEntry();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public GetScheduleEntryFlow(Query<GetScheduleEntryInput, ScheduleEntry> operation) {
        query =
                new QueryStep<
                        GetScheduleEntryInput,
                        GetScheduleEntryInput,
                        ScheduleEntry,
                        ScheduleEntryResult>(
                        ResourceSteps.newGetScheduleEntryStep(
                                        "GetScheduleEntry",
                                        GetScheduleEntryInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Read the selected schedule entry."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("found", ReturnScheduleEntry.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGetScheduleEntry";
    }

    @Override
    public StepList<GetScheduleEntryInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnScheduleEntry implements Step<ScheduleEntryResult> {
        @Override
        public Class<ScheduleEntryResult> getInputType() {
            return ScheduleEntryResult.class;
        }

        @Override
        public StepDecision execute(Context context, ScheduleEntryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
