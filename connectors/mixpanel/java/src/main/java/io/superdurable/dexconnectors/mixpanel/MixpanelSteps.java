// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Mixpanel. */
public final class MixpanelSteps {
    private MixpanelSteps() {}

    /** Concrete Dex Step input for a TrackEvent result. */
    public static final class TrackEventResult extends MutationResult<EventImportResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public TrackEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventImportResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the TrackEvent mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, TrackEventInput, EventImportResult, TrackEventResult>
                    newTrackEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<TrackEventInput, EventImportResult> operation,
                            ConnectionRef connection,
                            Function<I, TrackEventInput> mapInput) {
        if (!"mixpanel".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mixpanel connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TrackEventResult::new);
    }

    /** Concrete Dex Step input for a ExportEvents result. */
    public static final class ExportEventsResult extends QueryResult<ExportedEvents> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ExportEventsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ExportedEvents value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ExportEvents query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ExportEventsInput, ExportedEvents, ExportEventsResult>
                    newExportEventsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ExportEventsInput, ExportedEvents> operation,
                            ConnectionRef connection,
                            Function<I, ExportEventsInput> mapInput) {
        if (!"mixpanel".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mixpanel connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ExportEventsResult::new);
    }

    /** Concrete Dex Step input for a QueryProfiles result. */
    public static final class QueryProfilesResult extends QueryResult<QueriedProfiles> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public QueryProfilesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") QueriedProfiles value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QueryProfiles query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, QueryProfilesInput, QueriedProfiles, QueryProfilesResult>
                    newQueryProfilesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QueryProfilesInput, QueriedProfiles> operation,
                            ConnectionRef connection,
                            Function<I, QueryProfilesInput> mapInput) {
        if (!"mixpanel".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mixpanel connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                QueryProfilesResult::new);
    }

    /** Concrete Dex Step input for a ListSavedCohorts result. */
    public static final class ListSavedCohortsResult extends QueryResult<SavedCohorts> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListSavedCohortsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SavedCohorts value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListSavedCohorts query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSavedCohortsInput, SavedCohorts, ListSavedCohortsResult>
                    newListSavedCohortsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSavedCohortsInput, SavedCohorts> operation,
                            ConnectionRef connection,
                            Function<I, ListSavedCohortsInput> mapInput) {
        if (!"mixpanel".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mixpanel connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSavedCohortsResult::new);
    }
}
