// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close opportunity. */
public final class DeleteOpportunityFlow
        implements Flow<DeleteOpportunityFlow.DeleteOpportunityRequest> {
    /** Delete the selected Close opportunity. */
    public static final class DeleteOpportunityRequest {
        /** OpportunityID identifies the opportunity to remove. */
        public String opportunityId;
    }

    private final MutationStep<
                    DeleteOpportunityRequest,
                    DeleteOpportunityInput,
                    DeletedOpportunity,
                    DeleteOpportunityResult>
            deletion;
    private final ReturnDeletedOpportunity complete = new ReturnDeletedOpportunity();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteOpportunityFlow(Mutation<DeleteOpportunityInput, DeletedOpportunity> operation) {
        deletion =
                new MutationStep<
                        DeleteOpportunityRequest,
                        DeleteOpportunityInput,
                        DeletedOpportunity,
                        DeleteOpportunityResult>(
                        CloseSteps.newDeleteOpportunityStep(
                                        "DeleteOpportunity",
                                        DeleteOpportunityRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close opportunity."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteOpportunityInput(input.opportunityId))
                                .branch("deleted", ReturnDeletedOpportunity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteOpportunity";
    }

    @Override
    public StepList<DeleteOpportunityRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedOpportunity implements Step<DeleteOpportunityResult> {
        @Override
        public Class<DeleteOpportunityResult> getInputType() {
            return DeleteOpportunityResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteOpportunityResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
