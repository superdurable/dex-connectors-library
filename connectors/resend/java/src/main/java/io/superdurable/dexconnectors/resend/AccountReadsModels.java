// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend AccountReads queries. */
public final class AccountReadsModels {
    private AccountReadsModels() {}

    /** Resend fields for GetDomainClaimInput. */
    public static final class GetDomainClaimInput {
        /** DomainID is the placeholder domain ID. */
        @JsonProperty("domainId")
        public final String domainId;

        /** Construct GetDomainClaimInput from its wire fields. */
        @JsonCreator
        public GetDomainClaimInput(@JsonProperty("domainId") String domainId) {
            this.domainId = domainId == null ? "" : domainId;
        }
    }

    /** Resend fields for DomainClaimRecord. */
    public static final class DomainClaimRecord {
        /** Type is TXT. */
        @JsonProperty("type")
        public final String type;

        /** Name is the DNS record name. */
        @JsonProperty("name")
        public final String name;

        /** Value is the publicly published DNS challenge value. */
        @JsonProperty("value")
        public final String value;

        /** TTL is the DNS time-to-live suggestion. */
        @JsonProperty("ttl")
        public final String ttl;

        /** Construct DomainClaimRecord from its wire fields. */
        @JsonCreator
        public DomainClaimRecord(
                @JsonProperty("type") String type,
                @JsonProperty("name") String name,
                @JsonProperty("value") String value,
                @JsonProperty("ttl") String ttl) {
            this.type = type == null ? "" : type;
            this.name = name == null ? "" : name;
            this.value = value == null ? "" : value;
            this.ttl = ttl == null ? "" : ttl;
        }
    }

    /** Resend fields for DomainClaim. */
    public static final class DomainClaim {
        /** ID is the provider claim ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the claimed DNS domain. */
        @JsonProperty("name")
        public final String name;

        /** Status is the provider claim status. */
        @JsonProperty("status")
        public final String status;

        /** DomainID is the placeholder domain ID. */
        @JsonProperty("domain_id")
        public final String domainId;

        /** Region is the sending region. */
        @JsonProperty("region")
        public final String region;

        /** Record is the public DNS TXT challenge. */
        @JsonProperty("record")
        public final DomainClaimRecord record;

        /** Construct DomainClaim from its wire fields. */
        @JsonCreator
        public DomainClaim(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("status") String status,
                @JsonProperty("domain_id") String domainId,
                @JsonProperty("region") String region,
                @JsonProperty("record") DomainClaimRecord record) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.status = status == null ? "" : status;
            this.domainId = domainId == null ? "" : domainId;
            this.region = region == null ? "" : region;
            this.record = record == null ? new DomainClaimRecord("", "", "", "") : record;
        }
    }

    /** Resend fields for GetLogInput. */
    public static final class GetLogInput {
        /** ID is the log ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetLogInput from its wire fields. */
        @JsonCreator
        public GetLogInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for RequestLog. */
    public static final class RequestLog {
        /** ID is the log ID. */
        @JsonProperty("id")
        public final String id;

        /** CreatedAt is the request timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Endpoint is the called API endpoint. */
        @JsonProperty("endpoint")
        public final String endpoint;

        /** Method is the HTTP verb. */
        @JsonProperty("method")
        public final String method;

        /** ResponseStatus is the HTTP status code. */
        @JsonProperty("response_status")
        public final long responseStatus;

        /** UserAgent identifies the requesting client when available. */
        @JsonProperty("user_agent")
        public final String userAgent;

        /** Construct RequestLog from its wire fields. */
        @JsonCreator
        public RequestLog(
                @JsonProperty("id") String id,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("endpoint") String endpoint,
                @JsonProperty("method") String method,
                @JsonProperty("response_status") long responseStatus,
                @JsonProperty("user_agent") String userAgent) {
            this.id = id == null ? "" : id;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.endpoint = endpoint == null ? "" : endpoint;
            this.method = method == null ? "" : method;
            this.responseStatus = responseStatus;
            this.userAgent = userAgent;
        }
    }

    /** Resend fields for ListLogsInput. */
    public static final class ListLogsInput {
        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive log cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListLogsInput from its wire fields. */
        @JsonCreator
        public ListLogsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for RequestLogPage. */
    public static final class RequestLogPage {
        /** Data contains safe request metadata. */
        @JsonProperty("data")
        public final List<RequestLog> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct RequestLogPage from its wire fields. */
        @JsonCreator
        public RequestLogPage(
                @JsonProperty("data") List<RequestLog> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for ListBroadcastClickedLinksInput. */
    public static final class ListBroadcastClickedLinksInput {
        /** ID is the broadcast ID. */
        @JsonProperty("id")
        public final String id;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive opaque clicked-link cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListBroadcastClickedLinksInput from its wire fields. */
        @JsonCreator
        public ListBroadcastClickedLinksInput(
                @JsonProperty("id") String id,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.id = id == null ? "" : id;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for BroadcastClickedLink. */
    public static final class BroadcastClickedLink {
        /** ID is an opaque pagination cursor. */
        @JsonProperty("id")
        public final String id;

        /** URL is the clicked destination. */
        @JsonProperty("url")
        public final String url;

        /** Clicks is the total click count. */
        @JsonProperty("clicks")
        public final long clicks;

        /** UniqueClicks is the distinct recipient click count. */
        @JsonProperty("unique_clicks")
        public final long uniqueClicks;

        /** Construct BroadcastClickedLink from its wire fields. */
        @JsonCreator
        public BroadcastClickedLink(
                @JsonProperty("id") String id,
                @JsonProperty("url") String url,
                @JsonProperty("clicks") long clicks,
                @JsonProperty("unique_clicks") long uniqueClicks) {
            this.id = id == null ? "" : id;
            this.url = url == null ? "" : url;
            this.clicks = clicks;
            this.uniqueClicks = uniqueClicks;
        }
    }

    /** Resend fields for BroadcastClickedLinkPage. */
    public static final class BroadcastClickedLinkPage {
        /** Data contains clicked-link counts. */
        @JsonProperty("data")
        public final List<BroadcastClickedLink> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct BroadcastClickedLinkPage from its wire fields. */
        @JsonCreator
        public BroadcastClickedLinkPage(
                @JsonProperty("data") List<BroadcastClickedLink> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
