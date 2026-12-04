// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.resend.TemplatesModels.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get template from Resend. */
public final class GetTemplateFlow implements Flow<GetTemplateInput> {
    private final QueryStep<GetTemplateInput, GetTemplateInput, Template, GetTemplateResult> query;
    private final ReturnTemplate complete = new ReturnTemplate();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetTemplateFlow(Query<GetTemplateInput, Template> operation) {
        query =
                new QueryStep<GetTemplateInput, GetTemplateInput, Template, GetTemplateResult>(
                        ResendQueries.newGetTemplateStep(
                                        "GetTemplate",
                                        GetTemplateInput.class,
                                        new StepAnnotations(
                                                "get-template",
                                                "Resend templates",
                                                "Get template from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnTemplate.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetTemplate";
    }

    @Override
    public StepList<GetTemplateInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-template group-label:"Resend templates"
    // dex:explanation text:"Return the Template result."
    public static final class ReturnTemplate implements Step<GetTemplateResult> {
        @Override
        public Class<GetTemplateResult> getInputType() {
            return GetTemplateResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTemplateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
