// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.iflytek;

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

/** The Spark chat completion query and its operation-specific Dex Step configuration. */
public final class SparkChat {
    private static final String CONNECTOR = "iflytek";
    private static final String OPERATION = "createChatCompletion";
    static final ObjectMapper JSON = new ObjectMapper();
    private static final QueryDefinition DEFINITION = loadDefinition();

    private SparkChat() {}

    /** Concrete Dex Step input for the chat completion. */
    public static final class CreateChatCompletionResult extends QueryResult<ChatCompletion> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateChatCompletionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ChatCompletion value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the chat completion query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            CreateChatCompletionInput,
                            ChatCompletion,
                            CreateChatCompletionResult>
                    newCreateChatCompletionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<CreateChatCompletionInput, ChatCompletion> operation,
                            ConnectionRef connection,
                            Function<I, CreateChatCompletionInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Spark connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateChatCompletionResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static CreateChatCompletionOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "iflytek".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Spark connection is missing"));
        if (!"iflytek".equals(selected.getProvider()))
            throw new IllegalArgumentException("Spark connection provider differs");
        String baseUrl = "https://spark-api-open.xf-yun.com";
        String model = "lite";
        long maxOutputTokens = 512;
        long timeout = 45000000000L;
        long limit = 131072L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Spark base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "model":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Spark model");
                    if (!value.textValue().isEmpty()) model = value.textValue();
                    break;
                case "maxOutputTokens":
                    maxOutputTokens = positiveSetting(value, maxOutputTokens);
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
                        throw new IllegalArgumentException("Invalid Spark response limit");
                    limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Spark configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("iflytek", connectionName),
                        material -> {
                            if (material.size() != 1)
                                throw new IllegalArgumentException("Invalid Spark credentials");
                            return new SecretString(credentialField(material, "apiPassword"));
                        },
                        null);
        return new CreateChatCompletionOperation(
                baseUrl,
                model,
                maxOutputTokens,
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
        if (!value.isTextual()) throw new IllegalArgumentException("Missing Spark credential");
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
        if (offset == source.length()) throw new IllegalArgumentException("Invalid Spark timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt()) throw new IllegalArgumentException("Invalid Spark timeout");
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
            throw new IllegalArgumentException("Invalid Spark timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Spark numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Bind the Spark completion query to a host, model, and per-call credential source. */
    public static final class CreateChatCompletionOperation
            implements Query<CreateChatCompletionInput, ChatCompletion> {
        private final String endpoint, model;
        private final long maxOutputTokens, maximumBytes;
        private final CredentialProvider<SecretString> passwords;
        private final ProviderHttpTransport transport;

        /**
         * Bind a model and limit of 1–4096 generated tokens. Each complete response is bounded in
         * bytes.
         */
        public CreateChatCompletionOperation(
                String baseUrl,
                String model,
                long maxOutputTokens,
                CredentialProvider<SecretString> passwords,
                ProviderHttpTransport transport,
                long maximumBytes) {
            String root = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(root).getRawPath().isEmpty())
                throw new IllegalArgumentException("Spark API URL must be a host root");
            if (!java.util.Arrays.asList("lite", "generalv3", "pro-128k", "4.0Ultra")
                            .contains(model)
                    || maxOutputTokens < 1
                    || maxOutputTokens > 4096
                    || maximumBytes <= 0)
                throw new IllegalArgumentException("Invalid Spark model or request limits");
            this.endpoint = root + "/v1/chat/completions";
            this.model = model;
            this.maxOutputTokens = maxOutputTokens;
            this.maximumBytes = maximumBytes;
            this.passwords = Objects.requireNonNull(passwords);
            this.transport = Objects.requireNonNull(transport);
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ChatCompletion> invoke(Call call, CreateChatCompletionInput input)
                throws InterruptedException {
            if (input == null || !validPrompt(input.prompt))
                return failed(
                        "defect",
                        FailureKind.VALIDATION,
                        "Spark prompt must contain 1 to 2000 UTF-8 characters");
            SecretString password;
            try {
                password = passwords.resolve(call);
            } catch (IOException | RuntimeException missing) {
                password = null;
            }
            if (password == null
                    || password.reveal().isEmpty()
                    || password.reveal().matches("(?s).*[ \r\n].*"))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Spark APIPassword is unavailable or invalid");
            com.fasterxml.jackson.databind.node.ObjectNode payload =
                    JSON.createObjectNode()
                            .put("model", model)
                            .put("stream", false)
                            .put("max_tokens", maxOutputTokens);
            payload.putArray("messages")
                    .addObject()
                    .put("role", "user")
                    .put("content", input.prompt);
            byte[] body;
            Duration delay;
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", endpoint)
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("Authorization", "Bearer " + password.reveal())
                            .body(
                                    payload.toString()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8))
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429)
                    return retry(FailureKind.RATE_LIMIT, "Spark rate limited the request", delay);
                if (status == 408 || status >= 500)
                    return retry(
                            FailureKind.AVAILABILITY, "Spark is temporarily unavailable", delay);
                body = response.readBoundedBody(maximumBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Spark rejected HTTP " + status);
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Spark response exceeds the configured size limit");
            } catch (IOException | IllegalArgumentException unavailable) {
                return retry(FailureKind.TRANSPORT, "Spark request failed", Duration.ZERO);
            }
            try {
                String text =
                        java.nio.charset.StandardCharsets.UTF_8
                                .newDecoder()
                                .decode(java.nio.ByteBuffer.wrap(body))
                                .toString();
                JsonNode response = SparkResponseFields.decode(text);
                JsonNode code = response.path("code");
                if (!code.isIntegralNumber()) return invalid();
                long value = code.longValue();
                if (value == 10007 || value == 11202 || value == 11203)
                    return retry(FailureKind.RATE_LIMIT, "Spark rate limited generation", delay);
                if (value != 0)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Spark rejected generation with code " + value);
                JsonNode choices = response.path("choices"),
                        message = choices.path(0).path("message"),
                        usage = response.path("usage");
                String content = message.path("content").asText("");
                if (choices.size() != 1
                        || !"assistant".equals(message.path("role").asText())
                        || content.isEmpty()
                        || content.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 65536
                        || !usage.isObject()) return invalid();
                long prompt = usage.path("prompt_tokens").asLong(),
                        completion = usage.path("completion_tokens").asLong(),
                        total = usage.path("total_tokens").asLong();
                if (prompt < 0 || completion < 0 || total < 0) return invalid();
                return QueryAttempt.branch(
                        "completed",
                        new ChatCompletion(content, model, prompt, completion, total),
                        Receipt.empty());
            } catch (IOException | IllegalArgumentException malformed) {
                return invalid();
            }
        }

        private static boolean validPrompt(String prompt) {
            return prompt != null
                    && prompt.codePointCount(0, prompt.length()) <= 2000
                    && !prompt.matches("(?U)\\s*")
                    && prompt.codePoints().noneMatch(c -> c >= 0xd800 && c <= 0xdfff);
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/iflytek/operation-definitions.json";
        try (InputStream input = SparkChat.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ChatCompletion> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid Spark chat response");
    }

    private static QueryAttempt<ChatCompletion> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ChatCompletion("", "", 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ChatCompletion> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
