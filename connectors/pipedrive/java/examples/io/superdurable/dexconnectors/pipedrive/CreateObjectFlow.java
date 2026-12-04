// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pipedrive.PipedriveSteps.CreateObjectResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create one Pipedrive CRM record. */
public final class CreateObjectFlow implements Flow<CreateObjectInput> {
    private final MutationStep<CreateObjectInput, CreateObjectInput, CRMObject, CreateObjectResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public CreateObjectFlow(Mutation<CreateObjectInput, CRMObject> operation) {
        write =
                new MutationStep<
                        CreateObjectInput, CreateObjectInput, CRMObject, CreateObjectResult>(
                        PipedriveSteps.newCreateObjectStep(
                                        "CreateObject",
                                        CreateObjectInput.class,
                                        new StepAnnotations(
                                                "pipedrive",
                                                "Pipedrive",
                                                "Create one Pipedrive CRM record."),
                                        operation,
                                        new ConnectionRef("pipedrive", "pipedrive"),
                                        input -> input)
                                .branch("created", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPipedriveCreateObject";
    }

    @Override
    public StepList<CreateObjectInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pipedrive group-label:"Pipedrive"
    // dex:explanation text:"Return the Pipedrive createObject result."
    public static final class ReturnResult implements Step<CreateObjectResult> {
        @Override
        public Class<CreateObjectResult> getInputType() {
            return CreateObjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateObjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
