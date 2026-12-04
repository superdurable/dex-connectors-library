// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;
import java.util.function.Function;

/** Bind Pinterest reads to a caller-owned transport and renewable OAuth credential source. */
public final class PinterestClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private final CredentialProvider<PinterestCredentials> credentials;
    private final ManifestCredentialRefreshDriver<PinterestCredentials> refresh;
    private final String endpoint;
    private final ProviderHttpTransport transport;
    private final long maximumBytes;

    /**
     * Bind an HTTPS or loopback API root, a positive byte limit, and the transport shared with
     * token renewal.
     */
    public PinterestClient(
            CredentialProvider<PinterestCredentials> credentials,
            String endpoint,
            ProviderHttpTransport transport,
            long maximumBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.endpoint = ProviderHttp.validateBaseUrl(endpoint);
        this.transport = Objects.requireNonNull(transport);
        if (maximumBytes <= 0)
            throw new IllegalArgumentException("Pinterest response limit must be positive");
        this.maximumBytes = maximumBytes;
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Pinterest",
                        AUTHORIZATION,
                        PinterestCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /**
     * Load the named Pinterest connection and use a bounded HTTP client with the configured
     * timeout.
     */
    public static PinterestClient fromProject(LoadedProject project, String name) {
        return bind(project, name, null);
    }

    /** Load the same connection with a caller-supplied API and OAuth transport. */
    public static PinterestClient fromProject(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        return bind(project, name, Objects.requireNonNull(transport));
    }

    private static PinterestClient bind(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!"pinterest".equals(entry.getConnectorId())
                    || !name.equals(entry.getConnectionName())) continue;
            if (selected != null || !"pinterest".equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid Pinterest project connection");
            selected = entry;
        }
        if (selected == null)
            throw new IllegalArgumentException("Missing Pinterest project connection");
        String endpoint = "https://api.pinterest.com";
        long timeout = 15000000000L, maximum = 2097152L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Pinterest endpoint");
                    if (!value.textValue().isEmpty()) endpoint = value.textValue();
                    break;
                case "timeout":
                    timeout = timeoutNanos(value, timeout);
                    break;
                case "maxResponseBytes":
                    maximum = positiveSetting(value, maximum);
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Pinterest setting");
            }
        }
        ProviderHttpTransport http =
                transport != null
                        ? transport
                        : new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                endpoint.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS);
        return new PinterestClient(
                PinterestCredentials.fromProject(project, name), endpoint, http, maximum);
    }

    private static final java.util.regex.Pattern DURATION_PART =
            java.util.regex.Pattern.compile(
                    "([0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(ns|us|µs|μs|ms|s|m|h)");

    private static long timeoutNanos(JsonNode value, long fallback) {
        if (!value.isTextual()) return positiveSetting(value, fallback);
        String source = value.textValue();
        if (source.isEmpty() || source.equals("0") || source.equals("+0")) return fallback;
        java.util.regex.Matcher parts = DURATION_PART.matcher(source);
        long nanos = 0;
        int offset = source.startsWith("+") ? 1 : 0;
        if (offset == source.length())
            throw new IllegalArgumentException("Invalid Pinterest timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt())
                    throw new IllegalArgumentException("Invalid Pinterest timeout");
                long scale;
                switch (parts.group(2)) {
                    case "h":
                        scale = 3600000000000L;
                        break;
                    case "m":
                        scale = 60000000000L;
                        break;
                    case "s":
                        scale = 1000000000L;
                        break;
                    case "ms":
                        scale = 1000000;
                        break;
                    case "ns":
                        scale = 1;
                        break;
                    default:
                        scale = 1000;
                }
                long component =
                        new java.math.BigDecimal(parts.group(1))
                                .multiply(java.math.BigDecimal.valueOf(scale))
                                .toBigInteger()
                                .longValueExact();
                nanos = Math.addExact(nanos, component);
                offset = parts.end();
            }
        } catch (ArithmeticException overflow) {
            throw new IllegalArgumentException("Invalid Pinterest timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Pinterest numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Bind the getBoard Query to this connection. */
    public Query<GetBoardInput, Board> getBoard() {
        return new ResourceQuery<>(
                "getBoard",
                Board.class,
                input -> "/boards/" + id(input.boardId),
                (input, document) -> board(document));
    }

    /** Bind the getPin Query to this connection. */
    public Query<GetPinInput, Pin> getPin() {
        return new ResourceQuery<>(
                "getPin",
                Pin.class,
                input -> "/pins/" + id(input.pinId),
                (input, document) -> pin(document));
    }

    /** Bind the listBoards Query to this connection. */
    public Query<ListBoardsInput, BoardsPage> listBoards() {
        return new ResourceQuery<>(
                "listBoards",
                BoardsPage.class,
                input -> "/boards" + pageQuery(input.pageSize, input.bookmark),
                (input, document) ->
                        new BoardsPage(
                                page(document, input.pageSize, PinterestClient::board),
                                cursor(document)));
    }

    /** Bind the listBoardPins Query to this connection. */
    public Query<ListBoardPinsInput, PinsPage> listBoardPins() {
        return new ResourceQuery<>(
                "listBoardPins",
                PinsPage.class,
                input ->
                        "/boards/"
                                + id(input.boardId)
                                + "/pins"
                                + pageQuery(input.pageSize, input.bookmark),
                (input, document) ->
                        new PinsPage(
                                page(document, input.pageSize, PinterestClient::pin),
                                cursor(document)));
    }

    /** Bind the listBoardSections Query to this connection. */
    public Query<ListBoardSectionsInput, BoardSectionsPage> listBoardSections() {
        return new ResourceQuery<>(
                "listBoardSections",
                BoardSectionsPage.class,
                input ->
                        "/boards/"
                                + id(input.boardId)
                                + "/sections"
                                + pageQuery(input.pageSize, input.bookmark),
                (input, document) ->
                        new BoardSectionsPage(
                                page(document, input.pageSize, PinterestClient::section),
                                cursor(document)));
    }

    /** Bind the listBoardSectionPins Query to this connection. */
    public Query<ListBoardSectionPinsInput, PinsPage> listBoardSectionPins() {
        return new ResourceQuery<>(
                "listBoardSectionPins",
                PinsPage.class,
                input ->
                        "/boards/"
                                + id(input.boardId)
                                + "/sections/"
                                + id(input.sectionId)
                                + "/pins"
                                + pageQuery(input.pageSize, input.bookmark),
                (input, document) ->
                        new PinsPage(
                                page(document, input.pageSize, PinterestClient::pin),
                                cursor(document)));
    }

    /** Bind the listPins Query to this connection. */
    public Query<ListPinsInput, PinsPage> listPins() {
        return new ResourceQuery<>(
                "listPins",
                PinsPage.class,
                input -> "/pins" + pageQuery(input.pageSize, input.bookmark),
                (input, document) ->
                        new PinsPage(
                                page(document, input.pageSize, PinterestClient::pin),
                                cursor(document)));
    }

    private static String id(String value) {
        if (value == null || !value.matches("[0-9]{1,32}"))
            throw new IllegalArgumentException("Invalid Pinterest ID");
        return value;
    }

    private static String bookmark(String value) {
        if (value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 4096
                || value.indexOf('\r') >= 0
                || value.indexOf('\n') >= 0)
            throw new IllegalArgumentException("Invalid Pinterest bookmark");
        return value;
    }

    private static String pageQuery(long size, String cursor) {
        if (size < 0 || size > 250)
            throw new IllegalArgumentException("Invalid Pinterest page size");
        Map<String, List<String>> params = new TreeMap<>();
        if (!cursor.isEmpty()) params.put("bookmark", Collections.singletonList(bookmark(cursor)));
        params.put("page_size", Collections.singletonList(Long.toString(size == 0 ? 25 : size)));
        return "?" + ProviderHttp.encodeQueryValues(params);
    }

    private static String text(JsonNode document, String name, boolean optional) {
        JsonNode field = document.path(name);
        if (optional && (field.isNull() || field.isMissingNode())) return "";
        if (!field.isTextual() || (!optional && field.textValue().isEmpty()))
            throw new IllegalArgumentException("Invalid Pinterest field");
        return field.textValue();
    }

    private static String cursor(JsonNode document) {
        return bookmark(text(document, "bookmark", true));
    }

    private static Board board(JsonNode node) {
        return new Board(id(text(node, "id", false)), text(node, "name", false));
    }

    private static BoardSection section(JsonNode node) {
        return new BoardSection(id(text(node, "id", false)), text(node, "name", false));
    }

    private static Pin pin(JsonNode node) {
        return new Pin(
                id(text(node, "id", false)),
                id(text(node, "board_id", false)),
                text(node, "title", true));
    }

    private static <T> List<T> page(JsonNode document, long size, Function<JsonNode, T> decode) {
        JsonNode items = document.path("items");
        if (!items.isArray() || items.size() > (size == 0 ? 25 : size))
            throw new IllegalArgumentException("Invalid Pinterest page");
        List<T> entries = new ArrayList<>(items.size());
        for (JsonNode item : items) entries.add(decode.apply(item));
        return entries;
    }

    private static boolean containsSecret(JsonNode document, PinterestCredentials keys) {
        if (document.isTextual()) return keys.containsSecret(document.textValue());
        for (JsonNode child : document) if (containsSecret(child, keys)) return true;
        return false;
    }

    private final class ResourceQuery<I, O> implements Query<I, O> {
        private final String operation;
        private final QueryDefinition definition;
        private final Function<I, String> target;
        private final java.util.function.BiFunction<I, JsonNode, O> decode;
        private final O empty;

        ResourceQuery(
                String operation,
                Class<O> type,
                Function<I, String> target,
                java.util.function.BiFunction<I, JsonNode, O> decode) {
            this.operation = operation;
            this.target = target;
            this.decode = decode;
            try {
                this.definition =
                        JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
                this.definition.validate();
                this.empty = JSON.treeToValue(JSON.createObjectNode(), type);
            } catch (IOException malformed) {
                throw new IllegalStateException("Invalid Pinterest operation binding", malformed);
            }
        }

        public QueryDefinition definition() {
            return definition;
        }

        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path;
            try {
                if (input == null) throw new IllegalArgumentException();
                path = target.apply(input);
            } catch (IllegalArgumentException invalid) {
                return branch(
                        "defect", FailureKind.VALIDATION, "Pinterest resource input is invalid");
            }
            PinterestCredentials keys;
            try {
                keys = Credentials.resolveCredential(credentials, call, refresh);
            } catch (ReauthorizationRequiredException
                    | CredentialBrokerRejectedException terminal) {
                return branch(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Pinterest credentials require reauthorization");
            } catch (IOException | RuntimeException unavailable) {
                return retry(
                        FailureKind.TRANSPORT,
                        "Pinterest credential refresh failed",
                        Duration.ZERO);
            }
            if (keys == null || !keys.hasAccess())
                return branch(
                        "defect", FailureKind.AUTHENTICATION, "Invalid Pinterest credentials");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", endpoint + "/v5" + path)
                            .header("Authorization", "Bearer " + keys.accessToken.reveal())
                            .header("Accept", "application/json")
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                byte[] body = null;
                FailureKind readError = null;
                try {
                    body = response.readBoundedBody(maximumBytes);
                } catch (BodyTooLargeException tooLarge) {
                    readError = FailureKind.RESPONSE_TOO_LARGE;
                } catch (IOException interrupted) {
                    readError = FailureKind.TRANSPORT;
                }
                if (body != null
                        && keys.containsSecret(
                                new String(body, java.nio.charset.StandardCharsets.UTF_8)))
                    return branch(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "Pinterest returned credential material");
                if (status == 429 || status == 408 || status >= 500)
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            "Pinterest temporarily unavailable",
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                if (status == 404 && operation.startsWith("get"))
                    return branch(
                            "notFound", FailureKind.NOT_FOUND, "Pinterest resource not found");
                if (status != 200)
                    return branch(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Pinterest rejected the request");
                if (readError == FailureKind.RESPONSE_TOO_LARGE)
                    return branch(
                            "invalidResponse",
                            readError,
                            "Pinterest response exceeds the configured limit");
                if (readError != null)
                    return retry(readError, "Pinterest response was interrupted", Duration.ZERO);
                try {
                    JsonNode document = JSON.readTree(body);
                    if (document == null || !document.isObject())
                        throw new IllegalArgumentException();
                    if (containsSecret(document, keys))
                        return branch(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "Pinterest returned credential material");
                    return QueryAttempt.branch(
                            operation.startsWith("get") ? "found" : "listed",
                            decode.apply(input, document),
                            Receipt.empty());
                } catch (IOException | IllegalArgumentException invalid) {
                    return branch(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Pinterest returned invalid resource metadata");
                }
            } catch (IOException | AddressRefusalException unavailable) {
                return retry(FailureKind.TRANSPORT, "Pinterest request failed", Duration.ZERO);
            }
        }

        private QueryAttempt<O> branch(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "pinterest", operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "pinterest", operation, message), delay);
        }
    }

    private static JsonNode resource(String name) {
        try (InputStream stream =
                PinterestClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/pinterest/" + name)) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Pinterest manifest resource", invalid);
        }
    }
}
