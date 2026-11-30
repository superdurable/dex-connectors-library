// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mixpanel.MixpanelSteps.ExportEventsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected events without arbitrary properties. */
public final class ExportEventsFlow implements Flow<ExportEventsFlow.Request> {
    /** Safe input for the ExportEvents example. */
    public static final class Request {
        /** Inclusive start date in YYYY-MM-DD format. */
        public String fromDate;

        /** Inclusive end date in YYYY-MM-DD format. */
        public String toDate;

        /** Maximum number of events, from 1 through 100. */
        public int limit;
    }

    private final QueryStep<Request, ExportEventsInput, ExportedEvents, ExportEventsResult>
            providerStep;
    private final Complete complete = new Complete();

    /** Bind the provider operation to the static mixpanel connection. */
    public ExportEventsFlow(Query<ExportEventsInput, ExportedEvents> operation) {
        providerStep =
                new QueryStep<Request, ExportEventsInput, ExportedEvents, ExportEventsResult>(
                        MixpanelSteps.newExportEventsStep(
                                        "ExportEventsInMixpanel",
                                        Request.class,
                                        new StepAnnotations(
                                                "mixpanel",
                                                "Mixpanel",
                                                "Read the selected events without arbitrary"
                                                        + " properties."),
                                        operation,
                                        new ConnectionRef("mixpanel", "mixpanel"),
                                        request ->
                                                new ExportEventsInput(
                                                        request.fromDate,
                                                        request.toDate,
                                                        request.limit))
                                .branch("exported", Complete.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMixpanelExportEvents";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(providerStep).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mixpanel group-label:"Mixpanel"
    // dex:explanation text:"Complete with the Mixpanel operation result."
    public static final class Complete implements Step<ExportEventsResult> {
        @Override
        public Class<ExportEventsResult> getInputType() {
            return ExportEventsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ExportEventsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
