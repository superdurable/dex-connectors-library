// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.CredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.Credentials;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.ReauthorizationRequiredException;
import io.superdurable.dexconnectors.sdk.RejectedCredentialRefreshingProvider;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.RefreshingProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.projectconfig.RejectedCredentialNotRefreshedException;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.BodyTooLargeException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.io.IOException;
import java.io.InputStream;
import java.time.Duration;
import java.util.Objects;

/** Binds authenticated Zoho CRM operations to the connection's data center. */
public final class ZohoCrmClient {
    static final String CONNECTOR_ID = "zoho-crm";
    static final String PROVIDER = "zoho";
    static final long DEFAULT_LIMIT = 4_194_304;
    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(10);
    private static final Duration REFRESH_TIMEOUT = Duration.ofSeconds(8);
    private static final Duration OPERATION_TIMEOUT = Duration.ofSeconds(25);
    private static final String RESOURCE = "/META-INF/dex-connectors/zoho/crm/";
    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<ZohoCredentials> credentials;
    private final CredentialRefreshDriver<ZohoCredentials> refresh;
    private final ProviderHttpTransport requests;
    private final long responseLimit;
    private final String endpointOverride;

    /**
     * Bind a Zoho CRM credential source with the default HTTPS transport.
     *
     * @param credentials call-time credential provider
     */
    public ZohoCrmClient(CredentialProvider<ZohoCredentials> credentials) {
        this(credentials, DEFAULT_LIMIT, "",
                new ProviderHttpClient(REQUEST_TIMEOUT, AddressPolicy.PUBLIC_HTTPS),
                new ProviderHttpClient(REFRESH_TIMEOUT, AddressPolicy.PUBLIC_HTTPS));
    }

    ZohoCrmClient(CredentialProvider<ZohoCredentials> credentials, long maxResponseBytes,
            String endpointOverride, ProviderHttpTransport requests, ProviderHttpTransport tokenRequests) {
        this.credentials = Objects.requireNonNull(credentials);
        this.requests = Objects.requireNonNull(requests);
        this.responseLimit = maxResponseBytes;
        if (responseLimit <= 0) throw new IllegalArgumentException("Zoho CRM response limit must be positive");
        this.endpointOverride = endpointOverride.isEmpty() ? "" : ProviderHttp.validateBaseUrl(endpointOverride);
        this.refresh = new ManifestCredentialRefreshDriver<>(
                "Zoho CRM", AUTHORIZATION, ZohoCredentials.ACCESSOR, tokenRequests);
    }

    /**
     * Bind OAuth refresh and response limits from a hosted Dex project connection.
     *
     * @param project the loaded project configuration and credential store
     * @param connectionName the logical Zoho CRM connection name
     * @return a client bound to that connection
     * @throws IllegalArgumentException if the connection or settings are invalid
     */
    public static ZohoCrmClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, "",
                new ProviderHttpClient(REQUEST_TIMEOUT, AddressPolicy.PUBLIC_HTTPS),
                new ProviderHttpClient(REFRESH_TIMEOUT, AddressPolicy.PUBLIC_HTTPS));
    }

    static ZohoCrmClient fromProject(LoadedProject project, String connectionName, String localEndpoint,
            ProviderHttpTransport requests, ProviderHttpTransport tokens) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(item -> CONNECTOR_ID.equals(item.getConnectorId()) && connectionName.equals(item.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("Zoho CRM connection is missing"));
        if (!PROVIDER.equals(connection.getProvider()))
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        JsonNode settings = connection.getConfiguration();
        java.util.Iterator<String> names = settings.fieldNames();
        while (names.hasNext()) {
            if (!"maxResponseBytes".equals(names.next()))
                throw new IllegalArgumentException("Unknown Zoho CRM configuration field");
        }
        JsonNode limit = settings.path("maxResponseBytes");
        long bytes = DEFAULT_LIMIT;
        if (!limit.isMissingNode() && !limit.isNull() && !(limit.isTextual() && limit.textValue().isEmpty())) {
            if (!limit.isIntegralNumber() || !limit.canConvertToLong() || limit.longValue() < 0)
                throw new IllegalArgumentException("Invalid Zoho CRM response limit");
            if (limit.longValue() != 0) bytes = limit.longValue();
        }
        CredentialProvider<ZohoCredentials> source = new RefreshingProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey(CONNECTOR_ID, connectionName),
                material -> ZohoCredentials.fromMaterial(material, connection.getAuthMethodId()),
                ZohoCredentials::toMaterial);
        return new ZohoCrmClient(source, bytes, localEndpoint, requests, tokens);
    }

    /** Bind the typed COQL search Query.
     * @return the bound Query
     */
    public Query<FindRecordsInput, FindRecordsOutput> findRecords() {
        return ZohoQueries.find(this);
    }

    /** Bind the record-by-ID Query.
     * @return the bound Query
     */
    public Query<GetRecordInput, ZohoRecord> getRecord() {
        return ZohoQueries.get(this);
    }

    /** Bind the modified-records Query.
     * @return the bound Query
     */
    public Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> listModifiedRecords() {
        return ZohoQueries.modified(this);
    }

    /** Bind the module field metadata Query.
     * @return the bound Query
     */
    public Query<ListModuleFieldsInput, ListModuleFieldsOutput> listModuleFields() {
        return ZohoQueries.fields(this);
    }

    /**
     * Bind the upsert Mutation, which matches the input's duplicate-check values.
     *
     * @return the bound Mutation
     */
    public Mutation<UpsertRecordInput, UpsertRecordOutput> upsertRecord() {
        return ZohoMutations.upsert(this);
    }

    /**
     * Bind the update Mutation, which applies absolute field values to one record.
     *
     * @return the bound Mutation
     */
    public Mutation<UpdateRecordInput, UpdateRecordOutput> updateRecord() {
        return ZohoMutations.update(this);
    }

    CrmResponse exchange(Call call, String method, String path, byte[] payload) throws InterruptedException {
        return exchange(call, method, path, payload, false, false);
    }

    CrmResponse exchangeWrite(Call call, String method, String path, byte[] payload, boolean resendDuplicate)
            throws InterruptedException {
        return exchange(call, method, path, payload, true, resendDuplicate);
    }

    private CrmResponse exchange(Call call, String method, String path, byte[] payload,
            boolean isWrite, boolean resendDuplicate) throws InterruptedException {
        long start = System.nanoTime();
        final ZohoCredentials original;
        try {
            original = Credentials.resolveCredential(credentials, call, refresh);
        } catch (ReauthorizationRequiredException revoked) {
            return CrmResponse.failed("providerRejected", FailureKind.AUTHENTICATION);
        } catch (IllegalArgumentException malformed) {
            return CrmResponse.failed("defect", FailureKind.AUTHENTICATION);
        } catch (IOException unavailable) {
            return CrmResponse.failed("", FailureKind.AUTHENTICATION);
        }
        final String endpoint;
        try {
            endpoint = authorizedEndpoint(original);
        } catch (IllegalArgumentException malformed) {
            return CrmResponse.failed("defect", FailureKind.AUTHENTICATION);
        }
        Session session = new Session(original, endpoint, start);
        CrmResponse response = sendWithRefresh(call, session, method, path, payload);
        if (!isWrite) return response;
        response = response.withWriteError();
        if (resendDuplicate && "providerRejected".equals(response.failureBranch)
                && "DUPLICATE_DATA".equals(response.error.code)) {
            return sendWithRefresh(call, session, method, path, payload).withWriteError();
        }
        return response;
    }

    private CrmResponse sendWithRefresh(Call call, Session session, String method, String path, byte[] payload)
            throws InterruptedException {
        CrmResponse response = send(session.material, session.start, session.endpoint, method, path, payload);
        if (response.status != 401 || "OAUTH_SCOPE_MISMATCH".equals(response.error.code)
                || !(credentials instanceof RejectedCredentialRefreshingProvider)
                || remaining(session.start).compareTo(REFRESH_TIMEOUT) <= 0) return response;
        try {
            ZohoCredentials updated = Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
            if (updated != null && authorizationMethod(updated).equals(authorizationMethod(session.material))) {
                session.endpoint = authorizedEndpoint(updated);
                session.material = updated;
                return send(updated, session.start, session.endpoint, method, path, payload);
            }
        } catch (ReauthorizationRequiredException | RejectedCredentialNotRefreshedException
                | IllegalArgumentException | IOException failedRefresh) {
            // Keep the original provider rejection when its credential cannot be replaced.
            return response;
        }
        return response;
    }

    private CrmResponse send(ZohoCredentials material, long start, String endpoint,
            String method, String path, byte[] payload) throws InterruptedException {
        Duration available = remaining(start);
        if (available.isNegative() || available.isZero()) return CrmResponse.failed("", FailureKind.TRANSPORT);
        String token = material.accessToken.reveal();
        ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, endpoint + path)
                .header("Accept", "application/json").header("Authorization", "Zoho-oauthtoken " + token)
                .timeout(available.compareTo(REQUEST_TIMEOUT) < 0 ? available : REQUEST_TIMEOUT);
        if (payload != null) request.header("Content-Type", "application/json").body(payload);
        try (ProviderHttpResponse response = requests.send(request.build())) {
            int status = response.getStatusCode();
            boolean success = status >= 200 && status < 300;
            byte[] body;
            try {
                body = response.readBoundedBody(success ? responseLimit : ProviderHttp.MAX_ERROR_BODY_BYTES);
            } catch (BodyTooLargeException oversized) {
                if (success) return CrmResponse.failed("invalidResponse", FailureKind.RESPONSE_TOO_LARGE);
                body = new byte[0];
            }
            if (CrmResponse.containsCredential(body, token)) {
                if (success) return CrmResponse.failed("invalidResponse", FailureKind.PROTOCOL);
                body = new byte[0];
            }
            return new CrmResponse(status, response.getHeaders(), body);
        } catch (IOException | AddressRefusalException unavailable) {
            return CrmResponse.failed("", FailureKind.TRANSPORT);
        }
    }

    private String authorizedEndpoint(ZohoCredentials material) {
        if (material == null || !ProviderHttp.isHeaderSafeCredential(material.accessToken.reveal()))
            throw new IllegalArgumentException("Invalid Zoho CRM access token");
        String methodId = authorizationMethod(material);
        for (JsonNode method : AUTHORIZATION.path("methods")) {
            if (!methodId.equals(method.path("id").textValue())) continue;
            JsonNode rules = method.requiredAt("/oauth2/refresh/responseURLValidation");
            String domain = material.apiDomain.isEmpty() ? rules.required("defaultURL").textValue() : material.apiDomain;
            if (domain.endsWith("/")) domain = domain.substring(0, domain.length() - 1);
            for (JsonNode host : rules.required("allowedHosts")) {
                if (domain.equals("https://" + host.textValue()))
                    return endpointOverride.isEmpty() ? domain + "/crm/v8" : endpointOverride;
            }
            break;
        }
        throw new IllegalArgumentException("Zoho CRM API domain differs from authorized data center");
    }

    private static String authorizationMethod(ZohoCredentials material) {
        return material.authMethod.isEmpty() ? AUTHORIZATION.required("defaultMethod").textValue() : material.authMethod;
    }

    private static Duration remaining(long start) {
        return OPERATION_TIMEOUT.minusNanos(System.nanoTime() - start);
    }

    static QueryDefinition definition(String operation) {
        try {
            QueryDefinition definition = RecordResults.JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException malformed) {
            throw new IllegalStateException("Invalid Zoho CRM operation definition", malformed);
        }
    }

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition = RecordResults.JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException malformed) {
            throw new IllegalStateException("Invalid Zoho CRM mutation definition", malformed);
        }
    }

    private static final class Session {
        private ZohoCredentials material;
        private String endpoint;
        private final long start;

        private Session(ZohoCredentials material, String endpoint, long start) {
            this.material = material;
            this.endpoint = endpoint;
            this.start = start;
        }
    }

    private static JsonNode readResource(String name) {
        try (InputStream content = ZohoCrmClient.class.getResourceAsStream(RESOURCE + name)) {
            if (content == null) throw new IllegalStateException("Missing Zoho CRM resource");
            return RecordResults.JSON.readTree(content);
        } catch (IOException malformed) {
            throw new IllegalStateException("Invalid Zoho CRM resource", malformed);
        }
    }
}
