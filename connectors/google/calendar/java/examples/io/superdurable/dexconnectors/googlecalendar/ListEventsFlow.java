// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import java.util.Optional;

/** List Google Calendar events overlapping a bounded window. */
public final class ListEventsFlow implements Flow<ListEventsFlow.Request> {
    private final Query<ListEventsInput, ListEventsOutput> operation;

    /** Bind the Google Calendar query when registering the Flow. */
    public ListEventsFlow(Query<ListEventsInput, ListEventsOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleCalendarListEvents";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ListEventsStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** ID from Google Calendar or primary. */
        public String calendarId;
        /** Window start as an RFC 3339 timestamp with an explicit offset. */
        public String timeMin;
        /** Window end as an RFC 3339 timestamp within 366 days of the start. */
        public String timeMax;
        /** Optional search text. */
        private Optional<String> query = Optional.empty();

        /** Return the query if supplied. */
        public String getQuery() {
            return query.orElse(null);
        }

        /** Restore the optional query supplied at Flow start. */
        public void setQuery(String value) {
            query = Optional.ofNullable(value);
        }
        /** Optional page size. Blank uses the default. */
        private Optional<Long> pageSize = Optional.empty();

        /** Return the pageSize if supplied. */
        public Long getPageSize() {
            return pageSize.orElse(null);
        }

        /** Restore the optional pageSize supplied at Flow start. */
        public void setPageSize(Long value) {
            pageSize = Optional.ofNullable(value);
        }
        /** Token from the preceding page. Blank starts the list. */
        private Optional<String> pageToken = Optional.empty();

        /** Return the pageToken if supplied. */
        public String getPageToken() {
            return pageToken.orElse(null);
        }

        /** Restore the optional pageToken supplied at Flow start. */
        public void setPageToken(String value) {
            pageToken = Optional.ofNullable(value);
        }
        /** Optional IANA time zone. Blank uses the calendar zone. */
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
    // dex:explanation text:"List Google Calendar events overlapping a bounded window."
    public static final class ListEventsStep implements Step<Request> {
        private final Query<ListEventsInput, ListEventsOutput> operation;

        ListEventsStep(Query<ListEventsInput, ListEventsOutput> operation) {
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
            QueryResult<ListEventsOutput> result = CalendarExampleOperations.read(
                    context, operation, new ListEventsInput(input.calendarId, input.timeMin, input.timeMax, input.getQuery(), input.pageSize.orElse(0L), input.getPageToken(), input.getTimeZone()));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Google Calendar listEvents selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
