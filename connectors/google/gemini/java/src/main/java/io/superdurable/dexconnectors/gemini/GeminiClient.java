// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Gemini operation binding. */
public final class GeminiClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://generativelanguage.googleapis.com/v1beta";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<SecretString> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;
  final String model;
  static final String DEFAULT_MODEL = "gemini-3.5-flash-lite";

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public GeminiClient(CredentialProvider<SecretString> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(270), AddressPolicy.PUBLIC_HTTPS),
        8388608);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public GeminiClient(
      String baseUrl,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(baseUrl, credentials, transport, maxResponseBytes, DEFAULT_MODEL);
  }

  private GeminiClient(
      String baseUrl,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      String model) {
    this.model =
        GenerateContentQuery.modelId(model.trim().isEmpty() ? DEFAULT_MODEL : model.trim());
    String origin = baseUrl.isEmpty() ? DEFAULT_ORIGIN : ProviderHttp.validateBaseUrl(baseUrl);
    if (origin.endsWith("/")) origin = origin.substring(0, origin.length() - 1);
    this.origin = origin;
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Gemini response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static GeminiClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static GeminiClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "gemini".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Gemini connection is missing"));
    if (!"google".equals(selected.getProvider()))
      throw new IllegalArgumentException("Gemini connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    String model = DEFAULT_MODEL;
    long limit = 8388608;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "model":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Gemini model");
          model = value.textValue();
          break;
        case "endpoint":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Gemini endpoint");
          baseUrl = value.textValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Gemini response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Gemini configuration field");
      }
    }
    ProjectCredentialProvider<SecretString> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("gemini", connectionName),
            material -> {
              if (material.size() != 1 || !material.path("api_key").isTextual())
                throw new IllegalArgumentException("Invalid Gemini credential fields");
              return new SecretString(material.get("api_key").textValue());
            },
            null);
    return new GeminiClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(
                Duration.ofSeconds(270),
                baseUrl.startsWith("http://")
                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                    : AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit,
        model);
  }

  /** Bind the stateless generation Query. Each attempt may be billed by Gemini. */
  public Query<GenerateContentRequest, GenerateContentResponse> generateContent() {
    return new GenerateContentQuery(this);
  }

  /** List a bounded page of File Search stores. */
  public Query<ListFileSearchStoresInput, FileSearchStoresPage> listFileSearchStores() {
    return new ListFileSearchStoresQuery(this);
  }

  /** Look up a single File Search store by resource name. */
  public Query<GetFileSearchStoreInput, FileSearchStore> getFileSearchStore() {
    return new GetFileSearchStoreQuery(this);
  }

  /** Bind the bounded File Search store creation Mutation. */
  public Mutation<CreateFileSearchStoreInput, FileSearchStore> createFileSearchStore() {
    return new CreateFileSearchStoreOperation(this);
  }

  /** Bind the safe File Search store deletion Mutation. */
  public Mutation<DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput> deleteFileSearchStore() {
    return new DeleteFileSearchStoreOperation(this);
  }

  ProviderHttpRequest.Builder request(Call call, String method, String path)
      throws IOException, InterruptedException {
    String key = credentials.resolve(call).reveal();
    if (!key.matches("[!-~]+")) throw new IOException("Invalid Gemini API key");
    return ProviderHttpRequest.newBuilder(method, origin + path)
        .header("Accept", "application/json")
        .header("X-Goog-Api-Key", key);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Gemini operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        GeminiClient.class.getResourceAsStream("/META-INF/dex-connectors/google/gemini/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Gemini resource", e);
    }
  }
}
