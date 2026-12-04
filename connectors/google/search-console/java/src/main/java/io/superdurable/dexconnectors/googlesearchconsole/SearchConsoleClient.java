// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.Function;

/** Reads Search Console resources using per-attempt renewable Google credentials. */
public final class SearchConsoleClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String PROVIDER = "google-search-console";
    private static final String SITES_ORIGIN = "https://www.googleapis.com",
            INSPECTION_ORIGIN = "https://searchconsole.googleapis.com";
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private final String baseUrl, inspectionBaseUrl;
    private final long limit;
    private final CredentialProvider<SearchConsoleCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final ManifestCredentialRefreshDriver<SearchConsoleCredentials> refresh;

    /**
     * Bind both API origins and the byte limit. Empty origins and a zero limit select manifest
     * defaults.
     */
    public SearchConsoleClient(
            String baseUrl,
            String inspectionBaseUrl,
            long maxResponseBytes,
            CredentialProvider<SearchConsoleCredentials> credentials,
            ProviderHttpTransport transport) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? SITES_ORIGIN : baseUrl);
        this.inspectionBaseUrl =
                ProviderHttp.validateBaseUrl(
                        inspectionBaseUrl.isEmpty() ? INSPECTION_ORIGIN : inspectionBaseUrl);
        require(maxResponseBytes >= 0);
        limit = maxResponseBytes == 0 ? 1048576 : maxResponseBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Google Search Console",
                        resource("refresh-authorization.json"),
                        SearchConsoleCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /**
     * Load both API origins, request timeout and refreshable credentials from the named Dex Web
     * connection.
     */
    public static SearchConsoleClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration entry =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                c ->
                                        PROVIDER.equals(c.getConnectorId())
                                                && name.equals(c.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Google Search Console connection missing"));
        require(PROVIDER.equals(entry.getProvider()));
        String sitesOrigin = SITES_ORIGIN, inspectionOrigin = INSPECTION_ORIGIN;
        long limit = 0, timeout = 0;
        Iterator<Map.Entry<String, JsonNode>> fields = entry.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    require(value.isTextual());
                    sitesOrigin = value.textValue();
                    break;
                case "inspectionBaseUrl":
                    require(value.isTextual());
                    inspectionOrigin = value.textValue();
                    break;
                case "timeout":
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    require(
                            value.isIntegralNumber()
                                    && value.canConvertToLong()
                                    && value.longValue() >= 0);
                    if (field.getKey().equals("timeout")) timeout = value.longValue();
                    else limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Google Search Console setting");
            }
        }
        AddressPolicy policy =
                sitesOrigin.startsWith("http://") || inspectionOrigin.startsWith("http://")
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new SearchConsoleClient(
                sitesOrigin,
                inspectionOrigin,
                limit,
                SearchConsoleCredentials.fromProject(project, name),
                new ProviderHttpClient(
                        timeout == 0 ? Duration.ofSeconds(15) : Duration.ofNanos(timeout), policy));
    }

    /** List accessible properties with the connected account's permissions. */
    public Query<ListSitesInput, SitesPage> listSites() {
        return new Read<>(
                "listSites",
                "listed",
                new SitesPage(null),
                input ->
                        new Request<>(
                                baseUrl + "/webmasters/v3/sites",
                                null,
                                node -> {
                                    JsonNode entries = array(node, "siteEntry");
                                    require(entries.size() <= 1000);
                                    List<Site> sites = new ArrayList<>();
                                    for (JsonNode entry : entries) sites.add(site(entry));
                                    return new SitesPage(sites);
                                }));
    }

    /** Read the connected account's permission for one property. */
    public Query<GetSiteInput, Site> getSite() {
        return new Read<>(
                "getSite",
                "found",
                new Site("", ""),
                input ->
                        new Request<>(
                                sitePath(input.siteUrl),
                                null,
                                node -> {
                                    Site result = site(node);
                                    require(result.siteUrl.equals(input.siteUrl));
                                    return result;
                                }));
    }

    private static Site site(JsonNode node) {
        String property = text(node, "siteUrl"), level = text(node, "permissionLevel");
        require(
                !property.isEmpty()
                        && Arrays.asList(
                                        "siteOwner",
                                        "siteFullUser",
                                        "siteRestrictedUser",
                                        "siteUnverifiedUser")
                                .contains(level));
        return new Site(property, level);
    }

    private static boolean validUrl(String value) {
        URI uri = URI.create(value);
        return ("https".equalsIgnoreCase(uri.getScheme())
                        || "http".equalsIgnoreCase(uri.getScheme()))
                && uri.getRawAuthority() != null
                && !uri.getRawAuthority().isEmpty()
                && uri.getRawUserInfo() == null
                && !uri.getRawAuthority().contains("@")
                && (uri.getRawQuery() == null || uri.getRawQuery().isEmpty())
                && (uri.getRawFragment() == null || uri.getRawFragment().isEmpty());
    }

    private String sitePath(String value) {
        require(
                value.matches("sc-domain:[A-Za-z0-9][A-Za-z0-9.-]{1,252}")
                        || (value.endsWith("/") && validUrl(value)));
        return baseUrl + "/webmasters/v3/sites/" + pathSegment(value);
    }

    private static String formEncode(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
        } catch (java.io.UnsupportedEncodingException e) {
            throw new IllegalStateException(e);
        }
    }

    private static String pathSegment(String value) {
        return formEncode(value)
                .replace("+", "%20")
                .replace("%3A", ":")
                .replace("%40", "@")
                .replace("%24", "$")
                .replace("%26", "&")
                .replace("%2B", "+")
                .replace("%3D", "=");
    }

    /** Read grouped search performance metrics across an inclusive date range. */
    public Query<QuerySearchAnalyticsInput, SearchAnalyticsResult> querySearchAnalytics() {
        return new Read<>(
                "querySearchAnalytics",
                "queried",
                new SearchAnalyticsResult(null, ""),
                input -> {
                    String path = sitePath(input.siteUrl);
                    require(
                            input.startDate.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")
                                    && input.endDate.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")
                                    && !LocalDate.parse(input.endDate)
                                            .isBefore(LocalDate.parse(input.startDate)));
                    require(input.rowLimit >= 0 && input.rowLimit <= 25000 && input.startRow >= 0);
                    require(
                            Arrays.asList(
                                            "",
                                            "web",
                                            "image",
                                            "video",
                                            "news",
                                            "discover",
                                            "googleNews",
                                            "webMultimodal")
                                    .contains(input.type));
                    require(
                            new HashSet<>(input.dimensions).size() == input.dimensions.size()
                                    && Arrays.asList(
                                                    "date",
                                                    "hour",
                                                    "query",
                                                    "page",
                                                    "country",
                                                    "device",
                                                    "searchAppearance",
                                                    "brandedClassification")
                                            .containsAll(input.dimensions));
                    ObjectNode body = JSON.valueToTree(input);
                    body.remove("siteUrl");
                    return new Request<>(
                            path + "/searchAnalytics/query",
                            body,
                            node -> {
                                JsonNode rows = array(node, "rows");
                                require(rows.size() <= 25000);
                                List<SearchAnalyticsRow> result = new ArrayList<>();
                                for (JsonNode row : rows) {
                                    List<String> keys = new ArrayList<>();
                                    for (JsonNode key : array(row, "keys")) {
                                        require(key.isTextual());
                                        keys.add(key.textValue());
                                    }
                                    double ctr = metric(row, "ctr");
                                    require(ctr <= 1);
                                    result.add(
                                            new SearchAnalyticsRow(
                                                    keys,
                                                    metric(row, "clicks"),
                                                    metric(row, "impressions"),
                                                    ctr,
                                                    metric(row, "position")));
                                }
                                return new SearchAnalyticsResult(
                                        result, text(node, "responseAggregationType"));
                            });
                });
    }

    private static double metric(JsonNode node, String key) {
        JsonNode value = field(node, key);
        if (value.isNull() || value.isMissingNode()) return 0;
        require(
                value.isNumber()
                        && Double.isFinite(value.doubleValue())
                        && value.doubleValue() >= 0);
        return value.doubleValue();
    }

    /** List submitted sitemaps for a property, optionally filtering by index. */
    public Query<ListSitemapsInput, SitemapsPage> listSitemaps() {
        return new Read<>(
                "listSitemaps",
                "listed",
                new SitemapsPage(null),
                input -> {
                    String path = sitePath(input.siteUrl) + "/sitemaps";
                    if (!input.sitemapIndex.isEmpty()) {
                        require(validUrl(input.sitemapIndex));
                        path += "?sitemapIndex=" + formEncode(input.sitemapIndex);
                    }
                    return new Request<>(
                            path,
                            null,
                            node -> {
                                JsonNode entries = array(node, "sitemap");
                                require(entries.size() <= 10000);
                                List<Sitemap> maps = new ArrayList<>();
                                for (JsonNode entry : entries) maps.add(sitemap(entry));
                                return new SitemapsPage(maps);
                            });
                });
    }

    /** Read processing metadata for one submitted sitemap. */
    public Query<GetSitemapInput, Sitemap> getSitemap() {
        return new Read<>(
                "getSitemap",
                "found",
                new Sitemap("", "", "", "", false, false, null, null),
                input -> {
                    require(validUrl(input.feedPath));
                    return new Request<>(
                            sitePath(input.siteUrl) + "/sitemaps/" + pathSegment(input.feedPath),
                            null,
                            node -> {
                                Sitemap record = sitemap(node);
                                require(record.path.equals(input.feedPath));
                                return record;
                            });
                });
    }

    private static Sitemap sitemap(JsonNode node) {
        String path = text(node, "path");
        require(validUrl(path));
        return new Sitemap(
                path,
                text(node, "type"),
                text(node, "lastSubmitted"),
                text(node, "lastDownloaded"),
                flag(node, "isPending"),
                flag(node, "isSitemapsIndex"),
                count(node, "errors"),
                count(node, "warnings"));
    }

    private static boolean flag(JsonNode node, String name) {
        JsonNode value = field(node, name);
        if (value.isNull() || value.isMissingNode()) return false;
        require(value.isBoolean());
        return value.booleanValue();
    }

    private static Long count(JsonNode node, String name) {
        JsonNode value = field(node, name);
        if (value.isNull() || value.isMissingNode()) return null;
        if (value.isIntegralNumber()) {
            require(value.canConvertToLong() && value.longValue() >= 0);
            return value.longValue();
        }
        require(value.isTextual() && value.textValue().matches("-?0|[1-9][0-9]{0,18}"));
        return Long.valueOf(value.textValue());
    }

    /** Inspect the indexed version of a page using the URL Inspection endpoint. */
    public Query<InspectURLInput, URLInspectionResult> inspectURL() {
        return new Read<>(
                "inspectURL",
                "inspected",
                new URLInspectionResult(new IndexStatusResult("", "", "", "", "", "", "")),
                input -> {
                    sitePath(input.siteUrl);
                    require(validUrl(input.inspectionUrl));
                    require(
                            input.languageCode.isEmpty()
                                    || input.languageCode.matches(
                                            "[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*"));
                    return new Request<>(
                            inspectionBaseUrl + "/v1/urlInspection/index:inspect",
                            JSON.valueToTree(input),
                            node -> {
                                JsonNode status =
                                        field(field(node, "inspectionResult"), "indexStatusResult");
                                String verdict = text(status, "verdict");
                                require(!verdict.isEmpty());
                                return new URLInspectionResult(
                                        new IndexStatusResult(
                                                verdict,
                                                text(status, "coverageState"),
                                                text(status, "indexingState"),
                                                text(status, "pageFetchState"),
                                                text(status, "lastCrawlTime"),
                                                text(status, "googleCanonical"),
                                                text(status, "userCanonical")));
                            });
                });
    }

    private static JsonNode field(JsonNode node, String key) {
        require(node != null && (node.isObject() || node.isNull()));
        JsonNode found = MissingNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> fields = node.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> f = fields.next();
            if (f.getKey().equalsIgnoreCase(key)) found = f.getValue();
        }
        return found;
    }

    private static JsonNode array(JsonNode node, String key) {
        JsonNode value = field(node, key);
        if (value.isNull() || value.isMissingNode()) return JSON.createArrayNode();
        require(value.isArray());
        return value;
    }

    private static String text(JsonNode node, String key) {
        JsonNode value = field(node, key);
        if (value.isNull() || value.isMissingNode()) return "";
        require(value.isTextual());
        return value.textValue();
    }

    private static boolean containsCredential(byte[] body, String token) {
        String wire = new String(body, java.nio.charset.StandardCharsets.UTF_8);
        if (token.isEmpty()) return false;
        if (wire.contains(token)) return true;
        if (wire.indexOf('\\') < 0) return false;
        try (com.fasterxml.jackson.core.JsonParser fields = JSON.getFactory().createParser(wire)) {
            com.fasterxml.jackson.core.JsonToken field;
            while ((field = fields.nextToken()) != null) {
                if ((field == com.fasterxml.jackson.core.JsonToken.FIELD_NAME
                                || field == com.fasterxml.jackson.core.JsonToken.VALUE_STRING)
                        && fields.getText().contains(token)) return true;
            }
        } catch (IOException ignored) {
            // The operation classifies malformed provider JSON.
        }
        return false;
    }

    private static void require(boolean valid) {
        if (!valid) throw new IllegalArgumentException("Invalid Search Console field");
    }

    private static JsonNode resource(String name) {
        try (InputStream input =
                SearchConsoleClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/google/search-console/" + name)) {
            return JSON.readTree(Objects.requireNonNull(input));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Search Console package", e);
        }
    }

    private static final class Request<O> {
        final String url;
        final ObjectNode body;
        final Function<JsonNode, O> decode;

        Request(String url, ObjectNode body, Function<JsonNode, O> decode) {
            this.url = url;
            this.body = body;
            this.decode = decode;
        }
    }

    private final class Read<I, O> implements Query<I, O> {
        final String operation, branch;
        final O empty;
        final QueryDefinition definition;
        final Function<I, Request<O>> select;

        Read(String operation, String branch, O empty, Function<I, Request<O>> select) {
            this.operation = operation;
            this.branch = branch;
            this.empty = empty;
            this.select = select;
            definition = JSON.convertValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
        }

        public QueryDefinition definition() {
            return definition;
        }

        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            Request<O> selected;
            try {
                require(input != null);
                selected = select.apply(input);
            } catch (IllegalArgumentException | DateTimeException invalid) {
                return failed(
                        "defect", FailureKind.VALIDATION, "Invalid Search Console query input");
            }
            SearchConsoleCredentials keys;
            try {
                keys = Credentials.resolveCredential(credentials, call, refresh);
            } catch (ReauthorizationRequiredException invalid) {
                return authFailure();
            } catch (IOException | RuntimeException e) {
                return retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
            if (keys == null
                    || !keys.hasAccessCredential()
                    || !ProviderHttp.isHeaderSafeCredential(keys.accessToken.reveal()))
                return authFailure();
            ProviderHttpRequest.Builder builder =
                    ProviderHttpRequest.newBuilder(
                                    selected.body == null ? "GET" : "POST", selected.url)
                            .header("Accept", "application/json")
                            .header("User-Agent", "Dex Connector (https://superdurable.io)")
                            .header("Authorization", "Bearer " + keys.accessToken.reveal());
            if (selected.body != null)
                builder.header("Content-Type", "application/json")
                        .body(selected.body.toString().getBytes(StandardCharsets.UTF_8));
            try (ProviderHttpResponse response = transport.send(builder.build())) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                byte[] body = null;
                boolean oversized = false;
                try {
                    body = response.readBoundedBody(limit);
                } catch (BodyTooLargeException large) {
                    oversized = true;
                } catch (IOException interrupted) {
                    /* Classify the HTTP status before an interrupted body. */
                }
                if (body != null
                        && (containsCredential(body, keys.accessToken.reveal())
                                || containsCredential(
                                        body,
                                        SearchConsoleCredentials.FIELDS.readCredentialField(
                                                keys, "refresh_token"))
                                || containsCredential(
                                        body,
                                        SearchConsoleCredentials.FIELDS.readCredentialField(
                                                keys, "oauth_client_secret"))))
                    return authFailure();
                if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
                if (operation.equals("listSites") && status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Google rejected HTTP " + status);
                if (oversized)
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Google response exceeded the configured limit");
                if (body == null) return retry(FailureKind.TRANSPORT, Duration.ZERO);
                if (status == 404 && !operation.equals("listSites"))
                    return failed(
                            "notFound", FailureKind.NOT_FOUND, "Google did not find the resource");
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Google rejected HTTP " + status);
                try {
                    return QueryAttempt.branch(
                            branch, selected.decode.apply(JSON.readTree(body)), Receipt.empty());
                } catch (IOException | IllegalArgumentException invalid) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Google returned invalid Search Console metadata");
                }
            } catch (IOException e) {
                return retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
        }

        private QueryAttempt<O> authFailure() {
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Google Search Console credentials unavailable");
        }

        private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(
                            kind,
                            PROVIDER,
                            operation.equals("listSites") ? operation : "read",
                            message));
        }

        private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
            return QueryAttempt.retry(
                    new Failure(kind, PROVIDER, operation, "Google Search Console request failed"),
                    delay);
        }
    }
}
