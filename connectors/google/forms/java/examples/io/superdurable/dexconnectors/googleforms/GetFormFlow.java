// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.googleforms.FormsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read form items and questions in display order. */
public final class GetFormFlow implements Flow<GetFormInput> {
    private final QueryStep<GetFormInput, GetFormInput, Form, FormResult> query;
    private final ReturnForm complete = new ReturnForm();

    /** Bind the GoogleForms query when the Worker registers this Flow. */
    public GetFormFlow(Query<GetFormInput, Form> operation) {
        query =
                new QueryStep<GetFormInput, GetFormInput, Form, FormResult>(
                        FormsSteps.newGetFormStep(
                                        "GetForm",
                                        GetFormInput.class,
                                        new StepAnnotations(
                                                "google-forms",
                                                "Google Forms resources",
                                                "Read form items and questions in display order."),
                                        operation,
                                        new ConnectionRef("google", "google-forms-intake"),
                                        input -> input)
                                .branch("found", ReturnForm.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleFormsGetForm";
    }

    @Override
    public StepList<GetFormInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-forms group-label:"Google Forms resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnForm implements Step<FormResult> {
        @Override
        public Class<FormResult> getInputType() {
            return FormResult.class;
        }

        @Override
        public StepDecision execute(Context context, FormResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
