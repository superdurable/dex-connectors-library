// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for TMDB read-only queries. */
public final class TMDBClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.themoviedb.org/3";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public TMDBClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private TMDBClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                2097152);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    TMDBClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid TMDB endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static TMDBClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "tmdb".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("TMDB connection is missing"));
        if (!"tmdb".equals(selected.getProvider()))
            throw new IllegalArgumentException("TMDB connection provider differs");
        long timeout = 15000000000L;
        long limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid TMDB base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid TMDB timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid TMDB response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown TMDB configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("tmdb", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new TMDBClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Bind the searchMovies query to this connection. */
    public Query<SearchMoviesInput, MoviePage> searchMovies() {
        return new CatalogQuery<>(
                this,
                "searchMovies",
                false,
                () -> new MoviePage(0, 0, 0, Collections.emptyList()),
                input -> CatalogQuery.searchPath("movie", input.query, input.page),
                (input, wire) -> CatalogResponse.moviePage(wire));
    }

    /** Bind the getMovie query to this connection. */
    public Query<GetMovieInput, Movie> getMovie() {
        return new CatalogQuery<>(
                this,
                "getMovie",
                true,
                () -> new Movie(0, "", "", ""),
                input -> CatalogQuery.lookupPath("movie", input.id),
                (input, wire) -> {
                    Movie value = CatalogResponse.movie(wire);
                    if (value.id != input.id)
                        throw new IllegalArgumentException("TMDB ID mismatch");
                    return value;
                });
    }

    /** Bind the searchTV query to this connection. */
    public Query<SearchTVInput, TVPage> searchTV() {
        return new CatalogQuery<>(
                this,
                "searchTV",
                false,
                () -> new TVPage(0, 0, 0, Collections.emptyList()),
                input -> CatalogQuery.searchPath("tv", input.query, input.page),
                (input, wire) -> CatalogResponse.tVPage(wire));
    }

    /** Bind the getTV query to this connection. */
    public Query<GetTVInput, TVSeries> getTV() {
        return new CatalogQuery<>(
                this,
                "getTV",
                true,
                () -> new TVSeries(0, "", "", ""),
                input -> CatalogQuery.lookupPath("tv", input.id),
                (input, wire) -> {
                    TVSeries value = CatalogResponse.tVSeries(wire);
                    if (value.id != input.id)
                        throw new IllegalArgumentException("TMDB ID mismatch");
                    return value;
                });
    }

    /** Bind the searchPeople query to this connection. */
    public Query<SearchPeopleInput, PeoplePage> searchPeople() {
        return new CatalogQuery<>(
                this,
                "searchPeople",
                false,
                () -> new PeoplePage(0, 0, 0, Collections.emptyList()),
                input -> CatalogQuery.searchPath("person", input.query, input.page),
                (input, wire) -> CatalogResponse.peoplePage(wire));
    }

    /** Bind the getPerson query to this connection. */
    public Query<GetPersonInput, Person> getPerson() {
        return new CatalogQuery<>(
                this,
                "getPerson",
                true,
                () -> new Person(0, "", "", ""),
                input -> CatalogQuery.lookupPath("person", input.id),
                (input, wire) -> {
                    Person value = CatalogResponse.person(wire);
                    if (value.id != input.id)
                        throw new IllegalArgumentException("TMDB ID mismatch");
                    return value;
                });
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid TMDB operation definition", error);
        }
    }

    String resolveKey(Call call) throws IOException, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null || !account.reveal().matches("[!-~]+")) throw new CredentialFailure();
        return account.reveal();
    }

    ProviderHttpResponse send(String apiKey, String path) throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("User-Agent", "superdurable-tmdb/0.1")
                        .header("Authorization", "Bearer " + apiKey)
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                TMDBClient.class.getResourceAsStream("/META-INF/dex-connectors/tmdb/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid TMDB resource", e);
        }
    }
}
