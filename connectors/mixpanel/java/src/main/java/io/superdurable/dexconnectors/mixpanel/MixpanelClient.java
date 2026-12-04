// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/** Mixpanel project binding shared by all operations. Credentials are resolved on each dispatch. */
public final class MixpanelClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = definitions();
    final Config config;
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;

    /** Project identifier, regional endpoints and HTTP bounds for a Mixpanel connection. */
    public static final class Config {
        final long projectId, maxResponseBytes;
        final String baseUrl, exportBaseUrl, queryBaseUrl;
        final Duration timeout;

        /** Use the US endpoints, a 15-second request timeout and a 2 MiB response limit. */
        public Config(long projectId) {
            this(projectId, "", "", "", Duration.ofSeconds(15), 2097152);
        }

        /** Blank endpoint values select the US region. Zero bounds select the manifest defaults. */
        public Config(
                long projectId,
                String baseUrl,
                String exportBaseUrl,
                String queryBaseUrl,
                Duration timeout,
                long maxResponseBytes) {
            if (projectId <= 0
                    || maxResponseBytes < 0
                    || Objects.requireNonNull(timeout).isNegative())
                throw new IllegalArgumentException("Invalid Mixpanel project ID or HTTP bounds");
            this.projectId = projectId;
            this.baseUrl = endpoint(baseUrl, "https://api.mixpanel.com");
            this.exportBaseUrl = endpoint(exportBaseUrl, "https://data.mixpanel.com/api/2.0");
            this.queryBaseUrl = endpoint(queryBaseUrl, "https://mixpanel.com/api/query");
            this.timeout = timeout.isZero() ? Duration.ofSeconds(15) : timeout;
            this.maxResponseBytes = maxResponseBytes == 0 ? 2097152 : maxResponseBytes;
        }

        private static String endpoint(String value, String fallback) {
            return ProviderHttp.validateBaseUrl(
                    value == null || value.isEmpty() ? fallback : value);
        }
    }

    /** Private service-account material used solely for HTTP Basic authentication. */
    public static final class Credentials {
        private final SecretString username, secret;

        /** Bind the service account's username and secret. */
        public Credentials(SecretString username, SecretString secret) {
            this.username = Objects.requireNonNull(username);
            this.secret = Objects.requireNonNull(secret);
        }

        private String authorization() {
            String user = username.reveal(), password = secret.reveal();
            if (user.isEmpty()
                    || password.isEmpty()
                    || !ProviderHttp.isHeaderSafeCredential(user)
                    || !ProviderHttp.isHeaderSafeCredential(password))
                throw new IllegalArgumentException("Invalid service account");
            return "Basic "
                    + Base64.getEncoder()
                            .encodeToString(
                                    (user + ":" + password).getBytes(StandardCharsets.UTF_8));
        }
    }

    /** Bind settings and per-call credentials using the SDK HTTP transport. */
    public MixpanelClient(Config config, CredentialProvider<Credentials> credentials) {
        this(config, credentials, defaultTransport(config));
    }

    /** Bind settings, per-call credentials, and a caller-supplied transport. */
    public MixpanelClient(
            Config config,
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport) {
        this.config = Objects.requireNonNull(config);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
    }

    private static ProviderHttpTransport defaultTransport(Config config) {
        ProviderHttpClient publicClient =
                new ProviderHttpClient(config.timeout, AddressPolicy.PUBLIC_HTTPS);
        ProviderHttpClient localClient =
                new ProviderHttpClient(config.timeout, AddressPolicy.PRIVATE_NETWORK_HTTP);
        return request ->
                (request.getUrl().startsWith("http://") ? localClient : publicClient).send(request);
    }

    /** Load the named project's ordinary settings and resolve private material at call time. */
    public static MixpanelClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                c ->
                                        "mixpanel".equals(c.getConnectorId())
                                                && name.equals(c.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Mixpanel connection missing"));
        if (!"mixpanel".equals(selected.getProvider()))
            throw new IllegalArgumentException("Unexpected Mixpanel provider");
        JsonNode settings = selected.getConfiguration();
        Set<String> known =
                new HashSet<>(
                        Arrays.asList(
                                "baseUrl",
                                "exportBaseUrl",
                                "queryBaseUrl",
                                "projectId",
                                "timeout",
                                "maxResponseBytes"));
        settings.fieldNames()
                .forEachRemaining(
                        field -> {
                            if (!known.contains(field))
                                throw new IllegalArgumentException("Unknown Mixpanel setting");
                        });
        Config config =
                new Config(
                        number(settings, "projectId"),
                        setting(settings, "baseUrl"),
                        setting(settings, "exportBaseUrl"),
                        setting(settings, "queryBaseUrl"),
                        Duration.ofNanos(number(settings, "timeout")),
                        number(settings, "maxResponseBytes"));
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("mixpanel", name),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("service_account_username").isTextual()
                                    || !material.path("service_account_secret").isTextual())
                                throw new IllegalArgumentException("Invalid service account");
                            return new Credentials(
                                    new SecretString(
                                            material.get("service_account_username").textValue()),
                                    new SecretString(
                                            material.get("service_account_secret").textValue()));
                        },
                        null);
        return new MixpanelClient(config, provider);
    }

    private static long number(JsonNode settings, String key) {
        JsonNode value = settings.get(key);
        if (value == null || (value.isTextual() && value.textValue().isEmpty())) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Mixpanel " + key);
        return value.longValue();
    }

    private static String setting(JsonNode settings, String key) {
        JsonNode value = settings.get(key);
        if (value == null) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid Mixpanel " + key);
        return value.textValue();
    }

    /** Bind TrackEvent to this project. */
    public Mutation<TrackEventInput, EventImportResult> trackEvent() {
        return new TrackEventOperation(this);
    }

    /** Bind ExportEvents to this project. */
    public Query<ExportEventsInput, ExportedEvents> exportEvents() {
        return new ExportEventsOperation(this);
    }

    /** Bind QueryProfiles to this project. */
    public Query<QueryProfilesInput, QueriedProfiles> queryProfiles() {
        return new QueryProfilesOperation(this);
    }

    /** Bind ListSavedCohorts to this project. */
    public Query<ListSavedCohortsInput, SavedCohorts> listSavedCohorts() {
        return new ListSavedCohortsOperation(this);
    }

    static <T> T definition(String operation, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(operation), type);
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Mixpanel operation metadata", e);
        }
    }

    private static JsonNode definitions() {
        try (InputStream stream =
                MixpanelClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/mixpanel/operation-definitions.json")) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException e) {
            throw new IllegalStateException("Missing Mixpanel resource", e);
        }
    }

    byte[] send(
            Call call,
            String operation,
            String method,
            String address,
            byte[] body,
            String contentType)
            throws DispatchFailure, InterruptedException {
        Credentials material;
        try {
            material = credentials.resolve(call);
        } catch (ReauthorizationRequiredException
                | ObjectNotFoundException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException terminal) {
            throw invalidCredentials();
        } catch (IOException | RuntimeException error) {
            String message = error.getMessage();
            if (credentials instanceof ProjectCredentialProvider
                    && error instanceof IllegalArgumentException
                    && ("project credential decoding failed".equals(message)
                            || "shared project credential decoding failed".equals(message)
                            || "expired project credential requires refresh".equals(message)))
                throw invalidCredentials();
            throw new DispatchFailure(
                    FailureKind.AVAILABILITY, "Mixpanel credentials are temporarily unavailable");
        }
        if (material == null) throw invalidCredentials();
        String authorization;
        try {
            authorization = material.authorization();
        } catch (IllegalArgumentException invalid) {
            throw invalidCredentials();
        }
        ProviderHttpRequest.Builder builder =
                ProviderHttpRequest.newBuilder(method, address)
                        .header("Authorization", authorization)
                        .header("Accept", "GET".equals(method) ? "text/plain" : "application/json");
        if (contentType != null) builder.header("Content-Type", contentType);
        if (body != null) builder.body(body);
        ProviderHttpResponse response;
        try {
            response = transport.send(builder.build());
        } catch (IOException e) {
            throw new DispatchFailure(FailureKind.TRANSPORT, "Mixpanel response is unavailable");
        }
        try (ProviderHttpResponse received = response) {
            int status = received.getStatusCode();
            if (status == 408 || status == 409 || status == 429 || status >= 500)
                throw new DispatchFailure(
                        FailureKind.AVAILABILITY,
                        "Mixpanel is temporarily unavailable",
                        ProviderHttp.parseRetryAfter(
                                received.getHeaders().first("Retry-After"), Instant.now()),
                        0);
            if (status != 200)
                throw new DispatchFailure(
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHORIZATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Mixpanel rejected " + actionName(operation) + " with HTTP " + status,
                        Duration.ZERO,
                        status);
            return received.readBoundedBody(config.maxResponseBytes);
        } catch (BodyTooLargeException e) {
            throw new DispatchFailure(
                    FailureKind.RESPONSE_TOO_LARGE, "Mixpanel response exceeded the limit");
        } catch (IOException e) {
            throw new DispatchFailure(
                    FailureKind.AVAILABILITY, "Mixpanel response was interrupted");
        }
    }

    private static DispatchFailure invalidCredentials() {
        return new DispatchFailure(
                FailureKind.AUTHENTICATION, "Mixpanel credentials are unavailable or invalid");
    }

    private static String actionName(String operation) {
        switch (operation) {
            case "queryProfiles":
                return "profile query";
            case "listSavedCohorts":
                return "cohort query";
            case "exportEvents":
                return "raw export";
            case "trackEvent":
                return "event import";
            default:
                throw new IllegalArgumentException("Unknown Mixpanel operation");
        }
    }
}
