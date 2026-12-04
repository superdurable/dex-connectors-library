// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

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

/** The Aqara device list query and its operation-specific Dex Step configuration. */
public final class DeviceList {
    private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();
    private static final String CONNECTOR = "aqara";
    private static final String OPERATION = "listDevices";
    static final ObjectMapper JSON = new ObjectMapper();
    private static final QueryDefinition DEFINITION = loadDefinition();

    private DeviceList() {}

    /** Credentials resolved at invocation for the authorized Aqara project. */
    public static final class Credentials {
        /** Application identifier sent in the Appid header. */
        public final String appId;

        /** Key identifier sent in the Keyid header. */
        public final String keyId;

        /** Signing key paired with the key ID. */
        public final SecretString appKey;

        /** Authorized account or project access token. */
        public final SecretString accessToken;

        /** Bind the application's signing key and the manually renewed access token. */
        public Credentials(
                String appId, String keyId, SecretString appKey, SecretString accessToken) {
            this.appId = Objects.requireNonNull(appId);
            this.keyId = Objects.requireNonNull(keyId);
            this.appKey = Objects.requireNonNull(appKey);
            this.accessToken = Objects.requireNonNull(accessToken);
        }
    }

    /** Concrete Dex Step input for the device list. */
    public static final class ListDevicesResult extends QueryResult<DevicePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDevicesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DevicePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the device list query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDevicesInput, DevicePage, ListDevicesResult>
                    newListDevicesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDevicesInput, DevicePage> operation,
                            ConnectionRef connection,
                            Function<I, ListDevicesInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Aqara connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDevicesResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListDevicesOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "aqara".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Aqara connection is missing"));
        if (!"aqara".equals(selected.getProvider()))
            throw new IllegalArgumentException("Aqara connection provider differs");
        String baseUrl = "https://open-cn.aqara.com";
        long timeout = 15000000000L;
        long limit = 1048576L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Aqara base URL");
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
                        throw new IllegalArgumentException("Invalid Aqara response limit");
                    limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Aqara configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("aqara", connectionName),
                        material -> {
                            if (material.size() != 4)
                                throw new IllegalArgumentException("Invalid Aqara credentials");
                            return new Credentials(
                                    credentialField(material, "app_id"),
                                    credentialField(material, "key_id"),
                                    new SecretString(credentialField(material, "app_key")),
                                    new SecretString(credentialField(material, "access_token")));
                        },
                        null);
        return new ListDevicesOperation(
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
        if (!value.isTextual()) throw new IllegalArgumentException("Missing Aqara credential");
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
        if (offset == source.length()) throw new IllegalArgumentException("Invalid Aqara timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt()) throw new IllegalArgumentException("Invalid Aqara timeout");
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
            throw new IllegalArgumentException("Invalid Aqara timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Aqara numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Reads one device list using bounded responses and a redirect-safe transport. */
    public static final class ListDevicesOperation implements Query<ListDevicesInput, DevicePage> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final long maxResponseBytes;
        private final String baseUrl;
        private final java.util.function.Supplier<byte[]> nonceSource;
        private final java.util.function.LongSupplier unixMilliseconds;

        /**
         * Bind a call-time key provider with the default 15-second timeout and 1 MiB response
         * limit.
         */
        public ListDevicesOperation(CredentialProvider<Credentials> credentials) {
            this(
                    "https://open-cn.aqara.com",
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Bind an API base URL, caller-owned transport, and positive response limit in bytes. */
        public ListDevicesOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                long maxResponseBytes) {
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
                    System::currentTimeMillis);
        }

        ListDevicesOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                long maxResponseBytes,
                java.util.function.Supplier<byte[]> nonceSource,
                java.util.function.LongSupplier unixMilliseconds) {
            this.nonceSource = Objects.requireNonNull(nonceSource);
            this.unixMilliseconds = Objects.requireNonNull(unixMilliseconds);
            this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Aqara response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<DevicePage> invoke(Call call, ListDevicesInput input)
                throws InterruptedException {
            if (input == null)
                return failed("defect", FailureKind.VALIDATION, "Missing Aqara page");
            long pageNum = input.pageNum == 0 ? 1 : input.pageNum,
                    pageSize = input.pageSize == 0 ? 50 : input.pageSize;
            if (pageNum < 1 || pageNum > 1000000 || pageSize < 1 || pageSize > 100)
                return failed(
                        "defect",
                        FailureKind.VALIDATION,
                        "Page number or size is outside the supported range");
            Credentials account;
            try {
                account = credentials.resolve(call);
            } catch (IOException | RuntimeException unavailable) {
                account = null;
            }
            if (account == null || !validCredentials(account))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Aqara connection credentials are unavailable or invalid");
            byte[] nonce;
            try {
                nonce = nonceSource.get();
            } catch (RuntimeException e) {
                return retry(
                        FailureKind.AVAILABILITY,
                        "Secure Aqara nonce generation failed",
                        Duration.ZERO);
            }
            if (nonce == null || nonce.length != 16)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Secure Aqara nonce generation failed",
                        Duration.ZERO);
            ProviderHttpRequest request =
                    signedRequest(
                            baseUrl,
                            pageNum,
                            pageSize,
                            account,
                            hex(nonce),
                            Long.toString(unixMilliseconds.getAsLong()));
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429)
                    return retry(FailureKind.RATE_LIMIT, "Aqara rate limited the request", delay);
                if (status == 408 || status >= 500)
                    return retry(
                            FailureKind.AVAILABILITY, "Aqara is temporarily unavailable", delay);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            httpFailure(status),
                            "Aqara rejected HTTP " + status);
                try {
                    return decodePage(body, pageNum, pageSize, delay);
                } catch (IOException | IllegalArgumentException malformed) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Aqara response exceeded the configured limit");
            } catch (IOException unavailable) {
                return retry(FailureKind.AVAILABILITY, "Aqara request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/aqara/operation-definitions.json";
        try (InputStream input = DeviceList.class.getResourceAsStream(resource)) {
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

    private static ProviderHttpRequest signedRequest(
            String baseUrl,
            long pageNum,
            long pageSize,
            Credentials account,
            String nonce,
            String time) {
        String message =
                "Accesstoken="
                        + account.accessToken.reveal()
                        + "&Appid="
                        + account.appId
                        + "&Keyid="
                        + account.keyId
                        + "&Nonce="
                        + nonce
                        + "&Time="
                        + time
                        + account.appKey.reveal();
        String signature;
        try {
            signature =
                    hex(
                            java.security.MessageDigest.getInstance("MD5")
                                    .digest(
                                            message.toLowerCase(java.util.Locale.ROOT)
                                                    .getBytes(
                                                            java.nio.charset.StandardCharsets
                                                                    .US_ASCII)));
        } catch (java.security.NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("Aqara signing algorithm unavailable", unavailable);
        }
        String body =
                "{\"intent\":\"query.device.info\",\"data\":{\"pageNum\":"
                        + pageNum
                        + ",\"pageSize\":"
                        + pageSize
                        + "}}";
        return ProviderHttpRequest.newBuilder("POST", baseUrl + "/v3.0/open/api")
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .header("Accesstoken", account.accessToken.reveal())
                .header("Appid", account.appId)
                .header("Keyid", account.keyId)
                .header("Nonce", nonce)
                .header("Time", time)
                .header("Sign", signature)
                .body(body.getBytes(java.nio.charset.StandardCharsets.UTF_8))
                .build();
    }

    private static String hex(byte[] bytes) {
        StringBuilder value = new StringBuilder(bytes.length * 2);
        for (byte b : bytes)
            value.append(Character.forDigit((b & 255) >>> 4, 16))
                    .append(Character.forDigit(b & 15, 16));
        return value.toString();
    }

    private static boolean validCredentials(Credentials account) {
        return opaque(account.appId)
                && opaque(account.keyId)
                && opaque(account.appKey.reveal())
                && opaque(account.accessToken.reveal());
    }

    private static boolean opaque(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 512
                && value.chars().allMatch(ch -> ch >= 33 && ch <= 126);
    }

    private static QueryAttempt<DevicePage> decodePage(
            byte[] body, long pageNum, long pageSize, Duration delay) throws IOException {
        JsonNode doc = DeviceResponseFields.decode(body), code = doc.path("code");
        if (!code.isIntegralNumber()) return invalid();
        long number = code.longValue();
        if (number == 429)
            return retry(FailureKind.RATE_LIMIT, "Aqara rate limited the request", delay);
        if (number == 100 || number == 104 || number == 500 || number == 501)
            return retry(FailureKind.AVAILABILITY, "Aqara is temporarily unavailable", delay);
        if (number != 0)
            return failed(
                    "providerRejected",
                    codeFailure(number),
                    "Aqara rejected the query with code " + number);
        JsonNode result = doc.path("result"), data = result.path("data");
        long count = result.path("totalcount").asLong(0);
        if (count < 0 || !data.isArray() || data.size() > pageSize) return invalid();
        java.util.List<Device> devices = new java.util.ArrayList<>();
        for (JsonNode row : data) {
            String id = text(row, "did"), model = text(row, "model");
            long state = row.path("state").asLong(-1);
            if (id.isEmpty() || model.isEmpty() || (state != 0 && state != 1)) return invalid();
            devices.add(
                    new Device(
                            id,
                            text(row, "devicename"),
                            model,
                            row.path("modeltype").asLong(0),
                            state == 1,
                            text(row, "firmwareversion"),
                            text(row, "positionid"),
                            text(row, "parentdid"),
                            text(row, "timezone")));
        }
        return QueryAttempt.branch(
                "listed", new DevicePage(count, pageNum, pageSize, devices), Receipt.empty());
    }

    private static String text(JsonNode row, String name) {
        return row.path(name).asText("");
    }

    private static FailureKind httpFailure(int status) {
        switch (status) {
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            case 400:
            case 404:
                return FailureKind.VALIDATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static FailureKind codeFailure(long code) {
        if (code < 0 || code > Integer.MAX_VALUE) return FailureKind.PROVIDER_REJECTION;
        switch ((int) code) {
            case 106:
            case 107:
            case 108:
            case 109:
            case 804:
            case 2002:
            case 2004:
            case 2005:
                return FailureKind.AUTHENTICATION;
            case 403:
            case 603:
            case 706:
            case 717:
            case 755:
            case 756:
            case 803:
            case 2008:
            case 2010:
            case 2013:
            case 2014:
                return FailureKind.AUTHORIZATION;
            case 101:
            case 102:
            case 103:
            case 105:
            case 302:
            case 303:
            case 304:
            case 305:
            case 306:
            case 604:
                return FailureKind.VALIDATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static QueryAttempt<DevicePage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid device list response");
    }

    private static QueryAttempt<DevicePage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new DevicePage(0, 0, 0, null),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<DevicePage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
