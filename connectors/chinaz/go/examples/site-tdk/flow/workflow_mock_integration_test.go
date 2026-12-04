//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package sitetdk

import (
	"context"
	"errors"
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
	"github.com/superdurable/dex-connectors-library/connectors/chinaz/go"
	"github.com/superdurable/dex-connectors-library/connectors/chinaz/go/chinazmock"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestSiteTDKUsesDefaultMockWithRealDex(t *testing.T) {
	mock := chinazmock.New(t, ConnectionName)
	result := runSiteMetadataFlow(t, mock.Connection())
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output chinaz.SiteTDK
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.Equal(t, "example.com", output.Domain)
	require.EqualValues(t, "Example Site", output.Title)
	require.Len(t, mock.GetSiteTDK().Calls(), 1)
}

func TestSiteTDKRejectsReflectedKeyWithRealDex(t *testing.T) {
	const syntheticKey = "secretTestKey"
	var requests atomic.Int64
	server := httptest.NewServer(http.HandlerFunc(func(response http.ResponseWriter, request *http.Request) {
		requests.Add(1)
		if request.Method != http.MethodPost || request.URL.Path != "/single/tdk" || request.FormValue("key") != syntheticKey || request.FormValue("domain") != "example.com" {
			response.WriteHeader(http.StatusBadRequest)
			t.Error("unexpected Chinaz request")
			return
		}
		_, err := io.WriteString(response, `{"StateCode":1,"Result":{"Title":"echo-secretTestKey"}}`)
		if err != nil {
			t.Errorf("write fixture response: %v", err)
		}
	}))
	defer server.Close()
	ref := sdkgo.ConnectionRef{Provider: "chinaz", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[chinaz.Credentials]{ref: {APIKey: sdkgo.NewSecretString(syntheticKey)}}
	client, err := chinaz.New(chinaz.Config{BaseURL: server.URL}, credentials)
	require.NoError(t, err)
	connection, err := chinaz.NewConnection(client, ref)
	require.NoError(t, err)
	result := runSiteMetadataFlow(t, connection)
	require.Equal(t, dex.FlowFailed, result.Status)
	require.NotContains(t, result.ErrorMessage, syntheticKey)
	require.EqualValues(t, 1, requests.Load())
}

func runSiteMetadataFlow(t *testing.T, connection chinaz.Connection) dex.FlowResult {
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
	flowID := "chinaz-site-tdk-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, chinaz.GetSiteTDKInput{Domain: "example.com"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	return result
}
