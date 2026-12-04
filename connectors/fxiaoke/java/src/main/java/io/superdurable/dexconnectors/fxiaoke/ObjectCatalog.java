// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fxiaoke;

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

/** The FXiaoke object metadata query and its operation-specific Dex Step configuration. */
public final class ObjectCatalog {
    private static final String CONNECTOR = "fxiaoke";
    private static final String OPERATION = "listObjectMetadata";
    static final ObjectMapper JSON = new ObjectMapper();
    private static final QueryDefinition DEFINITION = loadDefinition();

    private ObjectCatalog() {}

    /** Credentials resolved at invocation for the authorized FXiaoke project. */
    public static final class Credentials {
        /** Nonsecret enterprise application identifier. */
        public final String appId;

        /** Secret issued to this enterprise app. */
        public final SecretString appSecret;

        /** Permanent enterprise authorization code. */
        public final SecretString permanentCode;

        /** Bind the app ID, app secret and permanent authorization code. */
        public Credentials(String appId, SecretString appSecret, SecretString permanentCode) {
            this.appId = Objects.requireNonNull(appId);
            this.appSecret = Objects.requireNonNull(appSecret);
            this.permanentCode = Objects.requireNonNull(permanentCode);
        }
    }

    /** Concrete Dex Step input for the object metadata. */
    public static final class ListObjectMetadataResult
            extends QueryResult<ListObjectMetadataOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListObjectMetadataResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListObjectMetadataOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the object metadata query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListObjectMetadataInput,
                            ListObjectMetadataOutput,
                            ListObjectMetadataResult>
                    newListObjectMetadataStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListObjectMetadataInput, ListObjectMetadataOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListObjectMetadataInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("FXiaoke connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListObjectMetadataResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListObjectMetadataOperation fromProject(
            LoadedProject project, String connectionName) {
        return fromProject(
                project,
                connectionName,
                timeout -> new ProviderHttpClient(timeout, AddressPolicy.PUBLIC_HTTPS));
    }

    static ListObjectMetadataOperation fromProject(
            LoadedProject project,
            String connectionName,
            Function<Duration, ProviderHttpTransport> transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "fxiaoke".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "FXiaoke connection is missing"));
        if (!"fxiaoke".equals(selected.getProvider()))
            throw new IllegalArgumentException("FXiaoke connection provider differs");
        String host = "open.fxiaoke.com";
        String employeeId = "";
        long timeout = 10000000000L;
        long limit = 1048576L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "cloudHost":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid FXiaoke cloud host");
                    if (!value.textValue().isEmpty()) host = value.textValue();
                    break;
                case "employeeId":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid FXiaoke employee ID");
                    employeeId = value.textValue();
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
                        throw new IllegalArgumentException("Invalid FXiaoke response limit");
                    limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown FXiaoke configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("fxiaoke", connectionName),
                        material -> {
                            if (material.size() != 3)
                                throw new IllegalArgumentException("Invalid FXiaoke credentials");
                            return new Credentials(
                                    credentialField(material, "app_id"),
                                    new SecretString(credentialField(material, "app_secret")),
                                    new SecretString(credentialField(material, "permanent_code")));
                        },
                        null);
        return new ListObjectMetadataOperation(
                host, employeeId, provider, transport.apply(Duration.ofNanos(timeout)), limit);
    }

    private static String credentialField(JsonNode fields, String name) {
        JsonNode value = fields.path(name);
        if (!value.isTextual()) throw new IllegalArgumentException("Missing FXiaoke credential");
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
            throw new IllegalArgumentException("Invalid FXiaoke timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt())
                    throw new IllegalArgumentException("Invalid FXiaoke timeout");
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
            throw new IllegalArgumentException("Invalid FXiaoke timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid FXiaoke numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Credential-bound query with a shared, short-lived enterprise access token. */
    public static final class ListObjectMetadataOperation
            implements Query<ListObjectMetadataInput, ListObjectMetadataOutput> {
        private final String baseUrl;
        private final String employeeId;
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final long maximumBytes;
        private final java.util.function.Supplier<java.util.UUID> traceIds;
        private CachedToken cached;

        /**
         * Bind an official cloud host, employee context and transport. The per-response byte limit
         * must be between one byte and 16 MiB.
         */
        public ListObjectMetadataOperation(
                String cloudHost,
                String employeeId,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                long maximumBytes) {
            this(
                    cloudHost,
                    employeeId,
                    credentials,
                    transport,
                    maximumBytes,
                    java.util.UUID::randomUUID);
        }

        ListObjectMetadataOperation(
                String cloudHost,
                String employeeId,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                long maximumBytes,
                java.util.function.Supplier<java.util.UUID> traceIds) {
            if (!validCloudHost(cloudHost)
                    || !identifier(employeeId)
                    || maximumBytes <= 0
                    || maximumBytes > (16L << 20))
                throw new IllegalArgumentException(
                        "Invalid FXiaoke cloud host, employee ID or response limit");
            this.baseUrl = "https://" + cloudHost;
            this.employeeId = employeeId;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            this.maximumBytes = maximumBytes;
            this.traceIds = Objects.requireNonNull(traceIds);
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListObjectMetadataOutput> invoke(
                Call call, ListObjectMetadataInput input) throws InterruptedException {
            Credentials keys;
            try {
                keys = credentials.resolve(call);
            } catch (IOException | RuntimeException unavailable) {
                keys = null;
            }
            if (keys == null
                    || !identifier(keys.appId)
                    || !secret(keys.appSecret.reveal())
                    || !secret(keys.permanentCode.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid FXiaoke credentials");
            try {
                CachedToken token = accessToken(keys);
                ProviderHttpRequest request =
                        post("/cgi/crm/v2/object/list", new byte[] {'{', '}'})
                                .header("Authorization", "Bearer " + token.value)
                                .header("X-Fs-Ea", token.enterpriseAccount)
                                .header("X-Fs-Userid", employeeId)
                                .build();
                JsonNode envelope = read(request, "envelope");
                long code = envelope.path("errorcode").asLong();
                if (code == 20016) {
                    clearToken();
                    return retry(
                            FailureKind.AUTHENTICATION,
                            "FXiaoke access token expired",
                            Duration.ZERO);
                }
                if (code != 0) throw codeDecision(code, false);
                JsonNode objects = envelope.path("data").path("objects");
                if (!objects.isArray()) return invalid();
                java.util.List<ObjectMetadata> metadata = new java.util.ArrayList<>();
                for (JsonNode row : objects) {
                    String name = row.path("describeapiname").asText(""),
                            display = row.path("describedisplayname").asText("");
                    if (name.isEmpty() || display.isEmpty() || !row.path("isactive").isBoolean())
                        return invalid();
                    metadata.add(
                            new ObjectMetadata(name, display, row.get("isactive").booleanValue()));
                }
                return QueryAttempt.branch(
                        "listed", new ListObjectMetadataOutput(metadata), Receipt.empty());
            } catch (ProviderDecision handled) {
                return handled.attempt;
            } catch (IOException | IllegalArgumentException malformed) {
                return invalid();
            }
        }

        private synchronized CachedToken accessToken(Credentials keys)
                throws InterruptedException, IOException, ProviderDecision {
            byte[] payload =
                    JSON.writeValueAsBytes(
                            JSON.createObjectNode()
                                    .put("appId", keys.appId)
                                    .put("appSecret", keys.appSecret.reveal())
                                    .put("permanentCode", keys.permanentCode.reveal())
                                    .put("grantType", "app_secret"));
            byte[] fingerprint;
            try {
                fingerprint = java.security.MessageDigest.getInstance("SHA-256").digest(payload);
            } catch (java.security.NoSuchAlgorithmException unavailable) {
                throw new IllegalStateException(unavailable);
            }
            if (cached != null
                    && java.util.Arrays.equals(cached.fingerprint, fingerprint)
                    && Instant.now().isBefore(cached.expiresAt)) return cached;
            JsonNode response = read(post("/oauth2.0/token", payload).build(), "token");
            JsonNode code = response.path("errorcode");
            if (!code.isIntegralNumber()) throw new ProviderDecision(invalid());
            if (code.longValue() != 0) throw codeDecision(code.longValue(), true);
            String value = response.path("accesstoken").asText(""),
                    enterprise = response.path("ea").asText("");
            long seconds = response.path("expiresin").asLong();
            if (!secret(value) || !identifier(enterprise) || seconds <= 0 || seconds > 7200)
                throw new ProviderDecision(invalid());
            cached =
                    new CachedToken(
                            value,
                            enterprise,
                            fingerprint,
                            Instant.now().plusSeconds(Math.max(1, Math.min(6000, seconds - 60))));
            return cached;
        }

        private synchronized void clearToken() {
            cached = null;
        }

        private ProviderHttpRequest.Builder post(String path, byte[] payload) {
            return ProviderHttpRequest.newBuilder(
                            "POST", baseUrl + path + "?thirdTraceId=" + traceIds.get())
                    .header("Accept", "application/json")
                    .header("Content-Type", "application/json")
                    .body(payload);
        }

        private JsonNode read(ProviderHttpRequest request, String shape)
                throws InterruptedException, IOException, ProviderDecision {
            byte[] body;
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429)
                    throw new ProviderDecision(
                            retry(
                                    FailureKind.RATE_LIMIT,
                                    "FXiaoke rate limited the request",
                                    delay));
                body = response.readBoundedBody(maximumBytes);
                if (status == 408 || status >= 500)
                    throw new ProviderDecision(
                            retry(
                                    FailureKind.AVAILABILITY,
                                    "FXiaoke is temporarily unavailable",
                                    delay));
                if (status != 200)
                    throw new ProviderDecision(
                            failed(
                                    "providerRejected",
                                    status == 401
                                            ? FailureKind.AUTHENTICATION
                                            : status == 403
                                                    ? FailureKind.AUTHORIZATION
                                                    : FailureKind.PROVIDER_REJECTION,
                                    "FXiaoke rejected HTTP " + status));
            } catch (BodyTooLargeException large) {
                throw new ProviderDecision(
                        failed(
                                "invalidResponse",
                                FailureKind.RESPONSE_TOO_LARGE,
                                "FXiaoke response exceeded the configured limit"));
            } catch (IOException | AddressRefusalException unavailable) {
                throw new ProviderDecision(
                        retry(FailureKind.AVAILABILITY, "FXiaoke request failed", Duration.ZERO));
            }
            return CatalogResponseFields.decode(
                    new String(body, java.nio.charset.StandardCharsets.UTF_8), shape);
        }
    }

    private static final class CachedToken {
        final String value, enterpriseAccount;
        final byte[] fingerprint;
        final Instant expiresAt;

        CachedToken(String value, String enterpriseAccount, byte[] fingerprint, Instant expiresAt) {
            this.value = value;
            this.enterpriseAccount = enterpriseAccount;
            this.fingerprint = fingerprint;
            this.expiresAt = expiresAt;
        }
    }

    private static boolean validCloudHost(String host) {
        return "open.fxiaoke.com".equals(host)
                || (host != null
                        && host.length() <= 128
                        && host.startsWith("open-")
                        && (host.endsWith(".fxiaoke.com") || host.endsWith(".sharecrm.com"))
                        && host.matches("[a-z0-9.-]+")
                        && !host.contains("..")
                        && !host.contains("-.")
                        && !host.contains(".-"));
    }

    private static boolean secret(String value) {
        return value != null && value.matches("[!-~]{1,1024}");
    }

    private static boolean identifier(String value) {
        return value != null && value.matches("[A-Za-z0-9_-]{1,128}");
    }

    private static ProviderDecision codeDecision(long code, boolean authenticating) {
        if (code == -1 || code == -2 || code == 14001 || code == 30004 || code == 50009)
            return new ProviderDecision(
                    retry(
                            FailureKind.AVAILABILITY,
                            "FXiaoke is temporarily unavailable",
                            Duration.ZERO));
        return new ProviderDecision(
                failed(
                        "providerRejected",
                        authenticating
                                ? FailureKind.AUTHENTICATION
                                : FailureKind.PROVIDER_REJECTION,
                        "FXiaoke rejected the request with code " + code));
    }

    private static final class ProviderDecision extends Exception {
        final QueryAttempt<ListObjectMetadataOutput> attempt;

        ProviderDecision(QueryAttempt<ListObjectMetadataOutput> attempt) {
            this.attempt = attempt;
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/fxiaoke/operation-definitions.json";
        try (InputStream input = ObjectCatalog.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListObjectMetadataOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid object metadata response");
    }

    private static QueryAttempt<ListObjectMetadataOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListObjectMetadataOutput(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListObjectMetadataOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
