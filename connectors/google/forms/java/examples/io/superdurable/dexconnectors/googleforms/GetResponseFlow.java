// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.googleforms.FormsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one submission and its answers. */
public final class GetResponseFlow implements Flow<GetResponseInput> {
    private final QueryStep<GetResponseInput, GetResponseInput, FormResponse, FormResponseResult>
            query;
    private final ReturnFormResponse complete = new ReturnFormResponse();

    /** Bind the GoogleForms query when the Worker registers this Flow. */
    public GetResponseFlow(Query<GetResponseInput, FormResponse> operation) {
        query =
                new QueryStep<GetResponseInput, GetResponseInput, FormResponse, FormResponseResult>(
                        FormsSteps.newGetResponseStep(
                                        "GetResponse",
                                        GetResponseInput.class,
                                        new StepAnnotations(
                                                "google-forms",
                                                "Google Forms resources",
                                                "Read one submission and its answers."),
                                        operation,
                                        new ConnectionRef("google", "google-forms-intake"),
                                        input -> input)
                                .branch("found", ReturnFormResponse.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleFormsGetResponse";
    }

    @Override
    public StepList<GetResponseInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-forms group-label:"Google Forms resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnFormResponse implements Step<FormResponseResult> {
        @Override
        public Class<FormResponseResult> getInputType() {
            return FormResponseResult.class;
        }

        @Override
        public StepDecision execute(Context context, FormResponseResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
