// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.BiFunction;
import java.util.function.Function;
import java.util.function.IntPredicate;
import java.util.regex.Pattern;

/** Bind Hootsuite operations to a caller-owned transport and renewable OAuth credential source. */
public final class HootsuiteClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private final CredentialProvider<HootsuiteCredentials> credentials;
    private final ManifestCredentialRefreshDriver<HootsuiteCredentials> refresh;
    private final String endpoint;
    private final ProviderHttpTransport transport;
    private final long maximumBytes;

    /**
     * Bind an HTTPS or loopback API root, a positive byte limit, and the transport shared with
     * token renewal.
     */
    public HootsuiteClient(
            CredentialProvider<HootsuiteCredentials> credentials,
            String endpoint,
            ProviderHttpTransport transport,
            long maximumBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.endpoint = ProviderHttp.validateBaseUrl(endpoint);
        this.transport = Objects.requireNonNull(transport);
        if (maximumBytes <= 0)
            throw new IllegalArgumentException("Hootsuite response limit must be positive");
        this.maximumBytes = maximumBytes;
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Hootsuite",
                        AUTHORIZATION,
                        HootsuiteCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /**
     * Load the named Hootsuite connection and use a bounded HTTP client with the configured
     * timeout.
     */
    public static HootsuiteClient fromProject(LoadedProject project, String name) {
        return bind(project, name, null);
    }

    /** Load the same connection with a caller-supplied API and OAuth transport. */
    public static HootsuiteClient fromProject(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        return bind(project, name, Objects.requireNonNull(transport));
    }

    private static HootsuiteClient bind(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!"hootsuite".equals(entry.getConnectorId())
                    || !name.equals(entry.getConnectionName())) continue;
            if (selected != null || !"hootsuite".equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid Hootsuite project connection");
            selected = entry;
        }
        if (selected == null)
            throw new IllegalArgumentException("Missing Hootsuite project connection");
        String endpoint = "https://platform.hootsuite.com";
        long timeout = 15000000000L, maximum = 1048576L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Hootsuite endpoint");
                    if (!value.textValue().isEmpty()) endpoint = value.textValue();
                    break;
                case "timeout":
                    timeout = timeoutNanos(value, timeout);
                    break;
                case "maxResponseBytes":
                    maximum = positiveSetting(value, maximum);
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Hootsuite setting");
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
        return new HootsuiteClient(
                HootsuiteCredentials.fromProject(project, name), endpoint, http, maximum);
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
            throw new IllegalArgumentException("Invalid Hootsuite timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt())
                    throw new IllegalArgumentException("Invalid Hootsuite timeout");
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
            throw new IllegalArgumentException("Invalid Hootsuite timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Hootsuite numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Bind the outbound message Query to this connection. */
    public Query<GetMessageInput, OutboundMessage> getMessage() {
        return new ResourceQuery<>(
                "getMessage",
                "found",
                new OutboundMessage("", "", "", ""),
                input -> "/v1/messages/" + messageId(input.id),
                HootsuiteClient::message);
    }

    /** Bind the scheduled post page Query to this connection. */
    public Query<ListScheduledPostsInput, ScheduledPostsPage> listScheduledPosts() {
        return new ResourceQuery<>(
                "listScheduledPosts",
                "listed",
                new ScheduledPostsPage(null, ""),
                HootsuiteClient::scheduledPath,
                (input, body) -> scheduledPosts(body));
    }

    /** Bind the connected user's social profile Query to this connection. */
    public Query<ListSocialProfilesInput, SocialProfilesPage> listSocialProfiles() {
        return new ResourceQuery<>(
                "listSocialProfiles",
                "listed",
                new SocialProfilesPage(null),
                input -> "/v1/socialProfiles",
                (input, body) -> socialProfiles(body));
    }

    /** Bind the repeat-safe outbound message deletion to this connection. */
    public Mutation<DeleteMessageInput, DeletedMessage> deleteMessage() {
        return new DeleteMessageOperation(this);
    }

    /** Bind text scheduling with a durable dispatch checkpoint and send cap. */
    public Mutation<SchedulePostInput, ScheduledPostReceipt> schedulePost() {
        return new SchedulePostOperation(this);
    }

    private final class ResourceQuery<I, O> implements Query<I, O> {
        private final String operation;
        private final String successBranch;
        private final QueryDefinition definition;
        private final Function<I, String> target;
        private final BiFunction<I, JsonNode, O> decode;
        private final O empty;

        ResourceQuery(
                String operation,
                String successBranch,
                O empty,
                Function<I, String> target,
                BiFunction<I, JsonNode, O> decode) {
            this.operation = operation;
            this.successBranch = successBranch;
            this.target = target;
            this.decode = decode;
            this.empty = empty;
            try {
                definition =
                        JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
                definition.validate();
            } catch (IOException malformed) {
                throw new IllegalStateException("Invalid Hootsuite Query definition", malformed);
            }
        }

        @Override
        public QueryDefinition definition() {
            return definition;
        }

        @Override
        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path;
            try {
                if (input == null) throw new IllegalArgumentException();
                path = target.apply(input);
            } catch (IllegalArgumentException invalid) {
                return branch("defect", FailureKind.VALIDATION, "Invalid Hootsuite query input");
            }
            HootsuiteCredentials keys;
            try {
                keys = resolveCredentials(call);
            } catch (ReauthorizationRequiredException terminal) {
                return branch(
                        "defect", FailureKind.AUTHENTICATION, "Invalid Hootsuite credentials");
            } catch (IOException unavailable) {
                return retry(
                        FailureKind.TRANSPORT,
                        "Hootsuite credential resolution failed",
                        Duration.ZERO);
            }
            try {
                Exchange exchange = exchange(request("GET", path, keys).build());
                int status = exchange.status;
                if (exchange.reflectsCredential(keys))
                    return branch(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "Hootsuite returned credential material");
                if (status == 429 || status == 408 || status >= 500)
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            "Hootsuite temporarily unavailable",
                            exchange.delay);
                if (status == 404 && "getMessage".equals(operation))
                    return branch(
                            "notFound",
                            FailureKind.PROVIDER_REJECTION,
                            "Hootsuite message not found");
                if (status != 200)
                    return branch(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Hootsuite rejected HTTP " + status);
                if (exchange.readError == FailureKind.RESPONSE_TOO_LARGE)
                    return branch(
                            "invalidResponse",
                            exchange.readError,
                            "Hootsuite response exceeds the configured limit");
                if (exchange.readError != null)
                    return retry(
                            exchange.readError,
                            "Hootsuite response was interrupted",
                            Duration.ZERO);
                try {
                    JsonNode document = JSON.readTree(exchange.body);
                    if (document == null || !document.isObject())
                        throw new IllegalArgumentException();
                    if (containsSecret(document, keys))
                        return branch(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "Hootsuite returned credential material");
                    return QueryAttempt.branch(
                            successBranch, decode.apply(input, document), Receipt.empty());
                } catch (IOException | IllegalArgumentException invalid) {
                    return branch(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Hootsuite returned invalid metadata");
                }
            } catch (IOException | AddressRefusalException unavailable) {
                return retry(FailureKind.TRANSPORT, "Hootsuite request failed", Duration.ZERO);
            }
        }

        private QueryAttempt<O> branch(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "hootsuite", operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "hootsuite", operation, message), delay);
        }
    }

    HootsuiteCredentials resolveCredentials(Call call) throws IOException, InterruptedException {
        HootsuiteCredentials keys;
        try {
            keys = Credentials.resolveCredential(credentials, call, refresh);
        } catch (CredentialBrokerRejectedException
                | ConnectionNotSelectedException
                | ObjectNotFoundException
                | IllegalArgumentException terminal) {
            throw new ReauthorizationRequiredException();
        }
        if (keys == null || !keys.hasAccess()) throw new ReauthorizationRequiredException();
        return keys;
    }

    ProviderHttpRequest.Builder request(String method, String path, HootsuiteCredentials keys) {
        return ProviderHttpRequest.newBuilder(method, endpoint + path)
                .header("Authorization", "Bearer " + keys.accessToken.reveal())
                .header("Accept", "application/json")
                .header("User-Agent", "Dex Connector (https://superdurable.io)");
    }

    Exchange exchange(ProviderHttpRequest request) throws IOException, InterruptedException {
        return exchange(request, status -> false);
    }

    Exchange exchange(ProviderHttpRequest request, IntPredicate skipBody)
            throws IOException, InterruptedException {
        ProviderHttpResponse response = transport.send(request);
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (skipBody.test(status)) {
            response.close();
            return new Exchange(status, delay, null, null);
        }
        try {
            return new Exchange(status, delay, response.readBoundedBody(maximumBytes), null);
        } catch (BodyTooLargeException tooLarge) {
            return new Exchange(status, delay, null, FailureKind.RESPONSE_TOO_LARGE);
        } catch (IOException interrupted) {
            return new Exchange(status, delay, null, FailureKind.TRANSPORT);
        }
    }

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException malformed) {
            throw new IllegalStateException("Invalid Hootsuite Mutation definition", malformed);
        }
    }

    static final class Exchange {
        final int status;
        final Duration delay;
        final byte[] body;
        final FailureKind readError;

        Exchange(int status, Duration delay, byte[] body, FailureKind readError) {
            this.status = status;
            this.delay = delay;
            this.body = body;
            this.readError = readError;
        }

        boolean reflectsCredential(HootsuiteCredentials keys) {
            return body != null && keys.containsSecret(new String(body, StandardCharsets.UTF_8));
        }

        JsonNode objectBody() {
            if (body == null) return null;
            try {
                JsonNode document = JSON.readTree(body);
                return document != null && document.isObject() ? document : null;
            } catch (IOException invalid) {
                return null;
            }
        }
    }

    private static final Pattern MESSAGE_ID = Pattern.compile("[0-9]{1,40}");
    private static final Pattern UTC_TIMESTAMP =
            Pattern.compile(
                    "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{1,2}:[0-9]{2}:[0-9]{2}(?:[.,][0-9]+)?Z");

    static String messageId(String value) {
        if (!MESSAGE_ID.matcher(value).matches())
            throw new IllegalArgumentException("Hootsuite message ID must be decimal");
        return value;
    }

    private static String scheduledPath(ListScheduledPostsInput input) {
        Instant start = utcTime(input.startTime);
        Instant end = utcTime(input.endTime);
        if (start.equals(Instant.parse("0001-01-01T00:00:00Z"))
                || !end.isAfter(start)
                || Duration.between(start, end).compareTo(Duration.ofDays(28)) > 0)
            throw new IllegalArgumentException("Invalid Hootsuite schedule interval");
        Map<String, List<String>> query = new TreeMap<>();
        addFilter(query, "cursor", input.cursor, 4096);
        addFilter(query, "socialProfileIds", input.socialProfileId, 40);
        query.put("endTime", Collections.singletonList(input.endTime));
        query.put("limit", Collections.singletonList("100"));
        query.put("startTime", Collections.singletonList(input.startTime));
        query.put("state", Collections.singletonList("SCHEDULED"));
        return "/v1/messages?" + ProviderHttp.encodeQueryValues(query);
    }

    static Instant utcTime(String value) {
        if (!UTC_TIMESTAMP.matcher(value).matches())
            throw new IllegalArgumentException("Expected an RFC 3339 UTC time");
        String timestamp = value.replace(',', '.');
        if (timestamp.charAt(12) == ':')
            timestamp = timestamp.substring(0, 11) + "0" + timestamp.substring(11);
        if (timestamp.length() > 30) timestamp = timestamp.substring(0, 29) + "Z";
        try {
            return LocalDateTime.parse(timestamp.substring(0, timestamp.length() - 1))
                    .toInstant(ZoneOffset.UTC);
        } catch (DateTimeException invalid) {
            throw new IllegalArgumentException("Invalid UTC time", invalid);
        }
    }

    private static void addFilter(
            Map<String, List<String>> query, String name, String value, int limit) {
        validateFilter(value, limit);
        if (!value.isEmpty()) query.put(name, Collections.singletonList(value));
    }

    private static void validateFilter(String value, int limit) {
        if (value.getBytes(StandardCharsets.UTF_8).length > limit
                || value.chars().anyMatch(character -> character < 0x20 || character == 0x7f))
            throw new IllegalArgumentException("Invalid Hootsuite filter");
    }

    private static OutboundMessage message(GetMessageInput input, JsonNode document) {
        JsonNode data = document.path("data");
        String id = requiredString(data, "id");
        if (!id.equals(input.id))
            throw new IllegalArgumentException("Hootsuite message identity differs");
        return new OutboundMessage(
                id,
                requiredString(data, "state"),
                requiredString(data.path("socialProfile"), "id"),
                optionalString(data, "scheduledSendTime"));
    }

    private static ScheduledPostsPage scheduledPosts(JsonNode document) {
        List<ScheduledPost> posts = new ArrayList<>();
        for (JsonNode data : boundedData(document, 100)) {
            String state = requiredString(data, "state");
            if (!"SCHEDULED".equals(state))
                throw new IllegalArgumentException("Hootsuite post is not scheduled");
            posts.add(
                    new ScheduledPost(
                            requiredString(data, "id"),
                            state,
                            requiredString(data.path("socialProfile"), "id"),
                            requiredString(data, "scheduledSendTime")));
        }
        JsonNode metadata = optionalObject(document, "metadata");
        JsonNode cursor = optionalObject(metadata, "cursor");
        String next = optionalString(cursor, "next");
        validateFilter(next, 4096);
        return new ScheduledPostsPage(posts, next);
    }

    private static SocialProfilesPage socialProfiles(JsonNode document) {
        List<SocialProfile> profiles = new ArrayList<>();
        for (JsonNode data : boundedData(document, 1000)) {
            profiles.add(
                    new SocialProfile(
                            requiredString(data, "id"),
                            requiredString(data, "type"),
                            requiredString(data, "socialNetworkUsername")));
        }
        return new SocialProfilesPage(profiles);
    }

    private static JsonNode boundedData(JsonNode document, int limit) {
        JsonNode data = document.path("data");
        if (!data.isArray() || data.size() > limit)
            throw new IllegalArgumentException("Invalid Hootsuite page");
        return data;
    }

    static JsonNode optionalObject(JsonNode object, String field) {
        JsonNode value = object.path(field);
        if (!value.isNull() && !value.isMissingNode() && !value.isObject())
            throw new IllegalArgumentException("Hootsuite field must be an object");
        return value;
    }

    private static String requiredString(JsonNode object, String field) {
        String value = optionalString(object, field);
        if (value.isEmpty()) throw new IllegalArgumentException("Hootsuite field is required");
        return value;
    }

    static String optionalString(JsonNode object, String field) {
        JsonNode value = object.path(field);
        if (value.isNull() || value.isMissingNode()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Hootsuite field must be text");
        return value.textValue();
    }

    private static boolean containsSecret(JsonNode document, HootsuiteCredentials keys) {
        if (document.isTextual()) return keys.containsSecret(document.textValue());
        for (JsonNode child : document) if (containsSecret(child, keys)) return true;
        return false;
    }

    private static JsonNode resource(String name) {
        try (InputStream stream =
                HootsuiteClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/hootsuite/" + name)) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Hootsuite manifest resource", invalid);
        }
    }
}
