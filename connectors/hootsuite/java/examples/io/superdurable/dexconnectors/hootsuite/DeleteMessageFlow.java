// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.hootsuite.DeleteMessageFlow.Request;
import io.superdurable.dexconnectors.hootsuite.HootsuiteSteps.DeleteMessageResult;
import io.superdurable.dexconnectors.sdk.*;

/** Delete one outbound Hootsuite message. */
public final class DeleteMessageFlow implements Flow<Request> {
    /** Input for this Hootsuite operation. */
    public static final class Request {
        /** Decimal message ID returned by scheduling or listing. */
        public String id;
    }

    private final MutationStep<Request, DeleteMessageInput, DeletedMessage, DeleteMessageResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public DeleteMessageFlow(Mutation<DeleteMessageInput, DeletedMessage> operation) {
        read =
                new MutationStep<Request, DeleteMessageInput, DeletedMessage, DeleteMessageResult>(
                        HootsuiteSteps.newDeleteMessageStep(
                                        "DeleteMessage",
                                        Request.class,
                                        new StepAnnotations(
                                                "hootsuite",
                                                "Hootsuite",
                                                "Delete one outbound Hootsuite message."),
                                        operation,
                                        new ConnectionRef("hootsuite", "hootsuite"),
                                        input -> new DeleteMessageInput(input.id))
                                .branch("deleted", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHootsuiteDeleteMessage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:hootsuite group-label:"Hootsuite"
    // dex:explanation text:"Return the Hootsuite deleteMessage result."
    public static final class ReturnResult implements Step<DeleteMessageResult> {
        @Override
        public Class<DeleteMessageResult> getInputType() {
            return DeleteMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
