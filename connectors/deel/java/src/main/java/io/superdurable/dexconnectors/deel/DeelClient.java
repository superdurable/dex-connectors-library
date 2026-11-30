// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Deel read-only queries. */
public final class DeelClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://api-staging.letsdeel.com/rest";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private final CredentialProvider<DeelCredentials> credentials;
  private final ProviderHttpTransport transport;
  private final long byteLimit;
  private final String origin;

  /** Bind the default provider endpoint and resolve credentials for each read. */
  public DeelClient(CredentialProvider<DeelCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public DeelClient(
      String baseUrl,
      CredentialProvider<DeelCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this.origin =
        ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl)
            .replaceAll("/+$", "");
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Deel response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static DeelClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static DeelClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "deel".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Deel connection is missing"));
    if (!"deel".equals(selected.getProvider()))
      throw new IllegalArgumentException("Deel connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Deel origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Deel timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Deel response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Deel configuration field");
      }
    }
    ProjectCredentialProvider<DeelCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("deel", connectionName),
            material -> {
              if (material.size() != 1 || !material.path("api_token").isTextual())
                throw new IllegalArgumentException("Invalid Deel credential fields");
              return new DeelCredentials(new SecretString(material.get("api_token").textValue()));
            },
            null);
    return new DeelClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(
                Duration.ofNanos(timeout),
                baseUrl.startsWith("http://")
                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                    : AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit);
  }

  /** Read one contract identity and workflow state. */
  public Query<GetContractInput, ContractStatus> getContract() {
    return new ContractQuery<>(
        this,
        "getContract",
        i -> ContractPages.contractPath(i.contractId, ""),
        (i, wire) -> ContractPages.contract(wire, i.contractId),
        ContractStatus::empty);
  }

  /** List one page of contract summaries. */
  public Query<ListContractsInput, ContractPage> listContracts() {
    return new ContractQuery<>(
        this,
        "listContracts",
        i -> ContractPages.pagePath("/contracts", "after_cursor", i.afterCursor, i.limit),
        (i, wire) -> ContractPages.contractPage(wire),
        ContractPage::empty);
  }

  /** List task identities and workflow states. */
  public Query<ListContractTasksInput, ContractTaskList> listContractTasks() {
    return new ContractQuery<>(
        this,
        "listContractTasks",
        i -> ContractPages.contractPath(i.contractId, "/tasks"),
        (i, wire) -> ContractPages.tasks(wire),
        ContractTaskList::empty);
  }

  /** List one page of amendment workflow states. */
  public Query<ListContractAmendmentsInput, ContractAmendmentPage> listContractAmendments() {
    return new ContractQuery<>(
        this,
        "listContractAmendments",
        i ->
            ContractPages.pagePath(
                ContractPages.contractPath(i.contractId, "/amendments"),
                "cursor",
                i.cursor,
                i.limit),
        (i, wire) -> ContractPages.amendments(wire),
        ContractAmendmentPage::empty);
  }

  /** List one page of standard termination reasons. */
  public Query<ListTerminationReasonsInput, TerminationReasonPage> listTerminationReasons() {
    return new ContractQuery<>(
        this,
        "listTerminationReasons",
        i -> ContractPages.pagePath("/contracts/termination-reasons", "cursor", i.cursor, i.limit),
        (i, wire) -> ContractPages.reasons(wire),
        TerminationReasonPage::empty);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Deel operation definition", error);
    }
  }

  ProviderHttpResponse read(Call call, String path) throws IOException, InterruptedException {
    DeelCredentials keys;
    try {
      keys = credentials.resolve(call);
    } catch (IOException | RuntimeException unavailable) {
      throw new CredentialFailure();
    }
    if (keys == null) throw new CredentialFailure();
    String token = keys.apiToken.reveal();
    if (token.isEmpty() || !ProviderHttp.isHeaderSafeCredential(token))
      throw new CredentialFailure();
    return transport.send(
        ProviderHttpRequest.newBuilder("GET", origin + path)
            .header("Accept", "application/json")
            .header("Authorization", "Bearer " + token)
            .build());
  }

  static final class CredentialFailure extends IOException {}

  long byteLimit() {
    return byteLimit;
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        DeelClient.class.getResourceAsStream("/META-INF/dex-connectors/deel/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Deel resource", e);
    }
  }
}
