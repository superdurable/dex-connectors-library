// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest client. */
public final class DeleteClientFlow implements Flow<DeleteClientInput> {
    private final MutationStep<
                    DeleteClientInput, DeleteClientInput, DeletedClient, DeleteClientResult>
            deletion;
    private final ReturnDeletedClient complete = new ReturnDeletedClient();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteClientFlow(Mutation<DeleteClientInput, DeletedClient> operation) {
        deletion =
                new MutationStep<
                        DeleteClientInput, DeleteClientInput, DeletedClient, DeleteClientResult>(
                        HarvestSteps.newDeleteClientStep(
                                        "DeleteClient",
                                        DeleteClientInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest client."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedClient.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteClient";
    }

    @Override
    public StepList<DeleteClientInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedClient implements Step<DeleteClientResult> {
        @Override
        public Class<DeleteClientResult> getInputType() {
            return DeleteClientResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteClientResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
