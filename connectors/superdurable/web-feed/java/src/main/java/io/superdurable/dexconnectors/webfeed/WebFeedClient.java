// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import static io.superdurable.dexconnectors.webfeed.DocumentText.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;

import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/**
 * Thread-safe public document readers for Web Feeds connections. No provider credentials are
 * required.
 */
public final class WebFeedClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = definitions();
    private final Config config;
    private final Clock clock;
    private final PublicDocuments.Transport transport;

    /** Network and document limits shared by the five Queries. */
    public static final class Config {
        /** Maximum time to obtain and read each HTTP response. */
        public final Duration timeout;

        /** Maximum size of a complete feed, sitemap or page in bytes. */
        public final int maxDocumentBytes;

        /** Maximum HTML prefix in bytes for discovery and metadata reads. */
        public final int maxPageBytes;

        /** Printable User-Agent sent to each site. */
        public final String userAgent;

        /** Use the manifest defaults. */
        public Config() {
            this(
                    Duration.ofSeconds(15),
                    10485760,
                    1048576,
                    "Mozilla/5.0 (compatible; DexWebFeed; +https://connectors.superdurable.io)");
        }

        /** Set the timeout, byte limits and printable HTTP User-Agent. */
        public Config(Duration timeout, int maxDocumentBytes, int maxPageBytes, String userAgent) {
            if (timeout == null
                    || timeout.compareTo(Duration.ofSeconds(1)) < 0
                    || maxDocumentBytes < 1024
                    || maxDocumentBytes > 268435456
                    || maxPageBytes < 1024
                    || maxPageBytes > 67108864
                    || !PublicDocuments.headerSafe(userAgent, 256)
                    || userAgent.isEmpty())
                throw new IllegalArgumentException(
                        "Web Feeds configuration exceeds its allowed bounds");
            this.timeout = timeout;
            this.maxDocumentBytes = maxDocumentBytes;
            this.maxPageBytes = maxPageBytes;
            this.userAgent = userAgent;
        }
    }

    /** Construct a client which checks every resolved address before connecting over HTTPS. */
    public WebFeedClient(Config config) {
        this(
                config,
                Clock.systemUTC(),
                PublicDocuments.transport(Objects.requireNonNull(config).timeout));
    }

    WebFeedClient(Config config, Clock clock, PublicDocuments.Transport transport) {
        this.config = Objects.requireNonNull(config);
        this.clock = Objects.requireNonNull(clock);
        this.transport = Objects.requireNonNull(transport);
    }

    /** Load the named Web Feeds connection and its configuration from a Dex project. */
    public static WebFeedClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration entry =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                it ->
                                        "web-feed".equals(it.getConnectorId())
                                                && name.equals(it.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Web Feeds connection not found"));
        JsonNode fields = entry.getConfiguration();
        Config defaults = new Config();
        Set<String> allowed =
                new HashSet<>(
                        Arrays.asList("timeout", "maxDocumentBytes", "maxPageBytes", "userAgent"));
        fields.fieldNames()
                .forEachRemaining(
                        field -> {
                            if (!allowed.contains(field))
                                throw new IllegalArgumentException(
                                        "Unknown Web Feeds configuration field");
                        });
        JsonNode agent = fields.get("userAgent");
        if (agent != null && !agent.isTextual())
            throw new IllegalArgumentException("Invalid User-Agent");
        return new WebFeedClient(
                new Config(
                        Duration.ofNanos(number(fields, "timeout", defaults.timeout.toNanos())),
                        Math.toIntExact(
                                number(fields, "maxDocumentBytes", defaults.maxDocumentBytes)),
                        Math.toIntExact(number(fields, "maxPageBytes", defaults.maxPageBytes)),
                        agent == null ? defaults.userAgent : agent.asText()));
    }

    private static long number(JsonNode fields, String name, long fallback) {
        JsonNode value = fields.get(name);
        if (value == null) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Expected an integer configuration value");
        return value.longValue();
    }

    private static JsonNode definitions() {
        try (InputStream in =
                WebFeedClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/superdurable/web-feed/operation-definitions.json")) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Web Feeds definitions", e);
        }
    }

    /** Read bounded entries from an RSS, RDF, Atom or JSON feed. */
    public Query<ReadFeedInput, Feed> readFeed() {
        return new Reader<>("readFeed", PublicDocuments.FEED, Feed.class, Feed.empty());
    }

    /** Find alternate feed links in one HTML document. */
    public Query<DiscoverFeedsInput, DiscoveredFeeds> discoverFeeds() {
        return new Reader<>(
                "discoverFeeds",
                PublicDocuments.HEAD,
                DiscoveredFeeds.class,
                DiscoveredFeeds.empty());
    }

    /** Read one sitemap index or filtered page URL set. */
    public Query<ReadSitemapInput, Sitemap> readSitemap() {
        return new Reader<>("readSitemap", PublicDocuments.SITEMAP, Sitemap.class, Sitemap.empty());
    }

    /** Collect canonical links, Open Graph fields and structured article dates. */
    public Query<ReadPageMetadataInput, PageMetadata> readPageMetadata() {
        return new Reader<>(
                "readPageMetadata", PublicDocuments.HEAD, PageMetadata.class, PageMetadata.empty());
    }

    /** Extract the readable body of an HTML or plain-text page. */
    public Query<ReadPageInput, Page> readPage() {
        return new Reader<>("readPage", PublicDocuments.PAGE, Page.class, Page.empty());
    }

    private static void validate(String operation, JsonNode input) throws PublicDocuments.Failure {
        int limit = input.path("limit").asInt(),
                maximum = operation.equals("readSitemap") ? 2000 : 200;
        if (limit < 0 || limit > maximum)
            throw PublicDocuments.defect("The entry limit is outside its allowed range");
        int summary = input.path("maxSummaryCharacters").asInt(),
                characters = input.path("maxTextCharacters").asInt();
        if (summary < 0 || summary > 4000 || characters < 0 || characters > 100000)
            throw PublicDocuments.defect("The requested text length is outside its allowed range");
        String path = text(input, "pathPrefix");
        if ((!path.isEmpty() && !path.startsWith("/"))
                || path.contains("?")
                || path.contains("#")
                || path.getBytes(StandardCharsets.UTF_8).length > 512)
            throw PublicDocuments.defect("Invalid sitemap path prefix");
        String after = text(input, "lastModifiedAfter");
        if (!after.isEmpty())
            try {
                Instant.parse(after);
            } catch (DateTimeException error) {
                throw PublicDocuments.defect("Invalid lastModifiedAfter timestamp");
            }
    }

    private final class Reader<I, O> implements Query<I, O> {
        private final String operation, accept;
        private final Class<O> type;
        private final O empty;
        private final QueryDefinition definition;

        Reader(String operation, String accept, Class<O> type, O empty) {
            this.operation = operation;
            this.accept = accept;
            this.type = type;
            this.empty = empty;
            definition = JSON.convertValue(DEFINITIONS.required(operation), QueryDefinition.class);
        }

        public QueryDefinition definition() {
            return definition;
        }

        public QueryAttempt<O> invoke(Call call, I selection) {
            try {
                if (selection == null)
                    throw PublicDocuments.defect("An operation input is required");
                JsonNode input = JSON.valueToTree(selection);
                URI url = PublicDocuments.target(text(input, "url"));
                validate(operation, input);
                PublicDocuments.Document doc =
                        PublicDocuments.fetch(
                                transport,
                                config,
                                clock,
                                url,
                                accept,
                                text(input, "etag"),
                                text(input, "lastModified"));
                ObjectNode out = JSON.valueToTree(empty);
                out.put("finalUrl", doc.url.toString());
                out.put("fetchedAt", instant(clock.instant()));
                if (!accept.equals(PublicDocuments.HEAD)) {
                    put(out, "etag", doc.etag);
                    put(out, "lastModified", doc.modified);
                }
                if (operation.equals("readPage")) out.put("statusCode", doc.status);
                String branch;
                if (doc.status == 304) branch = "notModified";
                else {
                    branch = operation.equals("discoverFeeds") ? "discovered" : "read";
                    if (operation.equals("readFeed")) FeedDocuments.parse(doc, input, out);
                    else if (operation.equals("readSitemap"))
                        SitemapDocuments.parse(doc, input, out);
                    else HtmlDocuments.parse(operation, doc, input, out);
                }
                return QueryAttempt.branch(branch, JSON.convertValue(out, type), Receipt.empty());
            } catch (PublicDocuments.Failure failure) {
                return failed(failure);
            } catch (AddressRefusalException error) {
                return failed(
                        new PublicDocuments.Failure(
                                "unreachable",
                                FailureKind.VALIDATION,
                                "The URL resolves to a disallowed address: " + error.getReason()));
            } catch (IOException error) {
                return failed(PublicDocuments.transportFailure(error));
            }
        }

        private QueryAttempt<O> failed(PublicDocuments.Failure error) {
            Failure failure = new Failure(error.kind, "web-feed", operation, error.getMessage());
            return "retry".equals(error.branch)
                    ? QueryAttempt.retry(failure, error.delay)
                    : QueryAttempt.branch(error.branch, empty, Receipt.empty(), failure);
        }
    }
}
