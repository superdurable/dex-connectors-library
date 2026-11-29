//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package shopinspection

import (
	"context"
	"errors"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"sync/atomic"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/shoplazza/go"
	"github.com/superdurable/dex-connectors-library/connectors/shoplazza/go/shoplazzamock"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestShopInspectionUsesDefaultMockWithRealDex(t *testing.T) {
	mock := shoplazzamock.New(t, ConnectionName)
	result := inspectShop(t, mock.Connection())
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output shoplazza.GetShopOutput
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.EqualValues(t, 42, output.ID)
	require.Equal(t, "Sample Shop", output.Name)
	require.Len(t, mock.GetShop().Calls(), 1)
}

func TestShopInspectionPreservesIDAndRejectsReflectedToken(t *testing.T) {
	const token = "test-shoplazza-token"
	var requests atomic.Int64
	server := httptest.NewServer(http.HandlerFunc(func(response http.ResponseWriter, request *http.Request) {
		if request.Method != "GET" || request.URL.Path != "/openapi/2027-01/shop" || request.URL.RawQuery != "fields=id&fields=name&fields=domain&fields=currency" || request.Header.Get("Access-Token") != token {
			t.Error("unexpected store lookup")
			response.WriteHeader(http.StatusBadRequest)
			return
		}
		name := "Sample Shop"
		if requests.Add(1) == 2 {
			name = "echo-" + token
		}
		_, err := io.WriteString(response, `{"data":{"id":9223372036854775807,"name":"`+name+`","domain":"sample.example","currency":"USD"}}`)
		if err != nil {
			t.Errorf("write store metadata: %v", err)
		}
	}))
	defer server.Close()
	local, err := url.Parse(server.URL)
	require.NoError(t, err)
	reference := sdkgo.ConnectionRef{Provider: "shoplazza", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[shoplazza.Credentials]{reference: {AccessToken: sdkgo.NewSecretString(token)}}
	client, err := shoplazza.New(shoplazza.Config{ShopDomain: "sample.myshoplaza.com"}, credentials, shoplazza.WithHTTPClient(&http.Client{Transport: localStoreTransport{local, server.Client().Transport}}))
	require.NoError(t, err)
	connection, err := shoplazza.NewConnection(client, reference)
	require.NoError(t, err)
	// Each subtest owns its Worker for this Flow type.
	t.Run("store ID", func(t *testing.T) {
		result := inspectShop(t, connection)
		require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
		var shop shoplazza.GetShopOutput
		require.NoError(t, result.DecodeSingleOutput(&shop))
		require.Equal(t, int64(9223372036854775807), shop.ID)
	})
	t.Run("reflected token", func(t *testing.T) {
		result := inspectShop(t, connection)
		require.Equal(t, dex.FlowFailed, result.Status)
		require.NotContains(t, result.ErrorMessage, token)
	})
	require.EqualValues(t, 2, requests.Load())
}

type localStoreTransport struct {
	endpoint  *url.URL
	transport http.RoundTripper
}

func (local localStoreTransport) RoundTrip(request *http.Request) (*http.Response, error) {
	if request.URL.Scheme != "https" || request.URL.Host != "sample.myshoplaza.com" {
		return nil, errors.New("unexpected store endpoint")
	}
	forwarded := request.Clone(request.Context())
	forwarded.URL.Scheme = local.endpoint.Scheme
	forwarded.URL.Host = local.endpoint.Host
	return local.transport.RoundTrip(forwarded)
}

func inspectShop(t *testing.T, connection shoplazza.Connection) dex.FlowResult {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	serverAddress := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	if serverAddress == "" {
		serverAddress = "127.0.0.1:9721"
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
	flowID := "shoplazza-shop-inspection-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, shoplazza.GetShopInput{}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	return result
}
