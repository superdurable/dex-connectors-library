//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package shopflow

import (
	"context"
	"errors"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strconv"
	"sync/atomic"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/easyapi/go"
	"github.com/superdurable/dex-connectors-library/connectors/easyapi/go/easyapimock"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestShopUsesDefaultMockWithRealDex(t *testing.T) {
	mock := easyapimock.New(t, ConnectionName)
	output := runShopFlow(t, mock.Connection())
	require.EqualValues(t, 1001, output.ShopID)
	require.Equal(t, "Example Company", output.Name)
	require.Equal(t, 1, output.APIState)
	require.Len(t, mock.QueryShop().Calls(), 1)
}

func TestShopRetriesAndReturnsExactCompanyID(t *testing.T) {
	var requests atomic.Int32
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		query := r.URL.Query()
		if r.Method != "GET" || r.URL.Path != "/shop/query" || query.Get("taxNumber") != "91320211MA1WML8X6T" || query.Get("appKey") != "test-key" || query.Get("appSecret") != "private-secret" {
			w.WriteHeader(http.StatusForbidden)
			return
		}
		if requests.Add(1) == 1 {
			w.WriteHeader(http.StatusServiceUnavailable)
			return
		}
		_, err := io.WriteString(w, `{"code":1,"content":{"shopId":9223372036854775807,"name":"Example Company","apiState":1,"bankAccount":"private account"}}`)
		if err != nil {
			t.Errorf("write provider fixture: %v", err)
		}
	}))
	defer server.Close()
	ref := sdkgo.ConnectionRef{Provider: "easyapi", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[easyapi.Credentials]{ref: {AppKey: sdkgo.NewSecretString("test-key"), AppSecret: sdkgo.NewSecretString("private-secret")}}
	provider, err := easyapi.New(easyapi.Config{BaseURL: server.URL}, credentials)
	require.NoError(t, err)
	connection, err := easyapi.NewConnection(provider, ref)
	require.NoError(t, err)
	require.Equal(t, easyapi.ShopResult{ShopID: 9223372036854775807, Name: "Example Company", APIState: 1}, runShopFlow(t, connection))
	require.EqualValues(t, 2, requests.Load())
}

func runShopFlow(t *testing.T, connection easyapi.Connection) easyapi.ShopResult {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	serverAddress := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	if serverAddress == "" {
		serverAddress = "127.0.0.1:10071"
	}
	worker, err := dex.NewWorker(registry, cache, dex.WorkerOptions{FlowServiceAddress: serverAddress})
	require.NoError(t, err)
	client, err := dex.NewClient(registry, cache, dex.ClientOptions{FlowServiceAddress: serverAddress})
	require.NoError(t, err)
	workerResult := make(chan error, 1)
	go func() { workerResult <- worker.Start() }()
	t.Cleanup(func() {
		stopCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(worker.Stop(stopCtx), <-workerResult, client.Close(), cache.Close()))
	})
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	require.NoError(t, worker.WaitPullRegistered(ctx))
	flowID := "easyapi-shop-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, easyapi.QueryShopInput{TaxNumber: "91320211MA1WML8X6T"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output easyapi.ShopResult
	require.NoError(t, result.DecodeSingleOutput(&output))
	return output
}
