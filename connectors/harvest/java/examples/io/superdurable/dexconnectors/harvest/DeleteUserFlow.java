// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest user. */
public final class DeleteUserFlow implements Flow<DeleteUserInput> {
    private final MutationStep<DeleteUserInput, DeleteUserInput, DeletedUser, DeleteUserResult>
            deletion;
    private final ReturnDeletedUser complete = new ReturnDeletedUser();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteUserFlow(Mutation<DeleteUserInput, DeletedUser> operation) {
        deletion =
                new MutationStep<DeleteUserInput, DeleteUserInput, DeletedUser, DeleteUserResult>(
                        HarvestSteps.newDeleteUserStep(
                                        "DeleteUser",
                                        DeleteUserInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest user."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedUser.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteUser";
    }

    @Override
    public StepList<DeleteUserInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedUser implements Step<DeleteUserResult> {
        @Override
        public Class<DeleteUserResult> getInputType() {
            return DeleteUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
