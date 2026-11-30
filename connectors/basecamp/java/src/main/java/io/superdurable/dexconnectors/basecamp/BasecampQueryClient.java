// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;

final class BasecampQueryClient {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
    private final String endpoint;
    private final ProviderHttpTransport transport;
    private final int maxResponseBytes;
    private final CredentialProvider<BasecampCredentials> credentials;
    private final ManifestCredentialRefreshDriver<BasecampCredentials> refresh;

    BasecampQueryClient(
            CredentialProvider<BasecampCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.endpoint = ProviderHttp.validateBaseUrl(baseUrl);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0) {
            throw new IllegalArgumentException("Basecamp response limit must be positive");
        }
        this.maxResponseBytes = maxResponseBytes;
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Basecamp",
                        AUTHORIZATION,
                        BasecampCredentials.FIELDS,
                        transport,
                        java.util.Collections.emptyMap(),
                        Instant::now);
    }

    static BasecampQueryClient fromProject(
            LoadedProject project, String connectionName, boolean resources) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "basecamp".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Basecamp connection is missing"));
        if (!"basecamp".equals(selected.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider differs");
        String base = "https://launchpad.37signals.com";
        String resourceBase = "https://3.basecampapi.com";
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Basecamp API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "apiBaseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException(
                                "Invalid Basecamp resource API URL setting");
                    if (!value.textValue().isEmpty()) resourceBase = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Basecamp timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Basecamp response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Basecamp configuration field");
            }
        }
        ProviderHttp.validateBaseUrl(base);
        ProviderHttp.validateBaseUrl(resourceBase);
        String endpoint = resources ? resourceBase : base;
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(endpoint).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        CredentialProvider<BasecampCredentials> provider =
                BasecampCredentials.fromProject(project, connectionName);
        return new BasecampQueryClient(
                provider,
                endpoint,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit);
    }

    interface Decoder<O> {
        O decode(byte[] body) throws IOException;
    }

    <O> QueryAttempt<O> read(
            Call call, String path, boolean singular, Outcome<O> outcome, Decoder<O> decoder)
            throws InterruptedException {
        BasecampCredentials keys;
        try {
            keys = Credentials.resolveCredential(credentials, call, refresh);
        } catch (ReauthorizationRequiredException expired) {
            return outcome.failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Basecamp connection needs authorization");
        } catch (IOException | RuntimeException unavailable) {
            return outcome.retry(
                    FailureKind.TRANSPORT, "Basecamp credential resolution failed", Duration.ZERO);
        }
        if (keys == null || !ProviderHttp.isHeaderSafeCredential(keys.accessToken.reveal()))
            return outcome.failed(
                    "defect", FailureKind.AUTHENTICATION, "Invalid Basecamp credentials");
        String token = keys.accessToken.reveal();
        ProviderHttpRequest request =
                ProviderHttpRequest.newBuilder("GET", endpoint + path)
                        .header("Accept", "application/json")
                        .header("User-Agent", "Dex Connector (support@superdurable.io)")
                        .header("Authorization", "Bearer " + token)
                        .build();
        try (ProviderHttpResponse response = transport.send(request)) {
            int status = response.getStatusCode();
            boolean retryable = status == 429 || status == 408 || status >= 500;
            byte[] body;
            try {
                body = response.readBoundedBody(maxResponseBytes);
            } catch (BodyTooLargeException tooLarge) {
                if (retryable) return outcome.classifyStatus(response);
                return outcome.failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Basecamp response exceeded the configured limit");
            } catch (IOException interrupted) {
                if (retryable) return outcome.classifyStatus(response);
                throw interrupted;
            }
            if (containsAccessToken(body, token))
                return outcome.failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Basecamp response contained a credential");
            if (retryable) return outcome.classifyStatus(response);
            if (singular && status == 404)
                return outcome.failed(
                        "notFound", FailureKind.NOT_FOUND, "Basecamp resource does not exist");
            if (status != 200)
                return outcome.failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Basecamp rejected HTTP " + status);
            try {
                return QueryAttempt.branch(
                        singular ? "found" : "listed", decoder.decode(body), Receipt.empty());
            } catch (IOException malformed) {
                return outcome.failed(
                        "invalidResponse", FailureKind.PROTOCOL, "Basecamp returned invalid JSON");
            }
        } catch (IOException interrupted) {
            return outcome.retry(FailureKind.TRANSPORT, "Basecamp request failed", Duration.ZERO);
        }
    }

    static final class Outcome<O> {
        private final String operation;
        private final Supplier<O> empty;

        Outcome(String operation, Supplier<O> empty) {
            this.operation = operation;
            this.empty = empty;
        }

        QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty.get(),
                    Receipt.empty(),
                    new Failure(kind, "basecamp", operation, message));
        }

        QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "basecamp", operation, message), delay);
        }

        QueryAttempt<O> classifyStatus(ProviderHttpResponse response) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429)
                return retry(FailureKind.RATE_LIMIT, "Basecamp rate limited the request", delay);
            return retry(FailureKind.AVAILABILITY, "Basecamp is temporarily unavailable", delay);
        }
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

    private static JsonNode readResource(String name) {
        try (InputStream in =
                BasecampQueryClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/basecamp/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Basecamp resource", e);
        }
    }

    static QueryDefinition loadDefinition(String operation) {
        try {
            QueryDefinition definition =
                    JSON.treeToValue(DEFINITIONS.get(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }
}
