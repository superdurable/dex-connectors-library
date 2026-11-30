// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easemob;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

/** The Easemob user detail query and its operation-specific Dex Step configuration. */
public final class UserLookup {
    private static final String CONNECTOR = "easemob";
    private static final String OPERATION = "getUserDetail";
    static final ObjectMapper JSON = new ObjectMapper();
    private static final QueryDefinition DEFINITION = loadDefinition();

    private UserLookup() {}

    /** Credentials resolved at invocation for the authorized Easemob project. */
    public static final class Credentials {
        /** App Key in organization#application format. */
        public final String appKey;

        /** Client ID assigned to this application. */
        public final String clientId;

        /** Secret used only for the App Token exchange. */
        public final SecretString clientSecret;

        /** Bind the application's credentials. Each invocation resolves the current values. */
        public Credentials(String appKey, String clientId, SecretString clientSecret) {
            this.appKey = Objects.requireNonNull(appKey);
            this.clientId = Objects.requireNonNull(clientId);
            this.clientSecret = Objects.requireNonNull(clientSecret);
        }
    }

    /** Concrete Dex Step input for the user detail. */
    public static final class GetUserDetailResult extends QueryResult<UserDetail> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetUserDetailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserDetail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the user detail query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetUserDetailInput, UserDetail, GetUserDetailResult>
                    newGetUserDetailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetUserDetailInput, UserDetail> operation,
                            ConnectionRef connection,
                            Function<I, GetUserDetailInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Easemob connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetUserDetailResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetUserDetailOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "easemob".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Easemob connection is missing"));
        if (!"easemob".equals(selected.getProvider()))
            throw new IllegalArgumentException("Easemob connection provider differs");
        String baseUrl = "";
        long timeout = 15000000000L;
        long limit = 65536L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Easemob base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    timeout = timeoutNanos(value, timeout);
                    break;
                case "maxResponseBytes":
                    if (value.isIntegralNumber()
                            && value.canConvertToLong()
                            && value.longValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Easemob response limit");
                    limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Easemob configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("easemob", connectionName),
                        material -> {
                            if (material.size() != 3)
                                throw new IllegalArgumentException("Invalid Easemob credentials");
                            return new Credentials(
                                    credentialField(material, "appKey"),
                                    credentialField(material, "clientId"),
                                    new SecretString(credentialField(material, "clientSecret")));
                        },
                        null);
        return new GetUserDetailOperation(
                baseUrl,
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    private static String credentialField(JsonNode fields, String name) {
        JsonNode value = fields.path(name);
        if (!value.isTextual()) throw new IllegalArgumentException("Missing Easemob credential");
        return value.textValue();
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
            throw new IllegalArgumentException("Invalid Easemob timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt())
                    throw new IllegalArgumentException("Invalid Easemob timeout");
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
            throw new IllegalArgumentException("Invalid Easemob timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Easemob numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Resolve and cache short-lived App Tokens for a credential-bound user detail query. */
    public static final class GetUserDetailOperation
            implements Query<GetUserDetailInput, UserDetail> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final String baseUrl;
        private final long maximumBytes;
        private final java.time.Clock clock;
        private byte[] cachedFingerprint;
        private String cachedToken;
        private Instant expiresAt;

        /**
         * Bind a data-center host and caller-owned transport. The size limit applies to each
         * response in bytes.
         */
        public GetUserDetailOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                long maximumBytes) {
            this(baseUrl, credentials, transport, maximumBytes, java.time.Clock.systemUTC());
        }

        GetUserDetailOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                long maximumBytes,
                java.time.Clock clock) {
            this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(this.baseUrl).getRawPath().isEmpty())
                throw new IllegalArgumentException("Easemob REST URL must be a host root");
            if (maximumBytes <= 0)
                throw new IllegalArgumentException("Easemob response limit must be positive");
            this.maximumBytes = maximumBytes;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            this.clock = Objects.requireNonNull(clock);
        }

        public QueryDefinition definition() {
            return DEFINITION;
        }

        public QueryAttempt<UserDetail> invoke(Call call, GetUserDetailInput input)
                throws InterruptedException {
            Credentials keys;
            try {
                keys = credentials.resolve(call);
            } catch (IOException | RuntimeException unavailable) {
                keys = null;
            }
            if (keys == null
                    || input == null
                    || !input.userId.matches("[a-z0-9_.-]{1,64}")
                    || !keys.appKey.matches("[a-z0-9_-]{1,128}#[a-z0-9_-]{1,128}")
                    || !validClientId(keys.clientId)
                    || keys.clientSecret.reveal().isEmpty())
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Easemob credentials or user ID are unavailable or invalid");
            String app = baseUrl + "/" + keys.appKey.replace('#', '/');
            try {
                String token = appToken(keys, app, false);
                byte[] body = queryUser(app, input.userId, token, true);
                if (body == null) {
                    token = appToken(keys, app, true);
                    body = queryUser(app, input.userId, token, false);
                }
                String source =
                        java.nio.charset.StandardCharsets.UTF_8
                                .newDecoder()
                                .decode(java.nio.ByteBuffer.wrap(body))
                                .toString();
                JsonNode envelope = UserResponseFields.decode(source, "envelope");
                JsonNode users = envelope.path("entities");
                if (envelope.path("count").asLong() != 1 || !users.isArray() || users.size() != 1)
                    return invalid();
                JsonNode user = users.get(0);
                String id = user.path("username").asText(""), uuid = user.path("uuid").asText("");
                long created = user.path("created").asLong(),
                        modified = user.path("modified").asLong();
                if (!input.userId.equals(id)
                        || uuid.isEmpty()
                        || created <= 0
                        || modified <= 0
                        || !user.path("activated").isBoolean()) return invalid();
                return QueryAttempt.branch(
                        "found",
                        new UserDetail(
                                id,
                                uuid,
                                created,
                                modified,
                                user.get("activated").booleanValue(),
                                user.path("nickname").asText("")),
                        Receipt.empty());
            } catch (ProviderDecision handled) {
                return handled.attempt;
            } catch (IOException | IllegalArgumentException malformed) {
                return invalid();
            }
        }

        private synchronized String appToken(Credentials keys, String app, boolean forceRefresh)
                throws IOException, InterruptedException, ProviderDecision {
            com.fasterxml.jackson.databind.node.ObjectNode form =
                    JSON.createObjectNode()
                            .put("client_id", keys.clientId)
                            .put("client_secret", keys.clientSecret.reveal())
                            .put("grant_type", "client_credentials");
            byte[] payload = JSON.writeValueAsBytes(form);
            byte[] fingerprint;
            try {
                java.security.MessageDigest hash =
                        java.security.MessageDigest.getInstance("SHA-256");
                hash.update(keys.appKey.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                fingerprint = hash.digest(payload);
            } catch (java.security.NoSuchAlgorithmException unavailable) {
                throw new IllegalStateException(unavailable);
            }
            if (!forceRefresh
                    && cachedToken != null
                    && java.util.Arrays.equals(fingerprint, cachedFingerprint)
                    && clock.instant().isBefore(expiresAt)) return cachedToken;
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", app + "/token")
                            .header("Content-Type", "application/json")
                            .header("Accept", "application/json")
                            .body(payload)
                            .build();
            byte[] body = send(request, false);
            JsonNode response =
                    UserResponseFields.decode(
                            new String(body, java.nio.charset.StandardCharsets.UTF_8), "token");
            String token = response.path("access_token").asText("");
            long lifetime = response.path("expires_in").asLong();
            if (token.isEmpty()
                    || token.chars().anyMatch(c -> c == ' ' || c == 9 || c == 10 || c == 13)
                    || lifetime <= 0
                    || lifetime > 365L * 24 * 3600) throw new ProviderDecision(invalid());
            cachedToken = token;
            cachedFingerprint = fingerprint;
            expiresAt =
                    clock.instant().plusMillis(lifetime * 1000 - Math.min(30000, lifetime * 100));
            return token;
        }

        private byte[] queryUser(String app, String id, String token, boolean renewOnUnauthorized)
                throws InterruptedException, ProviderDecision {
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", app + "/users/" + id)
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("Authorization", "Bearer " + token)
                            .build();
            return send(request, renewOnUnauthorized);
        }

        private byte[] send(ProviderHttpRequest request, boolean renewOnUnauthorized)
                throws InterruptedException, ProviderDecision {
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), clock.instant());
                if (status == 401 && renewOnUnauthorized) return null;
                if (status == 429)
                    throw new ProviderDecision(
                            retry(
                                    FailureKind.RATE_LIMIT,
                                    "Easemob rate limited the request",
                                    delay));
                if (status == 408 || status >= 500)
                    throw new ProviderDecision(
                            retry(
                                    FailureKind.AVAILABILITY,
                                    "Easemob is temporarily unavailable",
                                    delay));
                byte[] body = response.readBoundedBody(maximumBytes);
                if (status != 200)
                    throw new ProviderDecision(
                            failed(
                                    "providerRejected",
                                    FailureKind.PROVIDER_REJECTION,
                                    "Easemob rejected HTTP " + status));
                return body;
            } catch (BodyTooLargeException tooLarge) {
                throw new ProviderDecision(
                        failed(
                                "invalidResponse",
                                FailureKind.RESPONSE_TOO_LARGE,
                                "Easemob response exceeded the configured limit"));
            } catch (IOException | AddressRefusalException interrupted) {
                throw new ProviderDecision(
                        retry(FailureKind.TRANSPORT, "Easemob request failed", Duration.ZERO));
            }
        }
    }

    private static final class ProviderDecision extends Exception {
        final QueryAttempt<UserDetail> attempt;

        ProviderDecision(QueryAttempt<UserDetail> attempt) {
            this.attempt = attempt;
        }
    }

    private static boolean validClientId(String id) {
        return !id.isEmpty()
                && id.getBytes(java.nio.charset.StandardCharsets.UTF_8).length <= 256
                && !id.matches("(?s)^(?:\\p{IsWhite_Space}.*|.*\\p{IsWhite_Space})$")
                && id.indexOf(13) < 0
                && id.indexOf(10) < 0;
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/easemob/operation-definitions.json";
        try (InputStream input = UserLookup.class.getResourceAsStream(resource)) {
            QueryDefinition definition =
                    JSON.treeToValue(
                            JSON.readTree(Objects.requireNonNull(input)).get(OPERATION),
                            QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }

    private static QueryAttempt<UserDetail> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid user detail response");
    }

    private static QueryAttempt<UserDetail> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new UserDetail("", "", 0, 0, false, ""),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<UserDetail> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
