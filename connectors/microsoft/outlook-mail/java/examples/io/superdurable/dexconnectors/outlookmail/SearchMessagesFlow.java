// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Search one Outlook Mail folder without changing read state. */
public final class SearchMessagesFlow implements Flow<SearchMessagesFlow.Request> {
    private final Query<SearchMessagesInput, SearchMessagesOutput> operation;

    /** Bind the Outlook Mail query when registering the Flow. */
    public SearchMessagesFlow(Query<SearchMessagesInput, SearchMessagesOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaOutlookMailSearchMessages";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SearchMessagesStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Mail folder ID or well-known name, or blank for inbox. */
        public String folder;

        /** Exact sender SMTP address, or blank for any sender. */
        public String from;

        /** Subject text, or blank for any subject. */
        public String subjectContains;

        /** Inclusive RFC 3339 lower bound. */
        public String receivedAfter;

        /** Exclusive RFC 3339 upper bound. */
        public String receivedBefore;

        /** Whether to include only unread messages. */
        public boolean isUnread;

        /** Page size from one to 50, or zero for ten. */
        public int limit;

        /** Opaque continuation from an earlier search. */
        public String pageCursor;
    }

    // dex:group group-id:outlook-mail group-label:"Outlook Mail"
    // dex:explanation text:"Search one Outlook Mail folder without changing read state."
    public static final class SearchMessagesStep implements Step<Request> {
        private final Query<SearchMessagesInput, SearchMessagesOutput> operation;

        SearchMessagesStep(Query<SearchMessagesInput, SearchMessagesOutput> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return OutlookMailExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<SearchMessagesOutput> result = OutlookMailExampleOperations.read(
                    context, operation, new SearchMessagesInput(input.folder, input.from, input.subjectContains,
                            input.receivedAfter, input.receivedBefore, input.isUnread, input.limit, input.pageCursor));
            if (!"searched".equals(result.getBranch())) {
                return StepDecision.forceFail("Outlook Mail searchMessages selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
