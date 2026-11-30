// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.googleforms.FormsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one bounded page of submissions. */
public final class ListResponsesFlow implements Flow<ListResponsesInput> {
    private final QueryStep<
                    ListResponsesInput, ListResponsesInput, ResponsePage, ResponsePageResult>
            query;
    private final ReturnResponsePage complete = new ReturnResponsePage();

    /** Bind the GoogleForms query when the Worker registers this Flow. */
    public ListResponsesFlow(Query<ListResponsesInput, ResponsePage> operation) {
        query =
                new QueryStep<
                        ListResponsesInput, ListResponsesInput, ResponsePage, ResponsePageResult>(
                        FormsSteps.newListResponsesStep(
                                        "ListResponses",
                                        ListResponsesInput.class,
                                        new StepAnnotations(
                                                "google-forms",
                                                "Google Forms resources",
                                                "Read one bounded page of submissions."),
                                        operation,
                                        new ConnectionRef("google", "google-forms-intake"),
                                        input -> input)
                                .branch("listed", ReturnResponsePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleFormsListResponses";
    }

    @Override
    public StepList<ListResponsesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-forms group-label:"Google Forms resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnResponsePage implements Step<ResponsePageResult> {
        @Override
        public Class<ResponsePageResult> getInputType() {
            return ResponsePageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ResponsePageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
