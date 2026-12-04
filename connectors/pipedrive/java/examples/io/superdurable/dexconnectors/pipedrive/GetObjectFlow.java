// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pipedrive.PipedriveSteps.GetObjectResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read one Pipedrive record. */
public final class GetObjectFlow implements Flow<GetObjectInput> {
    private final QueryStep<GetObjectInput, GetObjectInput, CRMObject, GetObjectResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetObjectFlow(Query<GetObjectInput, CRMObject> operation) {
        read =
                new QueryStep<GetObjectInput, GetObjectInput, CRMObject, GetObjectResult>(
                        PipedriveSteps.newGetObjectStep(
                                        "GetObject",
                                        GetObjectInput.class,
                                        new StepAnnotations(
                                                "pipedrive",
                                                "Pipedrive",
                                                "Read one Pipedrive record."),
                                        operation,
                                        new ConnectionRef("pipedrive", "pipedrive"),
                                        input -> input)
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPipedriveGetObject";
    }

    @Override
    public StepList<GetObjectInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pipedrive group-label:"Pipedrive"
    // dex:explanation text:"Return the Pipedrive getObject result."
    public static final class ReturnResult implements Step<GetObjectResult> {
        @Override
        public Class<GetObjectResult> getInputType() {
            return GetObjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetObjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
