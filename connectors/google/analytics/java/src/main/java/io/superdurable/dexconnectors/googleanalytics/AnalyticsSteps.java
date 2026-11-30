// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Query Step factories for Google Analytics. */
public final class AnalyticsSteps {
    private AnalyticsSteps() {}

    /** Typed ReportPage result with its selected branch, receipt and failure. */
    public static final class ReportPageResult extends QueryResult<ReportPage> {
        /** Restore the persisted Google Analytics result. */
        @JsonCreator
        public ReportPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ReportPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the runReport Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, RunReportInput, ReportPage, ReportPageResult>
                    newRunReportStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<RunReportInput, ReportPage> operation,
                            ConnectionRef connection,
                            Function<I, RunReportInput> mapInput) {
        if (!"google-analytics-4".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Analytics requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReportPageResult::new);
    }

    /** Typed Property result with its selected branch, receipt and failure. */
    public static final class PropertyResult extends QueryResult<Property> {
        /** Restore the persisted Google Analytics result. */
        @JsonCreator
        public PropertyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Property value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the getProperty Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, GetPropertyInput, Property, PropertyResult>
                    newGetPropertyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetPropertyInput, Property> operation,
                            ConnectionRef connection,
                            Function<I, GetPropertyInput> mapInput) {
        if (!"google-analytics-4".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Analytics requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PropertyResult::new);
    }

    /** Typed AudiencesPage result with its selected branch, receipt and failure. */
    public static final class AudiencesPageResult extends QueryResult<AudiencesPage> {
        /** Restore the persisted Google Analytics result. */
        @JsonCreator
        public AudiencesPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AudiencesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the listAudiences Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListAudiencesInput, AudiencesPage, AudiencesPageResult>
                    newListAudiencesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAudiencesInput, AudiencesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListAudiencesInput> mapInput) {
        if (!"google-analytics-4".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Analytics requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                AudiencesPageResult::new);
    }

    /** Typed PropertiesPage result with its selected branch, receipt and failure. */
    public static final class PropertiesPageResult extends QueryResult<PropertiesPage> {
        /** Restore the persisted Google Analytics result. */
        @JsonCreator
        public PropertiesPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PropertiesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the listProperties Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListPropertiesInput, PropertiesPage, PropertiesPageResult>
                    newListPropertiesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListPropertiesInput, PropertiesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListPropertiesInput> mapInput) {
        if (!"google-analytics-4".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Analytics requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PropertiesPageResult::new);
    }

    /** Typed DataStreamsPage result with its selected branch, receipt and failure. */
    public static final class DataStreamsPageResult extends QueryResult<DataStreamsPage> {
        /** Restore the persisted Google Analytics result. */
        @JsonCreator
        public DataStreamsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DataStreamsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the listDataStreams Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDataStreamsInput, DataStreamsPage, DataStreamsPageResult>
                    newListDataStreamsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDataStreamsInput, DataStreamsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListDataStreamsInput> mapInput) {
        if (!"google-analytics-4".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Analytics requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DataStreamsPageResult::new);
    }

    /**
     * Configure the runRealtimeReport Query Step with its Google connection, input mapper and
     * branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, RunRealtimeReportInput, ReportPage, ReportPageResult>
                    newRunRealtimeReportStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<RunRealtimeReportInput, ReportPage> operation,
                            ConnectionRef connection,
                            Function<I, RunRealtimeReportInput> mapInput) {
        if (!"google-analytics-4".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Analytics requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReportPageResult::new);
    }
}
