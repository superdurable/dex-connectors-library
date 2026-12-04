// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest contact. */
public final class UpdateContactFlow implements Flow<UpdateContactInput> {
    private final MutationStep<
                    UpdateContactInput, UpdateContactInput, ContactRecord, UpdateContactResult>
            update;
    private final ReturnUpdateContactRecord complete = new ReturnUpdateContactRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateContactFlow(Mutation<UpdateContactInput, ContactRecord> operation) {
        update =
                new MutationStep<
                        UpdateContactInput, UpdateContactInput, ContactRecord, UpdateContactResult>(
                        HarvestSteps.newUpdateContactStep(
                                        "UpdateContact",
                                        UpdateContactInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest contact."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateContactRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateContact";
    }

    @Override
    public StepList<UpdateContactInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateContactRecord implements Step<UpdateContactResult> {
        @Override
        public Class<UpdateContactResult> getInputType() {
            return UpdateContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
