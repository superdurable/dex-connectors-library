// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest time entry by start end. */
public final class CreateTimeEntryByStartEndFlow implements Flow<CreateTimeEntryByStartEndInput> {
    private final MutationStep<
                    CreateTimeEntryByStartEndInput,
                    CreateTimeEntryByStartEndInput,
                    TimeEntry,
                    CreateTimeEntryByStartEndResult>
            creation;
    private final ReturnCreateTimeEntryByStartEndRecord complete =
            new ReturnCreateTimeEntryByStartEndRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateTimeEntryByStartEndFlow(
            Mutation<CreateTimeEntryByStartEndInput, TimeEntry> operation) {
        creation =
                new MutationStep<
                        CreateTimeEntryByStartEndInput,
                        CreateTimeEntryByStartEndInput,
                        TimeEntry,
                        CreateTimeEntryByStartEndResult>(
                        HarvestSteps.newCreateTimeEntryByStartEndStep(
                                        "CreateTimeEntryByStartEnd",
                                        CreateTimeEntryByStartEndInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Create a Harvest time entry by start end."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateTimeEntryByStartEndRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateTimeEntryByStartEnd";
    }

    @Override
    public StepList<CreateTimeEntryByStartEndInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateTimeEntryByStartEndRecord
            implements Step<CreateTimeEntryByStartEndResult> {
        @Override
        public Class<CreateTimeEntryByStartEndResult> getInputType() {
            return CreateTimeEntryByStartEndResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTimeEntryByStartEndResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
