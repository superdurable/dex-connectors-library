// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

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
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionNotSelectedException;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialBrokerRejectedException;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ObjectNotFoundException;
import io.superdurable.dexconnectors.sdk.projectconfig.RefreshingProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.projectconfig.RejectedCredentialNotRefreshedException;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderTransportException;
import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Collections;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.regex.Pattern;

/** Executes Microsoft Graph mailbox operations using call-time credentials. Instances are thread-safe. */
public final class OutlookMailClient {
    static final String CONNECTOR_ID = "outlook-mail";
    static final String PROVIDER = "microsoft";
    static final String GRAPH_PROVIDER = "microsoft-graph";
    static final String GRAPH_API = "https://graph.microsoft.com/v1.0";
    static final String DELEGATED = "microsoft-oauth";
    static final String APP_ONLY = "app-only";
    static final long DEFAULT_LIMIT = 4_194_304L;
    static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(20);
    static final Duration TOKEN_TIMEOUT = Duration.ofSeconds(8);
    private static final String RESOURCE = "/META-INF/dex-connectors/microsoft/outlook-mail/";
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final Pattern GUID = Pattern.compile("[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}");
    private static final Pattern INVALID_MAILBOX_CHARACTER = Pattern.compile("[/?#%'\\\\]");

    private final CredentialProvider<OutlookCredentials> credentials;
    private final CredentialRefreshDriver<OutlookCredentials> refresh;
    private final ProviderHttpTransport transport;
    private final String mailbox;
    private final long responseLimit;
    private final Clock clock;

    /**
     * Bind an Outlook Mail credential provider using the default Graph response limit and public HTTPS.
     *
     * @param credentials call-time credential provider
     * @param mailbox Entra object ID or bare mailbox address for app-only access. Blank for delegated access.
     */
    public OutlookMailClient(CredentialProvider<OutlookCredentials> credentials, String mailbox) {
        this(credentials, mailbox, DEFAULT_LIMIT,
                new ProviderHttpClient(REQUEST_TIMEOUT, AddressPolicy.PUBLIC_HTTPS),
                new ProviderHttpClient(TOKEN_TIMEOUT, AddressPolicy.PUBLIC_HTTPS), Clock.systemUTC());
    }

    OutlookMailClient(CredentialProvider<OutlookCredentials> credentials, String mailbox, long responseLimit,
            ProviderHttpTransport transport, ProviderHttpTransport tokens, Clock clock) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.clock = Objects.requireNonNull(clock);
        this.mailbox = MessageRequests.strip(Objects.requireNonNull(mailbox));
        if (!this.mailbox.isEmpty() && !GUID.matcher(this.mailbox).matches()
                && (INVALID_MAILBOX_CHARACTER.matcher(this.mailbox).find() || !MessageRequests.isBareAddress(this.mailbox))) {
            throw new IllegalArgumentException("Outlook Mail mailbox must be a mailbox address or Entra object ID");
        }
        if (responseLimit < 1) throw new IllegalArgumentException("Microsoft Graph response limit must be positive");
        this.responseLimit = responseLimit;
        this.refresh = new ManifestCredentialRefreshDriver<>("Microsoft", AUTHORIZATION, OutlookCredentials.ACCESSOR,
                Objects.requireNonNull(tokens));
    }

    /**
     * Bind a stored project connection and use its refreshable credentials and mailbox configuration.
     *
     * @param project loaded Dex connection configuration and credential storage
     * @param connectionName Outlook Mail logical connection name
     * @return the bound Outlook Mail client
     * @throws IllegalArgumentException if the connection is absent or has invalid settings
     */
    public static OutlookMailClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName,
                new ProviderHttpClient(REQUEST_TIMEOUT, AddressPolicy.PUBLIC_HTTPS),
                new ProviderHttpClient(TOKEN_TIMEOUT, AddressPolicy.PUBLIC_HTTPS), Clock.systemUTC());
    }

    static OutlookMailClient fromProject(LoadedProject project, String connectionName,
            ProviderHttpTransport graph, ProviderHttpTransport tokens, Clock clock) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(item -> CONNECTOR_ID.equals(item.getConnectorId()) && connectionName.equals(item.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("Outlook Mail connection is missing"));
        if (!PROVIDER.equals(connection.getProvider())) throw new IllegalArgumentException("Outlook Mail provider differs");
        String method = connection.getAuthMethodId();
        if (!DELEGATED.equals(method) && !APP_ONLY.equals(method))
            throw new IllegalArgumentException("Unknown Outlook Mail authorization method");
        JsonNode settings = connection.getConfiguration();
        Iterator<String> names = settings.fieldNames();
        while (names.hasNext()) {
            String name = names.next();
            if (!"maxResponseBytes".equals(name) && !("mailbox".equals(name) && APP_ONLY.equals(method)))
                throw new IllegalArgumentException("Unknown Outlook Mail setting");
        }
        JsonNode mailbox = settings.path("mailbox");
        if (APP_ONLY.equals(method) && (!mailbox.isTextual() || MessageRequests.strip(mailbox.textValue()).isEmpty()))
            throw new IllegalArgumentException("App-only Outlook Mail requires a mailbox");
        CredentialProvider<OutlookCredentials> source = new RefreshingProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey(CONNECTOR_ID, connectionName),
                body -> OutlookCredentials.fromMaterial(body, method), OutlookCredentials::toMaterial);
        return new OutlookMailClient(source, mailbox.asText(""), responseLimit(settings.path("maxResponseBytes")),
                graph, tokens, clock);
    }

    /** Bind the paginated message-summary Query.
     * @return the bound search
     */
    public Query<SearchMessagesInput, SearchMessagesOutput> searchMessages() {
        return OutlookMailQueries.search(this);
    }

    /** Bind the single-message read Query.
     * @return the bound message read
     */
    public Query<GetMessageInput, Message> getMessage() {
        return OutlookMailQueries.get(this);
    }

    /**
     * Bind a move that checks the current folder before dispatch.
     *
     * @return the bound Mutation
     */
    public Mutation<MoveMessageInput, MovedMessage> moveMessage() {
        return OutlookMailUpdates.move(this);
    }

    /**
     * Bind an absolute message state update.
     *
     * @return the bound Mutation
     */
    public Mutation<SetMessageFlagsInput, MessageFlags> setMessageFlags() {
        return OutlookMailUpdates.setFlags(this);
    }

    /**
     * Bind a new plain-text message send with a durable draft checkpoint.
     *
     * @return the bound Mutation
     */
    public Mutation<SendMessageInput, SentMessage> sendMessage() {
        return OutlookMailDelivery.send(this);
    }

    /**
     * Bind a threaded reply using a durable draft checkpoint.
     *
     * @return the bound Mutation
     */
    public Mutation<ReplyToMessageInput, SentMessage> replyToMessage() {
        return OutlookMailDelivery.reply(this);
    }

    Session openSession(Call call) throws InterruptedException {
        OutlookCredentials material;
        try {
            material = Credentials.resolveCredential(credentials, call, refresh);
        } catch (ReauthorizationRequiredException | ConnectionNotSelectedException
                | CredentialBrokerRejectedException | ObjectNotFoundException revoked) {
            return new Session(call, GraphResponse.failure(GraphResponse.Outcome.REJECTED, FailureKind.AUTHENTICATION));
        } catch (IllegalArgumentException malformed) {
            return new Session(call, GraphResponse.failure(GraphResponse.Outcome.DEFECT, FailureKind.AUTHENTICATION));
        } catch (IOException unavailable) {
            return new Session(call, GraphResponse.failure(GraphResponse.Outcome.RETRY, FailureKind.AVAILABILITY));
        }
        if (!usable(material))
            return new Session(call, GraphResponse.failure(GraphResponse.Outcome.DEFECT, FailureKind.AUTHENTICATION));
        if (APP_ONLY.equals(material.authMethod) && mailbox.isEmpty())
            return new Session(call, GraphResponse.failure(GraphResponse.Outcome.DEFECT, FailureKind.VALIDATION));
        return new Session(call, material);
    }

    private static boolean usable(OutlookCredentials material) {
        return material != null && (DELEGATED.equals(material.authMethod) || APP_ONLY.equals(material.authMethod))
                && ProviderHttp.isHeaderSafeCredential(material.accessToken.reveal());
    }

    private static long responseLimit(JsonNode limit) {
        if (limit.isMissingNode() || limit.isNull() || limit.isTextual() && limit.textValue().isEmpty()) return DEFAULT_LIMIT;
        if (!limit.isIntegralNumber() || !limit.canConvertToLong() || limit.longValue() < 0)
            throw new IllegalArgumentException("Invalid Microsoft Graph response limit");
        return limit.longValue() == 0 ? DEFAULT_LIMIT : limit.longValue();
    }

    private static String queryString(Map<String, String> query) {
        if (query.isEmpty()) return "";
        Map<String, List<String>> values = new LinkedHashMap<>();
        query.forEach((parameter, value) -> values.put(parameter, Collections.singletonList(value)));
        return "?" + ProviderHttp.encodeQueryValues(values);
    }

    Instant now() { return clock.instant(); }

    static QueryDefinition definition(String operation) {
        try {
            QueryDefinition definition = MessageResults.JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException malformed) {
            throw new IllegalStateException("Outlook Mail Query definition is invalid", malformed);
        }
    }

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition = MessageResults.JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException malformed) {
            throw new IllegalStateException("Outlook Mail Mutation definition is invalid", malformed);
        }
    }

    private static JsonNode resource(String name) {
        try (InputStream stream = OutlookMailClient.class.getResourceAsStream(RESOURCE + name)) {
            if (stream == null) throw new IllegalStateException("Outlook Mail resource is missing: " + name);
            return MessageResults.JSON.readTree(stream);
        } catch (IOException malformed) {
            throw new IllegalStateException("Outlook Mail resource is invalid: " + name, malformed);
        }
    }

    final class Session {
        private final Call call;
        private OutlookCredentials material;
        private final String root;
        private boolean triedRefresh;
        private final GraphResponse sessionError;

        private Session(Call call, OutlookCredentials material) {
            this.call = call;
            this.material = material;
            this.root = DELEGATED.equals(material.authMethod) ? "/me"
                    : "/users/" + ProviderHttp.percentEncode(mailbox, "@=&+:$");
            this.sessionError = null;
        }

        private Session(Call call, GraphResponse sessionError) {
            this.call = call;
            this.root = "";
            this.sessionError = sessionError;
        }

        GraphResponse sessionError() { return sessionError; }

        GraphResponse get(String path, Map<String, String> query, URI cursor, boolean prefersText)
                throws InterruptedException {
            return exchange("GET", path, query, cursor, null, prefersText);
        }

        GraphResponse write(String method, String path, JsonNode payload) throws InterruptedException {
            return exchange(method, path, Collections.emptyMap(), null, payload, false);
        }

        private GraphResponse exchange(String method, String path, Map<String, String> query, URI cursor,
                JsonNode payload, boolean prefersText) throws InterruptedException {
            if (sessionError != null) return sessionError;
            String target = cursor == null ? GRAPH_API + root + path + queryString(query) : cursor.toASCIIString();
            GraphResponse response = send(method, target, payload, prefersText);
            if (response.status != 401 || triedRefresh || !(credentials instanceof RejectedCredentialRefreshingProvider))
                return response;
            triedRefresh = true;
            try {
                OutlookCredentials replacement = Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
                if (usable(replacement) && material.authMethod.equals(replacement.authMethod)) {
                    material = replacement;
                    return send(method, target, payload, prefersText);
                }
            } catch (ReauthorizationRequiredException | ConnectionNotSelectedException | CredentialBrokerRejectedException
                    | RejectedCredentialNotRefreshedException | IllegalArgumentException | IOException failedRefresh) {
                return response;
            }
            return response;
        }

        private GraphResponse send(String method, String target, JsonNode payload, boolean prefersText) throws InterruptedException {
            String token = material.accessToken.reveal();
            String prefer = "IdType=\"ImmutableId\"";
            if (prefersText) prefer += ", outlook.body-content-type=\"text\"";
            ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, target)
                    .header("Accept", "application/json")
                    .header("Authorization", "Bearer " + token)
                    .header("Prefer", prefer);
            if (payload != null) {
                request.header("Content-Type", "application/json")
                        .body(payload.toString().getBytes(StandardCharsets.UTF_8));
            } else if ("POST".equals(method)) {
                request.body(new byte[0]);
            }
            try (ProviderHttpResponse response = transport.send(request.build())) {
                return GraphResponse.classify(response, responseLimit, token, now());
            } catch (ProviderTransportException failed) {
                return GraphResponse.failure(
                        failed.isProvablyNotSent() ? GraphResponse.Outcome.RETRY : GraphResponse.Outcome.AMBIGUOUS,
                        FailureKind.TRANSPORT, failed.getStatusCode() == null ? 0 : failed.getStatusCode(), Duration.ZERO, "");
            } catch (AddressRefusalException refused) {
                return GraphResponse.failure(GraphResponse.Outcome.RETRY, FailureKind.TRANSPORT);
            } catch (IOException failed) {
                return GraphResponse.failure(GraphResponse.Outcome.AMBIGUOUS, FailureKind.TRANSPORT);
            }
        }
    }
}
