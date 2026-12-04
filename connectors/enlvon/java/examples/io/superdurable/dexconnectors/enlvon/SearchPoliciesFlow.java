// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.enlvon.PolicyCardSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Search the electricity policy directory. */
public final class SearchPoliciesFlow implements Flow<SearchPoliciesInput> {
    private final QueryStep<
                    SearchPoliciesInput,
                    SearchPoliciesInput,
                    SearchPoliciesOutput,
                    SearchPoliciesResult>
            query;
    private final ReturnSearchPoliciesOutput complete = new ReturnSearchPoliciesOutput();

    /** Bind the Enlvon query when the Worker registers this Flow. */
    public SearchPoliciesFlow(Query<SearchPoliciesInput, SearchPoliciesOutput> operation) {
        query =
                new QueryStep<
                        SearchPoliciesInput,
                        SearchPoliciesInput,
                        SearchPoliciesOutput,
                        SearchPoliciesResult>(
                        PolicyCardSteps.newSearchPoliciesStep(
                                        "SearchPolicies",
                                        SearchPoliciesInput.class,
                                        new StepAnnotations(
                                                "enlvon",
                                                "Enlvon",
                                                "Search the electricity policy directory."),
                                        operation,
                                        new ConnectionRef("enlvon", "enlvon"),
                                        input -> input)
                                .branch("found", ReturnSearchPoliciesOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaEnlvonSearchPolicies";
    }

    @Override
    public StepList<SearchPoliciesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:enlvon group-label:"Enlvon"
    // dex:explanation text:"Return the searchPolicies result."
    public static final class ReturnSearchPoliciesOutput implements Step<SearchPoliciesResult> {
        @Override
        public Class<SearchPoliciesResult> getInputType() {
            return SearchPoliciesResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchPoliciesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
