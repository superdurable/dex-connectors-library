// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pipedrive.PipedriveSteps.ListObjectsResult;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of Pipedrive CRM records. */
public final class ListObjectsFlow implements Flow<ListObjectsInput> {
    private final QueryStep<ListObjectsInput, ListObjectsInput, ObjectPage, ListObjectsResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListObjectsFlow(Query<ListObjectsInput, ObjectPage> operation) {
        read =
                new QueryStep<ListObjectsInput, ListObjectsInput, ObjectPage, ListObjectsResult>(
                        PipedriveSteps.newListObjectsStep(
                                        "ListObjects",
                                        ListObjectsInput.class,
                                        new StepAnnotations(
                                                "pipedrive",
                                                "Pipedrive",
                                                "List one page of Pipedrive CRM records."),
                                        operation,
                                        new ConnectionRef("pipedrive", "pipedrive"),
                                        input -> input)
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPipedriveListObjects";
    }

    @Override
    public StepList<ListObjectsInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pipedrive group-label:"Pipedrive"
    // dex:explanation text:"Return the Pipedrive listObjects result."
    public static final class ReturnResult implements Step<ListObjectsResult> {
        @Override
        public Class<ListObjectsResult> getInputType() {
            return ListObjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListObjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
