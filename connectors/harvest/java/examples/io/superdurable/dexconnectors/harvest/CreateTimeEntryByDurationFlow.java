// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest time entry by duration. */
public final class CreateTimeEntryByDurationFlow implements Flow<CreateTimeEntryByDurationInput> {
    private final MutationStep<
                    CreateTimeEntryByDurationInput,
                    CreateTimeEntryByDurationInput,
                    TimeEntry,
                    CreateTimeEntryByDurationResult>
            creation;
    private final ReturnCreateTimeEntryByDurationRecord complete =
            new ReturnCreateTimeEntryByDurationRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateTimeEntryByDurationFlow(
            Mutation<CreateTimeEntryByDurationInput, TimeEntry> operation) {
        creation =
                new MutationStep<
                        CreateTimeEntryByDurationInput,
                        CreateTimeEntryByDurationInput,
                        TimeEntry,
                        CreateTimeEntryByDurationResult>(
                        HarvestSteps.newCreateTimeEntryByDurationStep(
                                        "CreateTimeEntryByDuration",
                                        CreateTimeEntryByDurationInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Create a Harvest time entry by duration."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateTimeEntryByDurationRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateTimeEntryByDuration";
    }

    @Override
    public StepList<CreateTimeEntryByDurationInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateTimeEntryByDurationRecord
            implements Step<CreateTimeEntryByDurationResult> {
        @Override
        public Class<CreateTimeEntryByDurationResult> getInputType() {
            return CreateTimeEntryByDurationResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTimeEntryByDurationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
