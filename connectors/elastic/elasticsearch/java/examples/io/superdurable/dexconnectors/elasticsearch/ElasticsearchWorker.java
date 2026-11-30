// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;

/** Serve the ten Elasticsearch example Flows on the named elasticsearch connection. */
public final class ElasticsearchWorker {
  private ElasticsearchWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(ElasticsearchClient.fromProject(storage.load(), "elasticsearch"));
    }
  }

  private static void serve(ElasticsearchClient client) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    Registry registry =
        new Registry(
            java.util.Arrays.<Flow<?>>asList(
                new CreateIndexFlow(client.createIndex()),
                new DeleteIndexFlow(client.deleteIndex()),
                new GetIndexFlow(client.getIndex()),
                new ListIndicesFlow(client.listIndices()),
                new UpdateDocumentFlow(client.updateDocument()),
                new CreateDocumentFlow(client.createDocument()),
                new IndexDocumentFlow(client.indexDocument()),
                new DeleteDocumentFlow(client.deleteDocument()),
                new GetDocumentFlow(client.getDocument()),
                new SearchDocumentsFlow(client.searchDocuments())));
    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("elasticsearch-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
