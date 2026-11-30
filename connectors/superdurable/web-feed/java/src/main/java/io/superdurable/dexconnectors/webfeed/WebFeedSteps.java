// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Web Feeds Query Step factories. */
public final class WebFeedSteps {
    private WebFeedSteps() {}

    /** Concrete Dex Step input for a ReadFeed result. */
    public static final class ReadFeedResult extends QueryResult<Feed> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ReadFeedResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Feed value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ReadFeed query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ReadFeedInput, Feed, ReadFeedResult> newReadFeedStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ReadFeedInput, Feed> operation,
                    ConnectionRef connection,
                    Function<I, ReadFeedInput> mapInput) {
        if (!"web-feed".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Web Feeds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReadFeedResult::new);
    }

    /** Concrete Dex Step input for a DiscoverFeeds result. */
    public static final class DiscoverFeedsResult extends QueryResult<DiscoveredFeeds> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DiscoverFeedsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DiscoveredFeeds value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DiscoverFeeds query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, DiscoverFeedsInput, DiscoveredFeeds, DiscoverFeedsResult>
                    newDiscoverFeedsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<DiscoverFeedsInput, DiscoveredFeeds> operation,
                            ConnectionRef connection,
                            Function<I, DiscoverFeedsInput> mapInput) {
        if (!"web-feed".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Web Feeds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DiscoverFeedsResult::new);
    }

    /** Concrete Dex Step input for a ReadSitemap result. */
    public static final class ReadSitemapResult extends QueryResult<Sitemap> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ReadSitemapResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Sitemap value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ReadSitemap query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ReadSitemapInput, Sitemap, ReadSitemapResult>
                    newReadSitemapStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ReadSitemapInput, Sitemap> operation,
                            ConnectionRef connection,
                            Function<I, ReadSitemapInput> mapInput) {
        if (!"web-feed".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Web Feeds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReadSitemapResult::new);
    }

    /** Concrete Dex Step input for a ReadPageMetadata result. */
    public static final class ReadPageMetadataResult extends QueryResult<PageMetadata> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ReadPageMetadataResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PageMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ReadPageMetadata query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ReadPageMetadataInput, PageMetadata, ReadPageMetadataResult>
                    newReadPageMetadataStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ReadPageMetadataInput, PageMetadata> operation,
                            ConnectionRef connection,
                            Function<I, ReadPageMetadataInput> mapInput) {
        if (!"web-feed".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Web Feeds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReadPageMetadataResult::new);
    }

    /** Concrete Dex Step input for a ReadPage result. */
    public static final class ReadPageResult extends QueryResult<Page> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ReadPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Page value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ReadPage query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ReadPageInput, Page, ReadPageResult> newReadPageStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ReadPageInput, Page> operation,
                    ConnectionRef connection,
                    Function<I, ReadPageInput> mapInput) {
        if (!"web-feed".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Web Feeds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReadPageResult::new);
    }
}
