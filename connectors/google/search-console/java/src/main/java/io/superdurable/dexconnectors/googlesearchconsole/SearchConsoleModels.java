// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Inputs and projected results for Google Search Console queries. */
public final class SearchConsoleModels {
    private SearchConsoleModels() {}

    /** ListSitesInput requests properties visible to the connected Google user. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize
    public static final class ListSitesInput {
        /** Construct the ListSitesInput wire value. */
        @JsonCreator
        public ListSitesInput() {}
    }

    /** Site describes one Search Console property and the user's permission. */
    public static final class Site {
        /** SiteURL is a URL-prefix property or a sc-domain property identifier. */
        public final String siteUrl;

        /** PermissionLevel is the Google-issued permission for this user. */
        public final String permissionLevel;

        /** Construct the Site wire value. */
        @JsonCreator
        public Site(
                @JsonProperty("siteUrl") String siteUrl,
                @JsonProperty("permissionLevel") String permissionLevel) {
            this.siteUrl = siteUrl == null ? "" : siteUrl;
            this.permissionLevel = permissionLevel == null ? "" : permissionLevel;
        }
    }

    /** SitesPage contains the bounded set returned by Search Console. */
    public static final class SitesPage {
        /** Sites are the accessible Search Console properties. */
        public final List<Site> sites;

        /** Construct the SitesPage wire value. */
        @JsonCreator
        public SitesPage(@JsonProperty("sites") List<Site> sites) {
            this.sites =
                    sites == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(sites));
        }
    }

    /** GetSiteInput selects one accessible Search Console property. */
    public static final class GetSiteInput {
        /** SiteURL is the exact URL-prefix or sc-domain property identifier. */
        public final String siteUrl;

        /** Construct the GetSiteInput wire value. */
        @JsonCreator
        public GetSiteInput(@JsonProperty("siteUrl") String siteUrl) {
            this.siteUrl = siteUrl == null ? "" : siteUrl;
        }
    }

    /** QuerySearchAnalyticsInput selects search traffic rows for one date range. */
    public static final class QuerySearchAnalyticsInput {
        /** SiteURL is the exact property identifier from Search Console. */
        public final String siteUrl;

        /** StartDate is the inclusive YYYY-MM-DD Pacific date. */
        public final String startDate;

        /** EndDate is the inclusive YYYY-MM-DD Pacific date. */
        public final String endDate;

        /** Dimensions group rows, for example date, query, page, country, or device. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<String> dimensions;

        /** SearchType selects web, image, video, news, discover, or googleNews; blank uses web. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String type;

        /** RowLimit is 1 through 25000; zero uses Google's default. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long rowLimit;

        /** StartRow is the non-negative zero-based pagination offset. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long startRow;

        /** Construct the QuerySearchAnalyticsInput wire value. */
        @JsonCreator
        public QuerySearchAnalyticsInput(
                @JsonProperty("siteUrl") String siteUrl,
                @JsonProperty("startDate") String startDate,
                @JsonProperty("endDate") String endDate,
                @JsonProperty("dimensions") List<String> dimensions,
                @JsonProperty("type") String type,
                @JsonProperty("rowLimit") long rowLimit,
                @JsonProperty("startRow") long startRow) {
            this.siteUrl = siteUrl == null ? "" : siteUrl;
            this.startDate = startDate == null ? "" : startDate;
            this.endDate = endDate == null ? "" : endDate;
            this.dimensions =
                    dimensions == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(dimensions));
            this.type = type == null ? "" : type;
            this.rowLimit = rowLimit;
            this.startRow = startRow;
        }
    }

    /** SearchAnalyticsRow is one group of search performance metrics. */
    public static final class SearchAnalyticsRow {
        /** Keys contain dimension values in request order. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<String> keys;

        /** Clicks counts search result clicks. */
        public final double clicks;

        /** Impressions counts search result impressions. */
        public final double impressions;

        /** CTR is clicks divided by impressions. */
        public final double ctr;

        /** Position is the average search result position. */
        public final double position;

        /** Construct the SearchAnalyticsRow wire value. */
        @JsonCreator
        public SearchAnalyticsRow(
                @JsonProperty("keys") List<String> keys,
                @JsonProperty("clicks") double clicks,
                @JsonProperty("impressions") double impressions,
                @JsonProperty("ctr") double ctr,
                @JsonProperty("position") double position) {
            this.keys =
                    keys == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(keys));
            this.clicks = clicks;
            this.impressions = impressions;
            this.ctr = ctr;
            this.position = position;
        }
    }

    /** SearchAnalyticsResult contains one bounded set of performance rows. */
    public static final class SearchAnalyticsResult {
        /** Rows are grouped search performance metrics. */
        public final List<SearchAnalyticsRow> rows;

        /** ResponseAggregationType identifies Google's aggregation mode. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String responseAggregationType;

        /** Construct the SearchAnalyticsResult wire value. */
        @JsonCreator
        public SearchAnalyticsResult(
                @JsonProperty("rows") List<SearchAnalyticsRow> rows,
                @JsonProperty("responseAggregationType") String responseAggregationType) {
            this.rows =
                    rows == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(rows));
            this.responseAggregationType =
                    responseAggregationType == null ? "" : responseAggregationType;
        }
    }

    /** Sitemap is a submitted sitemap's status metadata. */
    public static final class Sitemap {
        /** Path is the submitted sitemap URL. */
        public final String path;

        /** Type is Google's sitemap type. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String type;

        /** LastSubmitted is the provider's submission timestamp. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String lastSubmitted;

        /** LastDownloaded is the provider's last download timestamp. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String lastDownloaded;

        /** IsPending indicates Google has not yet processed it. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean isPending;

        /** IsSitemapsIndex indicates the sitemap is an index. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean isSitemapsIndex;

        /** Errors is the number of processing errors. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Long errors;

        /** Warnings is the number of processing warnings. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Long warnings;

        /** Construct the Sitemap wire value. */
        @JsonCreator
        public Sitemap(
                @JsonProperty("path") String path,
                @JsonProperty("type") String type,
                @JsonProperty("lastSubmitted") String lastSubmitted,
                @JsonProperty("lastDownloaded") String lastDownloaded,
                @JsonProperty("isPending") boolean isPending,
                @JsonProperty("isSitemapsIndex") boolean isSitemapsIndex,
                @JsonProperty("errors") Long errors,
                @JsonProperty("warnings") Long warnings) {
            this.path = path == null ? "" : path;
            this.type = type == null ? "" : type;
            this.lastSubmitted = lastSubmitted == null ? "" : lastSubmitted;
            this.lastDownloaded = lastDownloaded == null ? "" : lastDownloaded;
            this.isPending = isPending;
            this.isSitemapsIndex = isSitemapsIndex;
            this.errors = errors;
            this.warnings = warnings;
        }
    }

    /** SitemapsPage contains the returned sitemaps for one property. */
    public static final class SitemapsPage {
        /** Sitemaps are the submitted sitemaps. */
        public final List<Sitemap> sitemaps;

        /** Construct the SitemapsPage wire value. */
        @JsonCreator
        public SitemapsPage(@JsonProperty("sitemaps") List<Sitemap> sitemaps) {
            this.sitemaps =
                    sitemaps == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(sitemaps));
        }
    }

    /** ListSitemapsInput selects a property's sitemaps. */
    public static final class ListSitemapsInput {
        /** SiteURL is the exact Search Console property identifier. */
        public final String siteUrl;

        /** SitemapIndex optionally filters to children of this sitemap index URL. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String sitemapIndex;

        /** Construct the ListSitemapsInput wire value. */
        @JsonCreator
        public ListSitemapsInput(
                @JsonProperty("siteUrl") String siteUrl,
                @JsonProperty("sitemapIndex") String sitemapIndex) {
            this.siteUrl = siteUrl == null ? "" : siteUrl;
            this.sitemapIndex = sitemapIndex == null ? "" : sitemapIndex;
        }
    }

    /** GetSitemapInput selects one submitted sitemap. */
    public static final class GetSitemapInput {
        /** SiteURL is the exact Search Console property identifier. */
        public final String siteUrl;

        /** FeedPath is the full submitted sitemap URL. */
        public final String feedPath;

        /** Construct the GetSitemapInput wire value. */
        @JsonCreator
        public GetSitemapInput(
                @JsonProperty("siteUrl") String siteUrl,
                @JsonProperty("feedPath") String feedPath) {
            this.siteUrl = siteUrl == null ? "" : siteUrl;
            this.feedPath = feedPath == null ? "" : feedPath;
        }
    }

    /** InspectURLInput selects a page in one Search Console property. */
    public static final class InspectURLInput {
        /** SiteURL is the exact Search Console property identifier. */
        public final String siteUrl;

        /** InspectionURL is the full page URL under that property. */
        public final String inspectionUrl;

        /** LanguageCode is an optional BCP-47 translation language; blank uses English. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String languageCode;

        /** Construct the InspectURLInput wire value. */
        @JsonCreator
        public InspectURLInput(
                @JsonProperty("siteUrl") String siteUrl,
                @JsonProperty("inspectionUrl") String inspectionUrl,
                @JsonProperty("languageCode") String languageCode) {
            this.siteUrl = siteUrl == null ? "" : siteUrl;
            this.inspectionUrl = inspectionUrl == null ? "" : inspectionUrl;
            this.languageCode = languageCode == null ? "" : languageCode;
        }
    }

    /** IndexStatusResult is Google's indexed status for one page URL. */
    public static final class IndexStatusResult {
        /** Verdict summarizes whether the URL is indexed. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String verdict;

        /** CoverageState describes Google's coverage result. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String coverageState;

        /** IndexingState describes indexing allowance. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String indexingState;

        /** PageFetchState describes Google's fetch result. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String pageFetchState;

        /** LastCrawlTime is the provider's last crawl timestamp. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String lastCrawlTime;

        /** GoogleCanonical is Google's selected canonical URL. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String googleCanonical;

        /** UserCanonical is the site's declared canonical URL. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String userCanonical;

        /** Construct the IndexStatusResult wire value. */
        @JsonCreator
        public IndexStatusResult(
                @JsonProperty("verdict") String verdict,
                @JsonProperty("coverageState") String coverageState,
                @JsonProperty("indexingState") String indexingState,
                @JsonProperty("pageFetchState") String pageFetchState,
                @JsonProperty("lastCrawlTime") String lastCrawlTime,
                @JsonProperty("googleCanonical") String googleCanonical,
                @JsonProperty("userCanonical") String userCanonical) {
            this.verdict = verdict == null ? "" : verdict;
            this.coverageState = coverageState == null ? "" : coverageState;
            this.indexingState = indexingState == null ? "" : indexingState;
            this.pageFetchState = pageFetchState == null ? "" : pageFetchState;
            this.lastCrawlTime = lastCrawlTime == null ? "" : lastCrawlTime;
            this.googleCanonical = googleCanonical == null ? "" : googleCanonical;
            this.userCanonical = userCanonical == null ? "" : userCanonical;
        }
    }

    /** URLInspectionResult contains Google's index status for a page. */
    public static final class URLInspectionResult {
        /** IndexStatusResult is the indexed status, when available. */
        public final IndexStatusResult indexStatusResult;

        /** Construct the URLInspectionResult wire value. */
        @JsonCreator
        public URLInspectionResult(
                @JsonProperty("indexStatusResult") IndexStatusResult indexStatusResult) {
            this.indexStatusResult = indexStatusResult;
        }
    }
}
