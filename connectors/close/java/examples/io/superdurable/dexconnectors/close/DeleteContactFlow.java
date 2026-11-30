// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close contact. */
public final class DeleteContactFlow implements Flow<DeleteContactFlow.DeleteContactRequest> {
    /** Delete the selected Close contact. */
    public static final class DeleteContactRequest {
        /** ContactID is the Close cont_ identifier. */
        public String contactId;
    }

    private final MutationStep<
                    DeleteContactRequest, DeleteContactInput, DeletedContact, DeleteContactResult>
            deletion;
    private final ReturnDeletedContact complete = new ReturnDeletedContact();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteContactFlow(Mutation<DeleteContactInput, DeletedContact> operation) {
        deletion =
                new MutationStep<
                        DeleteContactRequest,
                        DeleteContactInput,
                        DeletedContact,
                        DeleteContactResult>(
                        CloseSteps.newDeleteContactStep(
                                        "DeleteContact",
                                        DeleteContactRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close contact."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteContactInput(input.contactId))
                                .branch("deleted", ReturnDeletedContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteContact";
    }

    @Override
    public StepList<DeleteContactRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedContact implements Step<DeleteContactResult> {
        @Override
        public Class<DeleteContactResult> getInputType() {
            return DeleteContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
