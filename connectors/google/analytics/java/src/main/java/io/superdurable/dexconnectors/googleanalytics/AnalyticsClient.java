// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.Function;

/** Reads GA4 Data and Admin resources using per-attempt renewable Google credentials. */
public final class AnalyticsClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String PROVIDER = "google-analytics-4";
    private static final String DATA = "https://analyticsdata.googleapis.com",
            ADMIN = "https://analyticsadmin.googleapis.com";
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private final String dataBaseUrl, adminBaseUrl;
    private final long limit;
    private final CredentialProvider<AnalyticsCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final ManifestCredentialRefreshDriver<AnalyticsCredentials> refresh;

    /**
     * Bind both API origins and the byte limit. Empty origins and a zero limit select manifest
     * defaults.
     */
    public AnalyticsClient(
            String dataBaseUrl,
            String adminBaseUrl,
            long maxResponseBytes,
            CredentialProvider<AnalyticsCredentials> credentials,
            ProviderHttpTransport transport) {
        this.dataBaseUrl = ProviderHttp.validateBaseUrl(dataBaseUrl.isEmpty() ? DATA : dataBaseUrl);
        this.adminBaseUrl =
                ProviderHttp.validateBaseUrl(adminBaseUrl.isEmpty() ? ADMIN : adminBaseUrl);
        require(maxResponseBytes >= 0);
        limit = maxResponseBytes == 0 ? 2097152 : maxResponseBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Google Analytics 4",
                        resource("refresh-authorization.json"),
                        AnalyticsCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /**
     * Load both API origins, request timeout and refreshable credentials from the named Dex Web
     * connection.
     */
    public static AnalyticsClient fromProject(LoadedProject project, String name) {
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
                                                "Google Analytics connection missing"));
        require(PROVIDER.equals(entry.getProvider()));
        String data = DATA, admin = ADMIN;
        long limit = 0, timeout = 0;
        Iterator<Map.Entry<String, JsonNode>> fields = entry.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "dataBaseUrl":
                    require(value.isTextual());
                    data = value.textValue();
                    break;
                case "adminBaseUrl":
                    require(value.isTextual());
                    admin = value.textValue();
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
                    throw new IllegalArgumentException("Unknown Google Analytics setting");
            }
        }
        AddressPolicy policy =
                data.startsWith("http://") || admin.startsWith("http://")
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new AnalyticsClient(
                data,
                admin,
                limit,
                AnalyticsCredentials.fromProject(project, name),
                new ProviderHttpClient(
                        timeout == 0 ? Duration.ofSeconds(15) : Duration.ofNanos(timeout), policy));
    }

    /** Run a paginated report for an inclusive date range. */
    public Query<RunReportInput, ReportPage> runReport() {
        return new Read<>(
                "runReport",
                "reported",
                new ReportPage(null, 0),
                input -> {
                    require(
                            input.startDate.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")
                                    && input.endDate.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"));
                    require(
                            !LocalDate.parse(input.endDate)
                                    .isBefore(LocalDate.parse(input.startDate)));
                    require(input.offset >= 0 && input.offset <= 1000000000);
                    ObjectNode body = reportBody(input.dimensions, input.metrics, input.limit);
                    body.putArray("dateRanges")
                            .addObject()
                            .put("startDate", input.startDate)
                            .put("endDate", input.endDate);
                    body.put("offset", Long.toString(input.offset));
                    return report(
                            input.propertyId,
                            "runReport",
                            body,
                            input.dimensions.size(),
                            input.metrics.size(),
                            input.limit);
                });
    }

    /** Request realtime metrics from one inclusive minute range. */
    public Query<RunRealtimeReportInput, ReportPage> runRealtimeReport() {
        return new Read<>(
                "runRealtimeReport",
                "reported",
                new ReportPage(null, 0),
                input -> {
                    require(
                            input.startMinutesAgo <= 29
                                    && input.endMinutesAgo >= 0
                                    && input.endMinutesAgo <= input.startMinutesAgo);
                    ObjectNode body = reportBody(input.dimensions, input.metrics, input.limit);
                    body.putArray("minuteRanges")
                            .addObject()
                            .put(
                                    "startMinutesAgo",
                                    input.startMinutesAgo == 0 ? 29 : input.startMinutesAgo)
                            .put("endMinutesAgo", input.endMinutesAgo);
                    return report(
                            input.propertyId,
                            "runRealtimeReport",
                            body,
                            input.dimensions.size(),
                            input.metrics.size(),
                            input.limit);
                });
    }

    /** Read the name, time zone and currency of one property. */
    public Query<GetPropertyInput, Property> getProperty() {
        return new Read<>(
                "getProperty",
                "found",
                new Property("", "", "", ""),
                input -> {
                    String path = propertyPath(input.propertyId);
                    return new Request<>(
                            adminBaseUrl + "/v1beta/" + path,
                            null,
                            node -> {
                                Property p = property(node);
                                require(p.name.equals(path) && !p.timeZone.isEmpty());
                                return p;
                            });
                });
    }

    /** List one account's property IDs and display metadata. */
    public Query<ListPropertiesInput, PropertiesPage> listProperties() {
        return new Read<>(
                "listProperties",
                "listed",
                new PropertiesPage(null, ""),
                input -> {
                    requireId(input.accountId);
                    return new Request<>(
                            adminBaseUrl
                                    + "/v1beta/properties?filter=parent%3Aaccounts%2F"
                                    + input.accountId
                                    + "&"
                                    + pageQuery(input.pageSize, input.pageToken),
                            null,
                            node -> {
                                List<Property> values = new ArrayList<>();
                                for (JsonNode item : items(node, "properties", input.pageSize))
                                    values.add(property(item));
                                return new PropertiesPage(values, nextToken(node));
                            });
                });
    }

    /** List one page of stream identities for a property. */
    public Query<ListDataStreamsInput, DataStreamsPage> listDataStreams() {
        return new Read<>(
                "listDataStreams",
                "listed",
                new DataStreamsPage(null, ""),
                input -> {
                    String path = propertyPath(input.propertyId) + "/dataStreams";
                    return new Request<>(
                            adminBaseUrl
                                    + "/v1beta/"
                                    + path
                                    + "?"
                                    + pageQuery(input.pageSize, input.pageToken),
                            null,
                            node -> {
                                List<DataStream> values = new ArrayList<>();
                                for (JsonNode item : items(node, "dataStreams", input.pageSize)) {
                                    String name = text(item, "name"),
                                            display = text(item, "displayName"),
                                            type = text(item, "type");
                                    require(
                                            name.startsWith(path + "/")
                                                    && !display.isEmpty()
                                                    && !type.isEmpty());
                                    values.add(new DataStream(name, display, type));
                                }
                                return new DataStreamsPage(values, nextToken(node));
                            });
                });
    }

    /** List audience identities and descriptions for one property. */
    public Query<ListAudiencesInput, AudiencesPage> listAudiences() {
        return new Read<>(
                "listAudiences",
                "listed",
                new AudiencesPage(null, ""),
                input -> {
                    String path = propertyPath(input.propertyId) + "/audiences";
                    return new Request<>(
                            adminBaseUrl
                                    + "/v1alpha/"
                                    + path
                                    + "?"
                                    + pageQuery(input.pageSize, input.pageToken),
                            null,
                            node -> {
                                List<Audience> values = new ArrayList<>();
                                for (JsonNode item : items(node, "audiences", input.pageSize)) {
                                    String name = text(item, "name"),
                                            display = text(item, "displayName");
                                    require(name.startsWith(path + "/") && !display.isEmpty());
                                    values.add(
                                            new Audience(name, display, text(item, "description")));
                                }
                                return new AudiencesPage(values, nextToken(node));
                            });
                });
    }

    private Request<ReportPage> report(
            String id,
            String operation,
            ObjectNode body,
            int dimensions,
            int metrics,
            long requested) {
        return new Request<>(
                dataBaseUrl + "/v1beta/" + propertyPath(id) + ":" + operation,
                body,
                node -> {
                    JsonNode rows = array(node, "rows");
                    require(rows.size() <= (requested == 0 ? 100 : requested));
                    JsonNode count = field(node, "rowCount");
                    long total = count.isMissingNode() ? 0 : Long.parseLong(count.asText());
                    require(total >= 0);
                    List<ReportRow> projected = new ArrayList<>();
                    for (JsonNode row : rows)
                        projected.add(
                                new ReportRow(
                                        columns(row, "dimensionValues", dimensions),
                                        columns(row, "metricValues", metrics)));
                    return new ReportPage(projected, total);
                });
    }

    private static List<String> columns(JsonNode row, String key, int expected) {
        JsonNode cells = array(row, key);
        require(cells.size() == expected);
        List<String> values = new ArrayList<>();
        for (JsonNode cell : cells) values.add(text(cell, "value"));
        return values;
    }

    private static ObjectNode reportBody(
            List<String> dimensions, List<String> metrics, long limit) {
        require(
                dimensions.size() <= 9
                        && !metrics.isEmpty()
                        && metrics.size() <= 10
                        && limit >= 0
                        && limit <= 10000);
        ObjectNode body =
                JSON.createObjectNode().put("limit", Long.toString(limit == 0 ? 100 : limit));
        addNames(body.putArray("dimensions"), dimensions);
        addNames(body.putArray("metrics"), metrics);
        return body;
    }

    private static void addNames(ArrayNode array, List<String> names) {
        for (String name : names) {
            require(name != null && name.matches("[A-Za-z][A-Za-z0-9_:]{0,127}"));
            array.addObject().put("name", name);
        }
    }

    private static String propertyPath(String id) {
        requireId(id);
        return "properties/" + id;
    }

    private static void requireId(String id) {
        require(id.matches("[0-9]{1,30}"));
    }

    private static Property property(JsonNode item) {
        String name = text(item, "name"), display = text(item, "displayName");
        require(name.startsWith("properties/") && !display.isEmpty());
        return new Property(name, display, text(item, "timeZone"), text(item, "currencyCode"));
    }

    private static String pageQuery(long size, String token) {
        require(
                size >= 0
                        && size <= 200
                        && token.getBytes(StandardCharsets.UTF_8).length <= 4096
                        && !token.contains("\r")
                        && !token.contains("\n"));
        String query = "pageSize=" + (size == 0 ? 50 : size);
        try {
            return token.isEmpty()
                    ? query
                    : query
                            + "&pageToken="
                            + URLEncoder.encode(token, "UTF-8")
                                    .replace("*", "%2A")
                                    .replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private static JsonNode items(JsonNode node, String name, long size) {
        JsonNode entries = array(node, name);
        require(entries.size() <= (size == 0 ? 50 : size));
        return entries;
    }

    private static String nextToken(JsonNode node) {
        String token = text(node, "nextPageToken");
        require(token.getBytes(StandardCharsets.UTF_8).length <= 4096);
        return token;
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

    private static boolean containsAccessToken(byte[] body, String token) {
        String wire = new String(body, java.nio.charset.StandardCharsets.UTF_8);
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
        if (!valid) throw new IllegalArgumentException("Invalid GA4 field");
    }

    private static JsonNode resource(String name) {
        try (InputStream input =
                AnalyticsClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/google/analytics/" + name)) {
            return JSON.readTree(Objects.requireNonNull(input));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid GA4 package", e);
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
                return failed("defect", FailureKind.VALIDATION, "Invalid GA4 query input");
            }
            AnalyticsCredentials keys;
            try {
                keys = Credentials.resolveCredential(credentials, call, refresh);
            } catch (ReauthorizationRequiredException invalid) {
                return authFailure();
            } catch (IOException | RuntimeException e) {
                return retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
            if (keys == null
                    || !keys.hasRequiredFields()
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
                if (body != null && containsAccessToken(body, keys.accessToken.reveal()))
                    return authFailure();
                if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
                if (status == 404 && operation.equals("getProperty"))
                    return failed(
                            "notFound", FailureKind.NOT_FOUND, "Google did not find the property");
                if (status != 200)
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
                try {
                    return QueryAttempt.branch(
                            branch, selected.decode.apply(JSON.readTree(body)), Receipt.empty());
                } catch (IOException | IllegalArgumentException invalid) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Google returned invalid GA4 metadata");
                }
            } catch (IOException e) {
                return retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
        }

        private QueryAttempt<O> authFailure() {
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Google Analytics credentials unavailable");
        }

        private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, PROVIDER, operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
            return QueryAttempt.retry(
                    new Failure(kind, PROVIDER, operation, "Google Analytics request failed"),
                    delay);
        }
    }
}
