// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest client. */
public final class UpdateClientFlow implements Flow<UpdateClientInput> {
    private final MutationStep<
                    UpdateClientInput, UpdateClientInput, ClientRecord, UpdateClientResult>
            update;
    private final ReturnUpdateClientRecord complete = new ReturnUpdateClientRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateClientFlow(Mutation<UpdateClientInput, ClientRecord> operation) {
        update =
                new MutationStep<
                        UpdateClientInput, UpdateClientInput, ClientRecord, UpdateClientResult>(
                        HarvestSteps.newUpdateClientStep(
                                        "UpdateClient",
                                        UpdateClientInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest client."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateClientRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateClient";
    }

    @Override
    public StepList<UpdateClientInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateClientRecord implements Step<UpdateClientResult> {
        @Override
        public Class<UpdateClientResult> getInputType() {
            return UpdateClientResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateClientResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
