// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netease;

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

/** The NetEase user profile query and its operation-specific Dex Step configuration. */
public final class UserProfile {
    private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();
    private static final String CONNECTOR = "netease";
    private static final String OPERATION = "getUserProfile";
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

    private UserProfile() {}

    /** Select an existing Yunxin IM account by its application-assigned ID. */
    public static final class GetUserProfileInput {
        /** Account ID provided during IM registration. */
        public final String accountId;

        /** Select the account to read. */
        @JsonCreator
        public GetUserProfileInput(@JsonProperty("accountId") String accountId) {
            this.accountId = accountId;
        }
    }

    /** Yunxin application credentials resolved at invocation time. */
    public static final class Credentials {
        /** Application key sent in the AppKey header. */
        public final SecretString appKey;

        /** Application secret used only to compute the checksum. */
        public final SecretString appSecret;

        /** Bind an application key and its signing secret. */
        public Credentials(SecretString appKey, SecretString appSecret) {
            this.appKey = appKey;
            this.appSecret = appSecret;
        }
    }

    /** Concrete Dex Step input for the user profile. */
    public static final class GetUserProfileResult extends QueryResult<GetUserProfileOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetUserProfileResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetUserProfileOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the user profile query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetUserProfileInput, GetUserProfileOutput, GetUserProfileResult>
                    newGetUserProfileStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetUserProfileInput, GetUserProfileOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetUserProfileInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("NetEase connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetUserProfileResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetUserProfileOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "netease".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("NetEase connection is missing"));
        if (!"netease".equals(selected.getProvider()))
            throw new IllegalArgumentException("NetEase connection provider differs");
        String baseUrl = "https://open.yunxinapi.com";
        long timeout = 10000000000L;
        int limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid NetEase base URL");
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
                        throw new IllegalArgumentException("Invalid NetEase timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isIntegralNumber()
                            && value.canConvertToInt()
                            && value.intValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid NetEase response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown NetEase configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("netease", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_key").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException(
                                        "Invalid Yunxin credential fields");
                            return new Credentials(
                                    new SecretString(material.get("app_key").textValue()),
                                    new SecretString(material.get("app_secret").textValue()));
                        },
                        null);
        return new GetUserProfileOperation(
                baseUrl,
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one user profile using bounded responses and a redirect-safe transport. */
    public static final class GetUserProfileOperation
            implements Query<GetUserProfileInput, GetUserProfileOutput> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final int maxResponseBytes;
        private final String baseUrl;
        private final java.util.function.Supplier<byte[]> nonceSource;
        private final java.util.function.LongSupplier unixSeconds;

        /**
         * Bind a call-time key provider with the default ten-second timeout and 256 KiB response
         * limit.
         */
        public GetUserProfileOperation(CredentialProvider<Credentials> credentials) {
            this(
                    "https://open.yunxinapi.com",
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    262144);
        }

        /** Bind an API base URL, caller-owned transport, and positive response limit in bytes. */
        public GetUserProfileOperation(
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

        GetUserProfileOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                java.util.function.Supplier<byte[]> nonceSource,
                java.util.function.LongSupplier unixSeconds) {
            this.nonceSource = Objects.requireNonNull(nonceSource);
            this.unixSeconds = Objects.requireNonNull(unixSeconds);
            this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("NetEase response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<GetUserProfileOutput> invoke(Call call, GetUserProfileInput input)
                throws InterruptedException {
            if (input == null || !validAccountId(input.accountId))
                return failed("defect", FailureKind.VALIDATION, "account ID is invalid");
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
                        "NetEase credentials are unavailable or invalid");
            ProviderHttpRequest request =
                    signedRequest(
                            baseUrl,
                            input.accountId,
                            account,
                            nonceSource.get(),
                            unixSeconds.getAsLong());
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    return decodeProfile(
                            body,
                            status,
                            input.accountId,
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "NetEase response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "NetEase request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/netease/operation-definitions.json";
        try (InputStream input = UserProfile.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<GetUserProfileOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "NetEase rate limited the user profile request", delay);
        return retry(FailureKind.AVAILABILITY, "NetEase is temporarily unavailable", delay);
    }

    private static ProviderHttpRequest signedRequest(
            String baseUrl,
            String accountId,
            Credentials account,
            byte[] nonceBytes,
            long unixSeconds) {
        String nonce = hex(nonceBytes);
        String timestamp = Long.toString(unixSeconds);
        String checksum;
        try {
            checksum =
                    hex(
                            java.security.MessageDigest.getInstance("SHA-1")
                                    .digest(
                                            (account.appSecret.reveal() + nonce + timestamp)
                                                    .getBytes(
                                                            java.nio.charset.StandardCharsets
                                                                    .US_ASCII)));
        } catch (java.security.NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("SHA-1 is unavailable", unavailable);
        }
        return ProviderHttpRequest.newBuilder(
                        "GET", baseUrl + "/im/v2/users/" + escapeAccountId(accountId))
                .header("Appkey", account.appKey.reveal())
                .header("Nonce", nonce)
                .header("Curtime", timestamp)
                .header("Checksum", checksum)
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .build();
    }

    private static boolean validAccountId(String id) {
        if (id == null
                || id.isEmpty()
                || id.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 128) return false;
        return !unicodeSpace(id.codePointAt(0))
                && !unicodeSpace(id.codePointBefore(id.length()))
                && id.indexOf('/') < 0
                && id.indexOf('?') < 0
                && id.indexOf('#') < 0;
    }

    private static boolean unicodeSpace(int ch) {
        return ch >= 9 && ch <= 13 || ch == 0x85 || Character.isSpaceChar(ch);
    }

    private static String escapeAccountId(String id) {
        StringBuilder path = new StringBuilder();
        String digits = "0123456789ABCDEF";
        for (byte value : id.getBytes(java.nio.charset.StandardCharsets.UTF_8)) {
            int ch = value & 255;
            if (ch >= 'A' && ch <= 'Z'
                    || ch >= 'a' && ch <= 'z'
                    || ch >= '0' && ch <= '9'
                    || "-_.~$&+:=@".indexOf(ch) >= 0) path.append((char) ch);
            else path.append('%').append(digits.charAt(ch >>> 4)).append(digits.charAt(ch & 15));
        }
        return path.toString();
    }

    private static String hex(byte[] bytes) {
        StringBuilder value = new StringBuilder(bytes.length * 2);
        for (byte b : bytes)
            value.append(Character.forDigit((b & 255) >>> 4, 16))
                    .append(Character.forDigit(b & 15, 16));
        return value.toString();
    }

    private static boolean validCredentials(Credentials account) {
        return account.appKey != null
                && opaque(account.appKey.reveal())
                && account.appSecret != null
                && opaque(account.appSecret.reveal());
    }

    private static boolean opaque(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 512
                && value.chars().allMatch(ch -> ch >= 33 && ch <= 126);
    }

    private static final class Envelope {
        public Long code;
        public Profile data;
    }

    private static final class Profile {
        public String account_id;
        public String name;
    }

    private static QueryAttempt<GetUserProfileOutput> decodeProfile(
            byte[] body, int status, String accountId, Duration delay) throws IOException {
        Envelope envelope =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8), Envelope.class);
        if (envelope == null || envelope.code == null || envelope.code == 0) return invalid();
        long code = envelope.code;
        if (code == 200) {
            Profile profile = envelope.data;
            if (status != 200
                    || profile != null
                            && profile.account_id != null
                            && !profile.account_id.isEmpty()
                            && !profile.account_id.equals(accountId)) return invalid();
            return QueryAttempt.branch(
                    "fetched",
                    new GetUserProfileOutput(
                            accountId, profile == null || profile.name == null ? "" : profile.name),
                    Receipt.empty());
        }
        if (code == 102404 || code == 103404)
            return failed(
                    "notFound",
                    FailureKind.PROVIDER_REJECTION,
                    "Yunxin account or profile does not exist");
        if (code == 429)
            return retry(FailureKind.RATE_LIMIT, "Yunxin rate limited the request", delay);
        if (code == 500)
            return retry(FailureKind.AVAILABILITY, "Yunxin is temporarily unavailable", delay);
        if (code == 414)
            return failed(
                    "providerRejected",
                    FailureKind.AUTHENTICATION,
                    "Yunxin rejected authentication or request parameters");
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Yunxin rejected the profile request");
    }

    private static QueryAttempt<GetUserProfileOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid user profile response");
    }

    private static QueryAttempt<GetUserProfileOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetUserProfileOutput("", ""),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<GetUserProfileOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
