// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pipedrive.PipedriveSteps.UpdateObjectResult;
import io.superdurable.dexconnectors.sdk.*;

/** Set fields on one Pipedrive CRM record. */
public final class UpdateObjectFlow implements Flow<UpdateObjectInput> {
    private final MutationStep<UpdateObjectInput, UpdateObjectInput, CRMObject, UpdateObjectResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public UpdateObjectFlow(Mutation<UpdateObjectInput, CRMObject> operation) {
        write =
                new MutationStep<
                        UpdateObjectInput, UpdateObjectInput, CRMObject, UpdateObjectResult>(
                        PipedriveSteps.newUpdateObjectStep(
                                        "UpdateObject",
                                        UpdateObjectInput.class,
                                        new StepAnnotations(
                                                "pipedrive",
                                                "Pipedrive",
                                                "Set fields on one Pipedrive CRM record."),
                                        operation,
                                        new ConnectionRef("pipedrive", "pipedrive"),
                                        input -> input)
                                .branch("updated", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPipedriveUpdateObject";
    }

    @Override
    public StepList<UpdateObjectInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pipedrive group-label:"Pipedrive"
    // dex:explanation text:"Return the Pipedrive updateObject result."
    public static final class ReturnResult implements Step<UpdateObjectResult> {
        @Override
        public Class<UpdateObjectResult> getInputType() {
            return UpdateObjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateObjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
