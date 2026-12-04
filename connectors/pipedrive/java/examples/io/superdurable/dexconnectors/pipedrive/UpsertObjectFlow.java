// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pipedrive.PipedriveSteps.UpsertObjectResult;
import io.superdurable.dexconnectors.sdk.*;

/** Upsert one Pipedrive person or organization. */
public final class UpsertObjectFlow implements Flow<UpsertObjectInput> {
    private final MutationStep<
                    UpsertObjectInput, UpsertObjectInput, UpsertedObject, UpsertObjectResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public UpsertObjectFlow(Mutation<UpsertObjectInput, UpsertedObject> operation) {
        write =
                new MutationStep<
                        UpsertObjectInput, UpsertObjectInput, UpsertedObject, UpsertObjectResult>(
                        PipedriveSteps.newUpsertObjectStep(
                                        "UpsertObject",
                                        UpsertObjectInput.class,
                                        new StepAnnotations(
                                                "pipedrive",
                                                "Pipedrive",
                                                "Upsert one Pipedrive person or organization."),
                                        operation,
                                        new ConnectionRef("pipedrive", "pipedrive"),
                                        input -> input)
                                .branch("upserted", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPipedriveUpsertObject";
    }

    @Override
    public StepList<UpsertObjectInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pipedrive group-label:"Pipedrive"
    // dex:explanation text:"Return the Pipedrive upsertObject result."
    public static final class ReturnResult implements Step<UpsertObjectResult> {
        @Override
        public Class<UpsertObjectResult> getInputType() {
            return UpsertObjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpsertObjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
