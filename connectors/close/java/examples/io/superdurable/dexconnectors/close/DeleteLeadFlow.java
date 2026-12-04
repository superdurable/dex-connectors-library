// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close lead. */
public final class DeleteLeadFlow implements Flow<DeleteLeadFlow.DeleteLeadRequest> {
    /** Delete the selected Close lead. */
    public static final class DeleteLeadRequest {
        /** LeadID identifies the Close lead and its child records. */
        public String leadId;
    }

    private final MutationStep<DeleteLeadRequest, DeleteLeadInput, DeletedLead, DeleteLeadResult>
            deletion;
    private final ReturnDeletedLead complete = new ReturnDeletedLead();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteLeadFlow(Mutation<DeleteLeadInput, DeletedLead> operation) {
        deletion =
                new MutationStep<DeleteLeadRequest, DeleteLeadInput, DeletedLead, DeleteLeadResult>(
                        CloseSteps.newDeleteLeadStep(
                                        "DeleteLead",
                                        DeleteLeadRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close lead."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteLeadInput(input.leadId))
                                .branch("deleted", ReturnDeletedLead.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteLead";
    }

    @Override
    public StepList<DeleteLeadRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedLead implements Step<DeleteLeadResult> {
        @Override
        public Class<DeleteLeadResult> getInputType() {
            return DeleteLeadResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteLeadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
