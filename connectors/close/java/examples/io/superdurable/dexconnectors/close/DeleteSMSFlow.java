// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close SMS. */
public final class DeleteSMSFlow implements Flow<DeleteSMSFlow.DeleteSMSRequest> {
    /** Delete the selected Close SMS. */
    public static final class DeleteSMSRequest {
        /** SMSID identifies the activity. */
        public String smsId;
    }

    private final MutationStep<DeleteSMSRequest, DeleteSMSInput, DeletedSMS, DeleteSMSResult>
            deletion;
    private final ReturnDeletedSMS complete = new ReturnDeletedSMS();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteSMSFlow(Mutation<DeleteSMSInput, DeletedSMS> operation) {
        deletion =
                new MutationStep<DeleteSMSRequest, DeleteSMSInput, DeletedSMS, DeleteSMSResult>(
                        CloseSteps.newDeleteSMSStep(
                                        "DeleteSMS",
                                        DeleteSMSRequest.class,
                                        new StepAnnotations(
                                                "close", "Close", "Delete the selected Close SMS."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteSMSInput(input.smsId))
                                .branch("deleted", ReturnDeletedSMS.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteSMS";
    }

    @Override
    public StepList<DeleteSMSRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedSMS implements Step<DeleteSMSResult> {
        @Override
        public Class<DeleteSMSResult> getInputType() {
            return DeleteSMSResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteSMSResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
