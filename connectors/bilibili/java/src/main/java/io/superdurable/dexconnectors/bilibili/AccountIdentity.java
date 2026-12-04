// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bilibili;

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

/** The Bilibili authorized user query and its operation-specific Dex Step configuration. */
public final class AccountIdentity {
    private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();
    private static final String CONNECTOR = "bilibili";
    private static final String OPERATION = "getAuthorizedUser";
    private static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
                    .disable(
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT,
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

    static {
        com.fasterxml.jackson.databind.cfg.MutableCoercionConfig strings =
                JSON.coercionConfigFor(com.fasterxml.jackson.databind.type.LogicalType.Textual);
        for (com.fasterxml.jackson.databind.cfg.CoercionInputShape shape :
                new com.fasterxml.jackson.databind.cfg.CoercionInputShape[] {
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Integer,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Float,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Boolean
                }) {
            strings.setCoercion(shape, com.fasterxml.jackson.databind.cfg.CoercionAction.Fail);
        }
    }

    private static final QueryDefinition DEFINITION = loadDefinition();

    private AccountIdentity() {}

    /** Empty input for the getAuthorizedUser query. */
    public static final class GetAuthorizedUserInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Credentials for Bilibili's signed Open Platform endpoint. */
    public static final class Credentials {
        /** Bilibili application client ID. */
        public final String clientID;

        /** Application secret used to sign the request. */
        public final SecretString appSecret;

        /** User access token with USER_INFO permission. */
        public final SecretString accessToken;

        /** Bind the application and the authorized user token. */
        public Credentials(String clientID, SecretString appSecret, SecretString accessToken) {
            this.clientID = clientID;
            this.appSecret = appSecret;
            this.accessToken = accessToken;
        }
    }

    /** Concrete Dex Step input for the authorized user profile. */
    public static final class GetAuthorizedUserResult extends QueryResult<AuthorizedUser> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetAuthorizedUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AuthorizedUser value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the authorized user query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetAuthorizedUserInput, AuthorizedUser, GetAuthorizedUserResult>
                    newGetAuthorizedUserStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAuthorizedUserInput, AuthorizedUser> operation,
                            ConnectionRef connection,
                            Function<I, GetAuthorizedUserInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Bilibili connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAuthorizedUserResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetAuthorizedUserOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "bilibili".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Bilibili connection is missing"));
        if (!"bilibili".equals(selected.getProvider()))
            throw new IllegalArgumentException("Bilibili connection provider differs");
        String baseUrl = "https://member.bilibili.com";
        long timeout = 15000000000L;
        int limit = 32768;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Bilibili base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isIntegralNumber()
                            && value.canConvertToLong()
                            && value.longValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Bilibili timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isIntegralNumber()
                            && value.canConvertToInt()
                            && value.intValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Bilibili response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Bilibili configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("bilibili", connectionName),
                        material -> {
                            if (material.size() != 3
                                    || !material.path("clientID").isTextual()
                                    || !material.path("appSecret").isTextual()
                                    || !material.path("accessToken").isTextual())
                                throw new IllegalArgumentException(
                                        "Invalid Bilibili credential fields");
                            return new Credentials(
                                    material.get("clientID").textValue(),
                                    new SecretString(material.get("appSecret").textValue()),
                                    new SecretString(material.get("accessToken").textValue()));
                        },
                        null);
        return new GetAuthorizedUserOperation(
                baseUrl,
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one authorized user profile using bounded responses and a redirect-safe transport. */
    public static final class GetAuthorizedUserOperation
            implements Query<GetAuthorizedUserInput, AuthorizedUser> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final int maxResponseBytes;
        private final String baseUrl;
        private final java.util.function.Supplier<byte[]> nonceSource;
        private final java.util.function.LongSupplier unixSeconds;

        /**
         * Bind a call-time key provider with the default fifteen-second timeout and 32 KiB response
         * limit.
         */
        public GetAuthorizedUserOperation(CredentialProvider<Credentials> credentials) {
            this(
                    "https://member.bilibili.com",
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    32768);
        }

        /** Bind an API origin, caller-owned transport, and positive response limit in bytes. */
        public GetAuthorizedUserOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(
                    baseUrl,
                    credentials,
                    transport,
                    maxResponseBytes,
                    () -> {
                        byte[] bytes = new byte[16];
                        RANDOM.nextBytes(bytes);
                        return bytes;
                    },
                    () -> Instant.now().getEpochSecond());
        }

        GetAuthorizedUserOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                java.util.function.Supplier<byte[]> nonceSource,
                java.util.function.LongSupplier unixSeconds) {
            this.nonceSource = Objects.requireNonNull(nonceSource);
            this.unixSeconds = Objects.requireNonNull(unixSeconds);
            this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(this.baseUrl).getRawPath().isEmpty())
                throw new IllegalArgumentException("Bilibili API URL must be a host root");
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Bilibili response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<AuthorizedUser> invoke(Call call, GetAuthorizedUserInput input)
                throws InterruptedException {
            Credentials account;
            try {
                account = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                account = null;
            }
            if (account == null || !validCredentials(account))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Bilibili credentials are unavailable or invalid");
            ProviderHttpRequest request =
                    signedRequest(baseUrl, account, nonceSource.get(), unixSeconds.getAsLong());
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Bilibili rejected HTTP " + status);
                try {
                    return decodeProfile(
                            body,
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Bilibili response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.TRANSPORT, "Bilibili request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/bilibili/operation-definitions.json";
        try (InputStream input = AccountIdentity.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<AuthorizedUser> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "Bilibili rate limited the authorized user request",
                    delay);
        return retry(FailureKind.AVAILABILITY, "Bilibili is temporarily unavailable", delay);
    }

    private static ProviderHttpRequest signedRequest(
            String baseUrl, Credentials account, byte[] nonce, long unixSeconds) {
        Map<String, String> signed = new java.util.TreeMap<>();
        signed.put("X-Bili-Accesskeyid", account.clientID);
        signed.put("X-Bili-Content-Md5", "d41d8cd98f00b204e9800998ecf8427e");
        signed.put("X-Bili-Signature-Method", "HMAC-SHA256");
        signed.put("X-Bili-Signature-Nonce", hex(nonce));
        signed.put("X-Bili-Signature-Version", "2.0");
        signed.put("X-Bili-Timestamp", Long.toString(unixSeconds));
        ProviderHttpRequest.Builder builder =
                ProviderHttpRequest.newBuilder("GET", baseUrl + "/arcopen/fn/user/account/info")
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/json")
                        .header("Access-Token", account.accessToken.reveal());
        java.util.List<String> lines = new java.util.ArrayList<>();
        signed.forEach((name, value) -> {
            builder.header(name, value);
            lines.add(name.toLowerCase(java.util.Locale.ROOT) + ":" + value);
        });
        try {
            javax.crypto.Mac signer = javax.crypto.Mac.getInstance("HmacSHA256");
            signer.init(
                    new javax.crypto.spec.SecretKeySpec(
                            account.appSecret
                                    .reveal()
                                    .getBytes(java.nio.charset.StandardCharsets.US_ASCII),
                            "HmacSHA256"));
            return builder.header(
                            "Authorization",
                            hex(
                                    signer.doFinal(
                                            String.join("\n", lines)
                                                    .getBytes(
                                                            java.nio.charset.StandardCharsets
                                                                    .US_ASCII))))
                    .build();
        } catch (java.security.GeneralSecurityException unavailable) {
            throw new IllegalStateException("HMAC-SHA256 is unavailable", unavailable);
        }
    }

    private static String hex(byte[] bytes) {
        StringBuilder value = new StringBuilder(bytes.length * 2);
        for (byte b : bytes)
            value.append(Character.forDigit((b & 255) >>> 4, 16))
                    .append(Character.forDigit(b & 15, 16));
        return value.toString();
    }

    private static boolean validCredentials(Credentials account) {
        return opaque(account.clientID)
                && account.appSecret != null
                && opaque(account.appSecret.reveal())
                && account.accessToken != null
                && opaque(account.accessToken.reveal());
    }

    private static boolean opaque(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 4096
                && value.chars().allMatch(ch -> ch >= 33 && ch <= 126);
    }

    private static final class Envelope {
        public Long code;
        public Profile data;
    }

    private static final class Profile {
        public String openid;
        public String name;
    }

    private static QueryAttempt<AuthorizedUser> decodeProfile(byte[] body, Duration delay)
            throws IOException {
        String document =
                java.nio.charset.StandardCharsets.UTF_8
                        .newDecoder()
                        .decode(java.nio.ByteBuffer.wrap(body))
                        .toString();
        Envelope envelope = JSON.readValue(document, Envelope.class);
        if (envelope == null || envelope.code == null) return invalid();
        long code = envelope.code;
        if (code == 0) {
            Profile profile = envelope.data;
            if (profile == null
                    || profile.openid == null
                    || profile.openid.isEmpty()
                    || profile.name == null
                    || profile.name.isEmpty()) return invalid();
            return QueryAttempt.branch(
                    "found", new AuthorizedUser(profile.openid, profile.name), Receipt.empty());
        }
        if (code == 127009 || code == 127306)
            return retry(FailureKind.RATE_LIMIT, "Bilibili rate limited the query", delay);
        if (code == 4010
                || code == 4011
                || code == 122009
                || code == 122010
                || code == 123002
                || code == 127039)
            return retry(FailureKind.AVAILABILITY, "Bilibili is temporarily unavailable", delay);
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Bilibili rejected code " + code);
    }

    private static QueryAttempt<AuthorizedUser> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid authorized user response");
    }

    private static QueryAttempt<AuthorizedUser> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new AuthorizedUser("", ""),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<AuthorizedUser> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
