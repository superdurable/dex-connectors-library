// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sensorsdata;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sensorsdata.CampaignCatalog.ListCampaignsOperation;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class CampaignCatalogFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListCampaignsOperation operation =
                new ListCampaignsOperation(
                        call -> new SecretString("kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk"),
                        "https://family.demo.sensorsdata.cn",
                        "production",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "/api/v3/analytics/v1/channel/campaigns/list",
                                    java.net.URI.create(request.getUrl()).getPath());
                            assertEquals("POST", request.getMethod());
                            assertEquals(
                                    "production", request.getHeaders().get("Sensorsdata-Project"));
                            assertEquals(
                                    "{\"page_num\":2,\"page_size\":10}",
                                    new String(request.getBody(), StandardCharsets.UTF_8));
                            String body =
                                    "{\"code\":\"SUCCESS\",\"data\":{\"campaign_details\":[{\"campaign_name\":\"Demo\",\"branch_num\":3}],\"total_rows\":\"25\",\"total_page\":3,\"page_num\":2,\"page_size\":10}}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        CampaignCatalogFlow flow =
                new CampaignCatalogFlow(operation);
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(directory.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "campaign-catalog-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-campaign-catalog-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new CampaignCatalogFlow.CampaignPageRequest(2, 10));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListCampaignsOutput page = result.getSingleOutput(ListCampaignsOutput.class);
                assertEquals("Demo", page.campaigns.get(0).name);
                assertEquals(25, page.totalRows);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
