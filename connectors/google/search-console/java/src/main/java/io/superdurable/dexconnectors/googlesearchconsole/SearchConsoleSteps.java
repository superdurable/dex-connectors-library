// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Query Step factories for Google Search Console. */
public final class SearchConsoleSteps {
    private SearchConsoleSteps() {}

    /** Typed SitesPage result with its selected branch, receipt and failure. */
    public static final class SitesPageResult extends QueryResult<SitesPage> {
        /** Restore the persisted Google Search Console result. */
        @JsonCreator
        public SitesPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SitesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the listSites Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSitesInput, SitesPage, SitesPageResult> newListSitesStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListSitesInput, SitesPage> operation,
                    ConnectionRef connection,
                    Function<I, ListSitesInput> mapInput) {
        if (!"google-search-console".equals(connection.getProvider()))
            throw new IllegalArgumentException(
                    "Google Search Console requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SitesPageResult::new);
    }

    /** Typed Site result with its selected branch, receipt and failure. */
    public static final class SiteResult extends QueryResult<Site> {
        /** Restore the persisted Google Search Console result. */
        @JsonCreator
        public SiteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Site value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the getSite Query Step with its Google connection, input mapper and branch targets.
     */
    public static <I> QueryStep.ConfigBuilder<I, GetSiteInput, Site, SiteResult> newGetSiteStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetSiteInput, Site> operation,
            ConnectionRef connection,
            Function<I, GetSiteInput> mapInput) {
        if (!"google-search-console".equals(connection.getProvider()))
            throw new IllegalArgumentException(
                    "Google Search Console requires a Google connection");
        return QueryStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, SiteResult::new);
    }

    /** Typed SearchAnalyticsResult result with its selected branch, receipt and failure. */
    public static final class SearchAnalyticsResultResult
            extends QueryResult<SearchAnalyticsResult> {
        /** Restore the persisted Google Search Console result. */
        @JsonCreator
        public SearchAnalyticsResultResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SearchAnalyticsResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the querySearchAnalytics Query Step with its Google connection, input mapper and
     * branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            QuerySearchAnalyticsInput,
                            SearchAnalyticsResult,
                            SearchAnalyticsResultResult>
                    newQuerySearchAnalyticsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QuerySearchAnalyticsInput, SearchAnalyticsResult> operation,
                            ConnectionRef connection,
                            Function<I, QuerySearchAnalyticsInput> mapInput) {
        if (!"google-search-console".equals(connection.getProvider()))
            throw new IllegalArgumentException(
                    "Google Search Console requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchAnalyticsResultResult::new);
    }

    /** Typed SitemapsPage result with its selected branch, receipt and failure. */
    public static final class SitemapsPageResult extends QueryResult<SitemapsPage> {
        /** Restore the persisted Google Search Console result. */
        @JsonCreator
        public SitemapsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SitemapsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the listSitemaps Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSitemapsInput, SitemapsPage, SitemapsPageResult>
                    newListSitemapsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSitemapsInput, SitemapsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListSitemapsInput> mapInput) {
        if (!"google-search-console".equals(connection.getProvider()))
            throw new IllegalArgumentException(
                    "Google Search Console requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SitemapsPageResult::new);
    }

    /** Typed Sitemap result with its selected branch, receipt and failure. */
    public static final class SitemapResult extends QueryResult<Sitemap> {
        /** Restore the persisted Google Search Console result. */
        @JsonCreator
        public SitemapResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Sitemap value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the getSitemap Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSitemapInput, Sitemap, SitemapResult> newGetSitemapStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetSitemapInput, Sitemap> operation,
                    ConnectionRef connection,
                    Function<I, GetSitemapInput> mapInput) {
        if (!"google-search-console".equals(connection.getProvider()))
            throw new IllegalArgumentException(
                    "Google Search Console requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SitemapResult::new);
    }

    /** Typed URLInspectionResult result with its selected branch, receipt and failure. */
    public static final class URLInspectionResultResult extends QueryResult<URLInspectionResult> {
        /** Restore the persisted Google Search Console result. */
        @JsonCreator
        public URLInspectionResultResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") URLInspectionResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the inspectURL Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, InspectURLInput, URLInspectionResult, URLInspectionResultResult>
                    newInspectURLStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<InspectURLInput, URLInspectionResult> operation,
                            ConnectionRef connection,
                            Function<I, InspectURLInput> mapInput) {
        if (!"google-search-console".equals(connection.getProvider()))
            throw new IllegalArgumentException(
                    "Google Search Console requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                URLInspectionResultResult::new);
    }
}
