// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.Flow;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

@Tag("dex-dev")
final class GitHubFlowsTest {
    @Test
    void retriesQueriesAndUpdatesAndRecoversCreations(@TempDir Path cacheDirectory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        RecordedGitHub api = new RecordedGitHub();
        GitHubConfig config = new GitHubConfig(GitHubClient.JSON.createObjectNode().put("baseUrl", ConnectorConformanceTest.ORIGIN));
        GitHubClient provider = new GitHubClient(config, call -> {
            assertEquals(api.connection, call.getConnection().getName());
            return ConnectorConformanceTest.credentials(new SecretString("manifest-access-token"), api.authMethod);
        }, api, api, Instant::now);
        List<Flow<?>> flows = new ArrayList<>(GitHubWorker.registeredFlows(provider));
        flows.addAll(GitHubWorker.registeredIssueFlows(provider));
        flows.addAll(GitHubWorker.registeredWriteFlows(provider));
        Registry registry = new Registry(flows);
        Map<Class<?>, Flow<?>> registered = new HashMap<>();
        for (Flow<?> flow : flows) registered.put(flow.getClass(), flow);
        FutureTask<Void> workerTask;
        try (BlobCache cache = BlobCache.open(new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
            workerTask = new FutureTask<>(() -> {
                worker.start();
                return null;
            });
            new Thread(workerTask, "github-worker").start();
            worker.waitPullRegistered(Duration.ofSeconds(30));
            verify(client, GetAuthenticatedProfileFlow.class.cast(registered.get(GetAuthenticatedProfileFlow.class)),
                    GetAuthenticatedProfileFlow.Request.class, AuthenticatedProfile.class, api.expect("getAuthenticatedProfile-success"));
            verify(client, ListPublicRepositoriesFlow.class.cast(registered.get(ListPublicRepositoriesFlow.class)),
                    ListPublicRepositoriesFlow.Request.class, PublicRepositories.class, api.expect("listPublicRepositories-success"));
            verify(client, ListReleasesFlow.class.cast(registered.get(ListReleasesFlow.class)),
                    ListReleasesFlow.Request.class, ReleasePage.class, api.expect("listReleases-success"));
            verify(client, ListMergedPullRequestsFlow.class.cast(registered.get(ListMergedPullRequestsFlow.class)),
                    ListMergedPullRequestsFlow.Request.class, MergedPullRequestPage.class, api.expect("listMergedPullRequests-success"));
            verify(client, ListPullRequestFilesFlow.class.cast(registered.get(ListPullRequestFilesFlow.class)),
                    ListPullRequestFilesFlow.Request.class, PullRequestFilePage.class, api.expect("listPullRequestFiles-success"));
            verify(client, ListCommitsFlow.class.cast(registered.get(ListCommitsFlow.class)),
                    ListCommitsFlow.Request.class, CommitPage.class, api.expect("listCommits-success"));
            verify(client, ListIssuesFlow.class.cast(registered.get(ListIssuesFlow.class)),
                    ListIssuesFlow.Request.class, IssuePage.class, api.expect("listIssues-listed"));
            verify(client, ListIssuesFlow.class.cast(registered.get(ListIssuesFlow.class)),
                    ListIssuesFlow.Request.class, IssuePage.class, api.expect("listIssues-listed-repository-method"));
            verify(client, ReplaceIssueLabelsFlow.class.cast(registered.get(ReplaceIssueLabelsFlow.class)),
                    ReplaceIssueLabelsFlow.Request.class, ReplacedIssueLabels.class, api.expect("replaceIssueLabels-replaced"));
            verify(client, SetIssueStateFlow.class.cast(registered.get(SetIssueStateFlow.class)),
                    SetIssueStateFlow.Request.class, UpdatedIssueState.class, api.expect("setIssueState-updated"));
            verify(client, CreateIssueCommentFlow.class.cast(registered.get(CreateIssueCommentFlow.class)),
                    CreateIssueCommentFlow.Request.class, CreatedIssueComment.class, api.expect("createIssueComment-502-read-back-found"));
            verify(client, CreateIssueFlow.class.cast(registered.get(CreateIssueFlow.class)),
                    CreateIssueFlow.Request.class, CreatedIssue.class, api.expect("createIssue-502-read-back-found"));
            api.verify();
        }
        workerTask.get(30, TimeUnit.SECONDS);
    }

    private static <I, O> void verify(Client client, Flow<I> flow, Class<I> inputType, Class<O> outputType,
            JsonNode scenario) throws Exception {
        String id = flow.getFlowType() + "-" + UUID.randomUUID();
        client.startFlow(flow, id, GitHubClient.JSON.treeToValue(scenario.required("input"), inputType));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(20));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(scenario.at("/expected/output"),
                GitHubClient.JSON.readTree(GitHubClient.JSON.writeValueAsBytes(result.getSingleOutput(outputType))));
    }

    private static final class RecordedGitHub implements ProviderHttpTransport {
        private final Map<String, JsonNode> scenarios = new HashMap<>();
        private static final String MARKER_PREFIX = "<!-- dex-connector-call: ";
        private volatile List<JsonNode> exchanges;
        private String recordedMarker;
        private String actualMarker;
        private volatile String connection;
        private volatile String authMethod;
        private final AtomicInteger attempt = new AtomicInteger();

        RecordedGitHub() throws IOException {
            Path fixture = Paths.get(System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE));
            for (JsonNode scenario : GitHubClient.JSON.readTree(fixture.toFile()).required("scenarios"))
                scenarios.put(scenario.path("name").asText(), scenario);
        }

        synchronized JsonNode expect(String fixture) {
            verify();
            JsonNode scenario = Objects.requireNonNull(scenarios.get(fixture));
            attempt.set(0);
            String operation = scenario.required("operation").asText();
            boolean issues = "listIssues".equals(operation);
            boolean creation = "createIssue".equals(operation) || "createIssueComment".equals(operation);
            boolean write = creation || "setIssueState".equals(operation) || "replaceIssueLabels".equals(operation);
            connection = issues ? GitHubExampleOperations.ISSUES_CONNECTION_NAME : write
                    ? GitHubExampleOperations.WRITE_CONNECTION_NAME : GitHubExampleOperations.CONNECTION_NAME;
            authMethod = write || fixture.endsWith("-repository-method") ? GitHubClient.REPOSITORY_METHOD : GitHubClient.PUBLIC_METHOD;
            recordedMarker = null;
            actualMarker = null;
            List<JsonNode> responses = new ArrayList<>();
            scenario.required("exchanges").forEach(responses::add);
            int outageIndex = creation ? 1 : 0;
            ObjectNode outage = responses.get(outageIndex).deepCopy();
            outage.put("status", creation ? 502 : 503).put("body", "").putObject("headers");
            responses.add(outageIndex, outage);
            exchanges = responses;
            return scenario;
        }

        void verify() {
            if (exchanges != null) assertEquals(exchanges.size(), attempt.get());
        }

        @Override public synchronized ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            int index = attempt.getAndIncrement();
            assertTrue(index < exchanges.size(), "unexpected extra GitHub request");
            JsonNode recording = exchanges.get(index);
            assertEquals(recording.path("method").asText(), request.getMethod());
            Map<String, List<String>> query = new LinkedHashMap<>();
            recording.path("query").fields().forEachRemaining(field -> {
                List<String> values = new ArrayList<>();
                field.getValue().forEach(value -> values.add(value.asText()));
                query.put(field.getKey(), values);
            });
            String encoded = ProviderHttp.encodeQueryValues(query);
            assertEquals(ConnectorConformanceTest.ORIGIN + recording.path("path").asText()
                    + (encoded.isEmpty() ? "" : "?" + encoded), request.getUrl());
            Map<String, List<String>> headers = new LinkedHashMap<>();
            request.getHeaders().forEach((key, value) -> headers.put(key, Collections.singletonList(value)));
            assertEquals(recording.path("requestHeaders"), GitHubClient.JSON.valueToTree(headers));
            if (recording.has("requestBody")) {
                checkRequestBody(recording.required("requestBody"), GitHubClient.JSON.readTree(request.getBody()));
            } else {
                assertTrue(request.getBody() == null || request.getBody().length == 0);
            }
            Map<String, List<String>> responseHeaders = new LinkedHashMap<>();
            recording.path("headers").fields().forEachRemaining(field ->
                    responseHeaders.put(field.getKey(), Collections.singletonList(field.getValue().asText())));
            String body = recording.path("body").asText();
            if (recordedMarker != null) body = body.replace(recordedMarker, actualMarker);
            return ProviderHttpResponse.buffered(recording.path("status").asInt(), new ProviderHttpHeaders(responseHeaders),
                    body.getBytes(StandardCharsets.UTF_8));
        }

        private void checkRequestBody(JsonNode expected, JsonNode actual) {
            String body = expected.path("body").asText();
            int markerStart = body.lastIndexOf(MARKER_PREFIX);
            if (markerStart >= 0) {
                String sentBody = actual.required("body").asText();
                int sentStart = sentBody.lastIndexOf(MARKER_PREFIX);
                assertTrue(sentStart >= 0, "GitHub creation is missing its call marker");
                String marker = sentBody.substring(sentStart);
                assertTrue(marker.matches("<!-- dex-connector-call: [0-9a-f]{64} -->"));
                if (recordedMarker == null) {
                    recordedMarker = body.substring(markerStart);
                    actualMarker = marker;
                } else {
                    assertEquals(actualMarker, marker);
                }
                ObjectNode rewritten = expected.deepCopy();
                rewritten.put("body", body.substring(0, markerStart) + actualMarker);
                expected = rewritten;
            }
            assertEquals(expected, actual);
        }
    }
}
