// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected contact from Close. */
public final class GetContactFlow implements Flow<GetContactFlow.GetContactRequest> {
    /** Read the selected contact from Close. */
    public static final class GetContactRequest {
        /** ContactID is the Close cont_ identifier. */
        public String contactId;
    }

    private final QueryStep<GetContactRequest, GetContactInput, Contact, GetContactResult> query;
    private final ReturnContact complete = new ReturnContact();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetContactFlow(Query<GetContactInput, Contact> operation) {
        query =
                new QueryStep<GetContactRequest, GetContactInput, Contact, GetContactResult>(
                        CloseSteps.newGetContactStep(
                                        "GetContact",
                                        GetContactRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected contact from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetContactInput(input.contactId))
                                .branch("found", ReturnContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetContact";
    }

    @Override
    public StepList<GetContactRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnContact implements Step<GetContactResult> {
        @Override
        public Class<GetContactResult> getInputType() {
            return GetContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
