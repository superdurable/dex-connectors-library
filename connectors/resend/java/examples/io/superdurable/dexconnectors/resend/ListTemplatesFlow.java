// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.TemplatesModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** List templates from Resend. */
public final class ListTemplatesFlow implements Flow<ListTemplatesInput> {
    private final QueryStep<
                    ListTemplatesInput, ListTemplatesInput, TemplatePage, ListTemplatesResult>
            query;
    private final ReturnTemplatePage complete = new ReturnTemplatePage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListTemplatesFlow(Query<ListTemplatesInput, TemplatePage> operation) {
        query =
                new QueryStep<
                        ListTemplatesInput, ListTemplatesInput, TemplatePage, ListTemplatesResult>(
                        ResendQueries.newListTemplatesStep(
                                        "ListTemplates",
                                        ListTemplatesInput.class,
                                        new StepAnnotations(
                                                "list-templates",
                                                "Resend templates",
                                                "List templates from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnTemplatePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListTemplates";
    }

    @Override
    public StepList<ListTemplatesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-templates group-label:"Resend templates"
    // dex:explanation text:"Return the TemplatePage result."
    public static final class ReturnTemplatePage implements Step<ListTemplatesResult> {
        @Override
        public Class<ListTemplatesResult> getInputType() {
            return ListTemplatesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTemplatesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
