// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dex.Context;
import java.util.List;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import java.util.Optional;

/** Check busy intervals for the requested Google calendars. */
public final class QueryFreeBusyFlow implements Flow<QueryFreeBusyFlow.Request> {
    private final Query<QueryFreeBusyInput, QueryFreeBusyOutput> operation;

    /** Bind the Google Calendar query when registering the Flow. */
    public QueryFreeBusyFlow(Query<QueryFreeBusyInput, QueryFreeBusyOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleCalendarQueryFreeBusy";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new QueryFreeBusyStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** One to fifty distinct calendar IDs from Google Calendar. */
        public List<String> calendarIds;
        /** Window start as an RFC 3339 timestamp with an explicit offset. */
        public String timeMin;
        /** Window end as an RFC 3339 timestamp within 366 days of the start. */
        public String timeMax;
        /** Optional IANA time zone. Blank uses UTC. */
        private Optional<String> timeZone = Optional.empty();

        /** Return the timeZone if supplied. */
        public String getTimeZone() {
            return timeZone.orElse(null);
        }

        /** Restore the optional timeZone supplied at Flow start. */
        public void setTimeZone(String value) {
            timeZone = Optional.ofNullable(value);
        }
    }

    // dex:group group-id:google-calendar group-label:"Google Calendar"
    // dex:explanation text:"Check busy intervals for the requested Google calendars."
    public static final class QueryFreeBusyStep implements Step<Request> {
        private final Query<QueryFreeBusyInput, QueryFreeBusyOutput> operation;

        QueryFreeBusyStep(Query<QueryFreeBusyInput, QueryFreeBusyOutput> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return CalendarExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<QueryFreeBusyOutput> result = CalendarExampleOperations.read(
                    context, operation, new QueryFreeBusyInput(input.calendarIds, input.timeMin, input.timeMax, input.getTimeZone()));
            if (!"queried".equals(result.getBranch())) {
                return StepDecision.forceFail("Google Calendar queryFreeBusy selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
