//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package industries

import (
	"context"
	"errors"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync/atomic"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/shixiseng/go"
	"github.com/superdurable/dex-connectors-library/connectors/shixiseng/go/shixisengmock"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestListIndustriesUsesDefaultMockWithRealDex(t *testing.T) {
	mock := shixisengmock.New(t, ConnectionName)
	output := runIndustriesFlow(t, mock.Connection())
	require.Equal(t, shixiseng.ListIndustriesOutput{Industries: []string{"互联网/游戏/软件", "教育/培训"}}, output)

	require.Len(t, mock.ListIndustries().Calls(), 1)
}

type industryProvider struct{ requests atomic.Int32 }

func (provider *industryProvider) RoundTrip(request *http.Request) (*http.Response, error) {
	if request.Method != "GET" || request.URL.String() != "https://open.shixiseng.com/industry/list?sign=54319DD204B503E468D0C75C28500BEA" || request.Header.Get("Authorization") != "bWVyY2hhbnQtaWQ6MTczMTUxMDAwMA==" || request.Header.Get("Accept") != "text/html" {
		return &http.Response{StatusCode: http.StatusForbidden, Body: http.NoBody}, nil
	}
	if provider.requests.Add(1) == 1 {
		return &http.Response{StatusCode: http.StatusServiceUnavailable, Body: http.NoBody}, nil
	}
	return &http.Response{StatusCode: http.StatusOK, Body: io.NopCloser(strings.NewReader(`{"CODE":100,"MSG":{"industry_LIST":["教育","互联网/游戏"]}}`))}, nil
}

func TestIndustriesRetriesSignedReadAndReturnsLabels(t *testing.T) {
	transport := new(industryProvider)
	reference := sdkgo.ConnectionRef{Provider: "shixiseng", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[shixiseng.Credentials]{reference: {AppID: sdkgo.NewSecretString("merchant-id"), AppSecret: sdkgo.NewSecretString("merchant-secret")}}
	provider, err := shixiseng.New(shixiseng.Config{}, credentials, shixiseng.WithHTTPClient(&http.Client{Transport: transport}), shixiseng.WithClock(func() time.Time { return time.Unix(1731510000, 0) }))
	require.NoError(t, err)
	connection, err := shixiseng.NewConnection(provider, reference)
	require.NoError(t, err)
	require.Equal(t, shixiseng.ListIndustriesOutput{Industries: []string{"教育", "互联网/游戏"}}, runIndustriesFlow(t, connection))
	require.EqualValues(t, 2, transport.requests.Load())
}
func runIndustriesFlow(t *testing.T, connection shixiseng.Connection) shixiseng.ListIndustriesOutput {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	serverAddress := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	if serverAddress == "" {
		serverAddress = "127.0.0.1:10061"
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
	flowID := "shixiseng-list-industries-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, shixiseng.ListIndustriesInput{}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output shixiseng.ListIndustriesOutput
	require.NoError(t, result.DecodeSingleOutput(&output))
	return output
}
