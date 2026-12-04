// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class SearchDocumentsOperation implements Query<SearchDocumentsInput, SearchPage> {
  private final OpenSearchClient client;

  SearchDocumentsOperation(OpenSearchClient client) {
    this.client = client;
  }

  @Override
  public QueryDefinition definition() {
    return OpenSearchClient.definition("searchDocuments", QueryDefinition.class);
  }

  @Override
  public QueryAttempt<SearchPage> invoke(Call call, SearchDocumentsInput input)
      throws InterruptedException {
    try {
      return QueryAttempt.branch("found", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("searchDocuments");
      if (error.branch == null) return QueryAttempt.retry(failure, error.delay);
      return QueryAttempt.branch(error.branch, SearchPage.empty(), Receipt.empty(), failure);
    }
  }

  private SearchPage execute(Call call, SearchDocumentsInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null
        || !OpenSearchWire.validIndex(input.index)
        || OpenSearchWire.blank(input.query)
        || !OpenSearchWire.validText(input.query)
        || input.query.getBytes(StandardCharsets.UTF_8).length > 4096)
      throw DispatchFailure.invalidInput();
    long size = input.size == 0 ? 10 : input.size;
    if (size < 1 || size > 100 || input.from < 0 || input.from > 10000 - size)
      throw DispatchFailure.invalidInput();
    String url =
        client.config.clusterUrl
            + "/"
            + input.index
            + "/_search?allow_partial_search_results=false&from="
            + input.from
            + "&q="
            + OpenSearchWire.queryValue(input.query)
            + "&size="
            + size;
    JsonNode body = client.send(call, "GET", url, null, true).body;
    JsonNode shards = body.path("_shards"),
        timedOut = body.path("timed_out"),
        page = body.path("hits"),
        total = page.path("total"),
        rows = page.path("hits");
    if (!shards.isObject()
        || !timedOut.isBoolean()
        || !OpenSearchWire.absent(page) && !page.isObject()
        || !OpenSearchWire.absent(total) && !total.isObject()
        || !OpenSearchWire.absent(rows) && !rows.isArray()) throw DispatchFailure.invalidResponse();
    long failed = integer(shards.path("failed")), count = integer(total.path("value"));
    String relation = string(total.path("relation"));
    List<SearchHit> hits = new ArrayList<>();
    boolean missingFields = false;
    for (JsonNode hit : rows) {
      if (!hit.isObject() && !hit.isNull()) throw DispatchFailure.invalidResponse();
      String index = string(hit.path("_index")), id = string(hit.path("_id"));
      JsonNode score = hit.path("_score");
      if (!OpenSearchWire.absent(score)
          && (!score.isNumber() || !Double.isFinite(score.doubleValue())))
        throw DispatchFailure.invalidResponse();
      missingFields |= index.isEmpty() || id.isEmpty() || !hit.has("_source");
      hits.add(
          new SearchHit(
              index, id, score.isNumber() ? score.doubleValue() : null, hit.get("_source")));
    }
    if (timedOut.booleanValue() || failed > 0)
      throw new DispatchFailure(FailureKind.AVAILABILITY, "OpenSearch search was incomplete");
    if (count < 0
        || !(relation.equals("eq") || relation.equals("gte"))
        || !rows.isArray()
        || missingFields) throw DispatchFailure.invalidResponse();
    return new SearchPage(count, relation, hits);
  }

  private static long integer(JsonNode value) throws DispatchFailure {
    if (OpenSearchWire.absent(value)) return 0;
    if (!value.isIntegralNumber() || !value.canConvertToLong())
      throw DispatchFailure.invalidResponse();
    return value.longValue();
  }

  private static String string(JsonNode value) throws DispatchFailure {
    if (OpenSearchWire.absent(value)) return "";
    if (!value.isTextual()) throw DispatchFailure.invalidResponse();
    return value.textValue();
  }
}
