// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GA4 inputs and projected report and Admin API results. */
public final class AnalyticsModels {
    private AnalyticsModels() {}

    /** RunReportInput selects one GA4 report page with up to nine dimensions and ten metrics. */
    public static final class RunReportInput {
        /** PropertyID is the numeric GA4 Property ID from Analytics Admin. */
        public final String propertyId;

        /** StartDate is the inclusive date in YYYY-MM-DD form. */
        public final String startDate;

        /** EndDate is the inclusive date in YYYY-MM-DD form. */
        public final String endDate;

        /** Dimensions are up to nine GA4 Data API dimension names in requested order. */
        public final List<String> dimensions;

        /** Metrics are one to ten GA4 Data API metric names in requested order. */
        public final List<String> metrics;

        /** Limit is the page size from 1 to 10000; zero uses 100. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long limit;

        /** Offset is the zero-based row offset. */
        public final long offset;

        /** Construct the RunReportInput wire value. */
        @JsonCreator
        public RunReportInput(
                @JsonProperty("propertyId") String propertyId,
                @JsonProperty("startDate") String startDate,
                @JsonProperty("endDate") String endDate,
                @JsonProperty("dimensions") List<String> dimensions,
                @JsonProperty("metrics") List<String> metrics,
                @JsonProperty("limit") long limit,
                @JsonProperty("offset") long offset) {
            this.propertyId = propertyId == null ? "" : propertyId;
            this.startDate = startDate == null ? "" : startDate;
            this.endDate = endDate == null ? "" : endDate;
            this.dimensions =
                    dimensions == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(dimensions));
            this.metrics =
                    metrics == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(metrics));
            this.limit = limit;
            this.offset = offset;
        }
    }

    /** ReportRow contains ordered dimension and metric strings from one GA4 row. */
    public static final class ReportRow {
        /** Dimensions match the input dimension order. */
        public final List<String> dimensions;

        /** Metrics match the input metric order. */
        public final List<String> metrics;

        /** Construct the ReportRow wire value. */
        @JsonCreator
        public ReportRow(
                @JsonProperty("dimensions") List<String> dimensions,
                @JsonProperty("metrics") List<String> metrics) {
            this.dimensions =
                    dimensions == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(dimensions));
            this.metrics =
                    metrics == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(metrics));
        }
    }

    /** ReportPage is a bounded GA4 report page and the total matching row count. */
    public static final class ReportPage {
        /** Rows are at most the requested limit. */
        public final List<ReportRow> rows;

        /** RowCount is the total number of matching rows across all pages. */
        public final long rowCount;

        /** Construct the ReportPage wire value. */
        @JsonCreator
        public ReportPage(
                @JsonProperty("rows") List<ReportRow> rows,
                @JsonProperty("rowCount") long rowCount) {
            this.rows =
                    rows == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(rows));
            this.rowCount = rowCount;
        }
    }

    /** GetPropertyInput selects one numeric GA4 property ID. */
    public static final class GetPropertyInput {
        /** PropertyID is the numeric GA4 Property ID from Analytics Admin. */
        public final String propertyId;

        /** Construct the GetPropertyInput wire value. */
        @JsonCreator
        public GetPropertyInput(@JsonProperty("propertyId") String propertyId) {
            this.propertyId = propertyId == null ? "" : propertyId;
        }
    }

    /** Property contains non-secret GA4 property metadata. */
    public static final class Property {
        /** Name is the GA4 resource name, such as properties/123456789. */
        public final String name;

        /** DisplayName is the human-readable name in Analytics Admin. */
        public final String displayName;

        /** TimeZone is the IANA reporting time zone. */
        public final String timeZone;

        /** CurrencyCode is the property's ISO 4217 reporting currency when configured. */
        public final String currencyCode;

        /** Construct the Property wire value. */
        @JsonCreator
        public Property(
                @JsonProperty("name") String name,
                @JsonProperty("displayName") String displayName,
                @JsonProperty("timeZone") String timeZone,
                @JsonProperty("currencyCode") String currencyCode) {
            this.name = name == null ? "" : name;
            this.displayName = displayName == null ? "" : displayName;
            this.timeZone = timeZone == null ? "" : timeZone;
            this.currencyCode = currencyCode == null ? "" : currencyCode;
        }
    }

    /** ListAudiencesInput selects one page of audiences for a numeric property ID. */
    public static final class ListAudiencesInput {
        /** PropertyID is the numeric GA4 Property ID from Analytics Admin. */
        public final String propertyId;

        /** PageSize is from 1 to 200; zero uses 50. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long pageSize;

        /** PageToken is Google's opaque cursor from a prior page. */
        public final String pageToken;

        /** Construct the ListAudiencesInput wire value. */
        @JsonCreator
        public ListAudiencesInput(
                @JsonProperty("propertyId") String propertyId,
                @JsonProperty("pageSize") long pageSize,
                @JsonProperty("pageToken") String pageToken) {
            this.propertyId = propertyId == null ? "" : propertyId;
            this.pageSize = pageSize;
            this.pageToken = pageToken == null ? "" : pageToken;
        }
    }

    /** Audience contains non-secret identity and display metadata. */
    public static final class Audience {
        /** Name is the GA4 audience resource name. */
        public final String name;

        /** DisplayName is the name visible in Analytics Admin. */
        public final String displayName;

        /** Description is the audience description, which may be blank. */
        public final String description;

        /** Construct the Audience wire value. */
        @JsonCreator
        public Audience(
                @JsonProperty("name") String name,
                @JsonProperty("displayName") String displayName,
                @JsonProperty("description") String description) {
            this.name = name == null ? "" : name;
            this.displayName = displayName == null ? "" : displayName;
            this.description = description == null ? "" : description;
        }
    }

    /** AudiencesPage contains one bounded audience page and optional next token. */
    public static final class AudiencesPage {
        /** Audiences are the audience identities on this page. */
        public final List<Audience> audiences;

        /** NextPageToken is Google's opaque cursor; blank means the page is final. */
        public final String nextPageToken;

        /** Construct the AudiencesPage wire value. */
        @JsonCreator
        public AudiencesPage(
                @JsonProperty("audiences") List<Audience> audiences,
                @JsonProperty("nextPageToken") String nextPageToken) {
            this.audiences =
                    audiences == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(audiences));
            this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
        }
    }

    /** RunRealtimeReportInput requests a bounded report over the last 30 minutes. */
    public static final class RunRealtimeReportInput {
        /** PropertyID is the numeric GA4 property ID. */
        public final String propertyId;

        /** Dimensions are up to nine realtime dimension names. */
        public final List<String> dimensions;

        /** Metrics are one to ten realtime metric names. */
        public final List<String> metrics;

        /**
         * StartMinutesAgo is the older inclusive minute, at most 29; zero with EndMinutesAgo zero
         * uses 29.
         */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final int startMinutesAgo;

        /** EndMinutesAgo is the newer inclusive minute, at most StartMinutesAgo. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final int endMinutesAgo;

        /** Limit is the maximum rows, 1 to 10000; zero uses 100. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long limit;

        /** Construct the RunRealtimeReportInput wire value. */
        @JsonCreator
        public RunRealtimeReportInput(
                @JsonProperty("propertyId") String propertyId,
                @JsonProperty("dimensions") List<String> dimensions,
                @JsonProperty("metrics") List<String> metrics,
                @JsonProperty("startMinutesAgo") int startMinutesAgo,
                @JsonProperty("endMinutesAgo") int endMinutesAgo,
                @JsonProperty("limit") long limit) {
            this.propertyId = propertyId == null ? "" : propertyId;
            this.dimensions =
                    dimensions == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(dimensions));
            this.metrics =
                    metrics == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(metrics));
            this.startMinutesAgo = startMinutesAgo;
            this.endMinutesAgo = endMinutesAgo;
            this.limit = limit;
        }
    }

    /** ListPropertiesInput selects one Analytics account and page. */
    public static final class ListPropertiesInput {
        /** AccountID is the numeric Analytics account ID from Admin. */
        public final String accountId;

        /** PageSize is 1 to 200; zero uses 50. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long pageSize;

        /** PageToken is the prior page's opaque cursor; blank starts at the first page. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final String pageToken;

        /** Construct the ListPropertiesInput wire value. */
        @JsonCreator
        public ListPropertiesInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("pageSize") long pageSize,
                @JsonProperty("pageToken") String pageToken) {
            this.accountId = accountId == null ? "" : accountId;
            this.pageSize = pageSize;
            this.pageToken = pageToken == null ? "" : pageToken;
        }
    }

    /** PropertiesPage contains one page of accessible properties. */
    public static final class PropertiesPage {
        /** Properties are property identities and display metadata. */
        public final List<Property> properties;

        /** NextPageToken is Google's opaque cursor; blank ends pagination. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final String nextPageToken;

        /** Construct the PropertiesPage wire value. */
        @JsonCreator
        public PropertiesPage(
                @JsonProperty("properties") List<Property> properties,
                @JsonProperty("nextPageToken") String nextPageToken) {
            this.properties =
                    properties == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(properties));
            this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
        }
    }

    /** ListDataStreamsInput selects one property and stream page. */
    public static final class ListDataStreamsInput {
        /** PropertyID is the numeric GA4 property ID. */
        public final String propertyId;

        /** PageSize is 1 to 200; zero uses 50. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long pageSize;

        /** PageToken is the prior page's opaque cursor; blank starts at the first page. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final String pageToken;

        /** Construct the ListDataStreamsInput wire value. */
        @JsonCreator
        public ListDataStreamsInput(
                @JsonProperty("propertyId") String propertyId,
                @JsonProperty("pageSize") long pageSize,
                @JsonProperty("pageToken") String pageToken) {
            this.propertyId = propertyId == null ? "" : propertyId;
            this.pageSize = pageSize;
            this.pageToken = pageToken == null ? "" : pageToken;
        }
    }

    /** DataStream contains non-secret GA4 stream identity and display metadata. */
    public static final class DataStream {
        /** Name is properties/{property}/dataStreams/{stream}. */
        public final String name;

        /** DisplayName is the stream name in Analytics Admin. */
        public final String displayName;

        /** Type identifies WEB_DATA_STREAM, IOS_APP_DATA_STREAM, or ANDROID_APP_DATA_STREAM. */
        public final String type;

        /** Construct the DataStream wire value. */
        @JsonCreator
        public DataStream(
                @JsonProperty("name") String name,
                @JsonProperty("displayName") String displayName,
                @JsonProperty("type") String type) {
            this.name = name == null ? "" : name;
            this.displayName = displayName == null ? "" : displayName;
            this.type = type == null ? "" : type;
        }
    }

    /** DataStreamsPage contains one page of property data streams. */
    public static final class DataStreamsPage {
        /** DataStreams are returned stream identities. */
        public final List<DataStream> dataStreams;

        /** NextPageToken is Google's opaque cursor; blank ends pagination. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final String nextPageToken;

        /** Construct the DataStreamsPage wire value. */
        @JsonCreator
        public DataStreamsPage(
                @JsonProperty("dataStreams") List<DataStream> dataStreams,
                @JsonProperty("nextPageToken") String nextPageToken) {
            this.dataStreams =
                    dataStreams == null
                            ? Collections.emptyList()
                            : Collections.unmodifiableList(new ArrayList<>(dataStreams));
            this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
        }
    }
}
