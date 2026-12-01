// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pipedrive.PipedriveSteps.SearchObjectsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Search for Pipedrive CRM records. */
public final class SearchObjectsFlow implements Flow<SearchObjectsInput> {
    private final QueryStep<SearchObjectsInput, SearchObjectsInput, ObjectPage, SearchObjectsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public SearchObjectsFlow(Query<SearchObjectsInput, ObjectPage> operation) {
        read =
                new QueryStep<
                        SearchObjectsInput, SearchObjectsInput, ObjectPage, SearchObjectsResult>(
                        PipedriveSteps.newSearchObjectsStep(
                                        "SearchObjects",
                                        SearchObjectsInput.class,
                                        new StepAnnotations(
                                                "pipedrive",
                                                "Pipedrive",
                                                "Search for Pipedrive CRM records."),
                                        operation,
                                        new ConnectionRef("pipedrive", "pipedrive"),
                                        input -> input)
                                .branch("searched", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPipedriveSearchObjects";
    }

    @Override
    public StepList<SearchObjectsInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pipedrive group-label:"Pipedrive"
    // dex:explanation text:"Return the Pipedrive searchObjects result."
    public static final class ReturnResult implements Step<SearchObjectsResult> {
        @Override
        public Class<SearchObjectsResult> getInputType() {
            return SearchObjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchObjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
