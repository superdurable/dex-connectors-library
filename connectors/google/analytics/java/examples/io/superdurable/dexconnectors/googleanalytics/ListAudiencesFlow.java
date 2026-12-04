// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the GA4 listAudiences query. */
public final class ListAudiencesFlow implements Flow<ListAudiencesInput> {
    private final QueryStep<
                    ListAudiencesInput, ListAudiencesInput, AudiencesPage, AudiencesPageResult>
            query;
    private final ReturnAudiencesPage complete = new ReturnAudiencesPage();

    /** Bind the GoogleAnalytics query when the Worker registers this Flow. */
    public ListAudiencesFlow(Query<ListAudiencesInput, AudiencesPage> operation) {
        query =
                new QueryStep<
                        ListAudiencesInput, ListAudiencesInput, AudiencesPage, AudiencesPageResult>(
                        AnalyticsSteps.newListAudiencesStep(
                                        "ListAudiences",
                                        ListAudiencesInput.class,
                                        new StepAnnotations(
                                                "google-analytics-4",
                                                "Google Analytics resources",
                                                "Run the GA4 listAudiences query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-analytics-4", "google-analytics-4"),
                                        input -> input)
                                .branch("listed", ReturnAudiencesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleAnalyticsListAudiences";
    }

    @Override
    public StepList<ListAudiencesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnAudiencesPage implements Step<AudiencesPageResult> {
        @Override
        public Class<AudiencesPageResult> getInputType() {
            return AudiencesPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, AudiencesPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
