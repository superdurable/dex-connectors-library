// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the Search Console inspectURL query. */
public final class InspectURLFlow implements Flow<InspectURLInput> {
    private final QueryStep<
                    InspectURLInput,
                    InspectURLInput,
                    URLInspectionResult,
                    URLInspectionResultResult>
            query;
    private final ReturnURLInspectionResult complete = new ReturnURLInspectionResult();

    /** Bind the GoogleSearchConsole query when the Worker registers this Flow. */
    public InspectURLFlow(Query<InspectURLInput, URLInspectionResult> operation) {
        query =
                new QueryStep<
                        InspectURLInput,
                        InspectURLInput,
                        URLInspectionResult,
                        URLInspectionResultResult>(
                        SearchConsoleSteps.newInspectURLStep(
                                        "InspectURL",
                                        InspectURLInput.class,
                                        new StepAnnotations(
                                                "google-search-console",
                                                "Google Search Console resources",
                                                "Run the Search Console inspectURL query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-search-console", "google-search-console"),
                                        input -> input)
                                .branch("inspected", ReturnURLInspectionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleSearchConsoleInspectURL";
    }

    @Override
    public StepList<InspectURLInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-search-console group-label:"Google Search Console resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnURLInspectionResult implements Step<URLInspectionResultResult> {
        @Override
        public Class<URLInspectionResultResult> getInputType() {
            return URLInspectionResultResult.class;
        }

        @Override
        public StepDecision execute(Context context, URLInspectionResultResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
