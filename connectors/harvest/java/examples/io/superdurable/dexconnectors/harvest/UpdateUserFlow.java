// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest user. */
public final class UpdateUserFlow implements Flow<UpdateUserInput> {
    private final MutationStep<UpdateUserInput, UpdateUserInput, UserRecord, UpdateUserResult>
            update;
    private final ReturnUpdateUserRecord complete = new ReturnUpdateUserRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateUserFlow(Mutation<UpdateUserInput, UserRecord> operation) {
        update =
                new MutationStep<UpdateUserInput, UpdateUserInput, UserRecord, UpdateUserResult>(
                        HarvestSteps.newUpdateUserStep(
                                        "UpdateUser",
                                        UpdateUserInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest user."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateUserRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateUser";
    }

    @Override
    public StepList<UpdateUserInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateUserRecord implements Step<UpdateUserResult> {
        @Override
        public Class<UpdateUserResult> getInputType() {
            return UpdateUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
