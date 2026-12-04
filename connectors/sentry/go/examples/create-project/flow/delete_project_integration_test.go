//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package createproject

import (
	"context"
	"errors"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strconv"
	"sync/atomic"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/sentry/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestDeleteProjectWithNoContentThroughDex(t *testing.T) {
	var requests atomic.Int32
	provider := httptest.NewServer(http.HandlerFunc(func(response http.ResponseWriter, request *http.Request) {
		requests.Add(1)
		if request.Method != http.MethodDelete || request.URL.Path != "/projects/acme/app/" ||
			request.Header.Get("Authorization") != "Bearer synthetic-sentry-token" {
			t.Error("unexpected project deletion request")
			response.WriteHeader(http.StatusBadRequest)
			return
		}
		response.WriteHeader(http.StatusNoContent)
	}))
	t.Cleanup(provider.Close)
	reference := sdkgo.ConnectionRef{Provider: "sentry", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[sentry.Credentials]{
		reference: {APIKey: sdkgo.NewSecretString("synthetic-sentry-token")},
	}
	providerClient, err := sentry.New(sentry.Config{BaseURL: provider.URL}, credentials)
	require.NoError(t, err)
	connection, err := sentry.NewConnection(providerClient, reference)
	require.NoError(t, err)
	flow := NewDeleteFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	address := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	worker, err := dex.NewWorker(registry, cache, dex.WorkerOptions{FlowServiceAddress: address})
	require.NoError(t, err)
	client, err := dex.NewClient(registry, cache, dex.ClientOptions{FlowServiceAddress: address})
	require.NoError(t, err)
	workerResult := make(chan error, 1)
	go func() { workerResult <- worker.Start() }()
	t.Cleanup(func() {
		stopContext, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(worker.Stop(stopContext), <-workerResult, client.Close(), cache.Close()))
	})
	ctx, cancel := context.WithTimeout(t.Context(), time.Minute)
	defer cancel()
	require.NoError(t, worker.WaitPullRegistered(ctx))

	flowID := "sentry-delete-project-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	input := sentry.DeleteProjectInput{Organization: "acme", Slug: "app"}
	_, err = client.StartFlow(ctx, flow, flowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	for {
		result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
		var timeout *dex.LongPollTimeoutError
		if errors.As(err, &timeout) {
			continue
		}
		require.NoError(t, err)
		require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
		var deleted sentry.DeletedProject
		require.NoError(t, result.DecodeSingleOutput(&deleted))
		require.Equal(t, sentry.DeletedProject{Slug: "app"}, deleted)
		require.EqualValues(t, 1, requests.Load())
		return
	}
}
