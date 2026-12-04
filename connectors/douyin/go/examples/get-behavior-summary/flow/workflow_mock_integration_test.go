//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package behaviorsummary

import (
	"context"
	"errors"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"io"
	"math"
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
	"github.com/superdurable/dex-connectors-library/connectors/douyin/go"
	"github.com/superdurable/dex-connectors-library/connectors/douyin/go/douyinmock"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestGetBehaviorSummaryUsesDefaultMockWithRealDex(t *testing.T) {
	mock := douyinmock.New(t, ConnectionName)
	result := readSummary(t, mock.Connection(), "2026-11-11")
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output douyin.GetBehaviorSummaryOutput
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.Equal(t, douyin.GetBehaviorSummaryOutput{ActiveUserCount: 113, NewUserCount: 74, TotalUserCount: 285227, OpenCount: 190, ShareCount: 8}, output)

	require.Len(t, mock.GetBehaviorSummary().Calls(), 1)
}

func TestGetBehaviorSummaryRetriesAndPreservesMaximumCount(t *testing.T) {
	zone := time.FixedZone("CST", 8*3600)
	date := time.Now().In(zone).AddDate(0, 0, -2)
	var reports, tokens atomic.Int64
	server := httptest.NewServer(http.HandlerFunc(func(response http.ResponseWriter, request *http.Request) {
		var body string
		switch request.URL.Path {
		case "/oauth/client_token/":
			tokens.Add(1)
			body = `{"data":{"error_code":0,"expires_in":7200,"access_token":"test-token"}}`
		case "/api/platform/v2/data_analysis/query_behavior_data/":
			if request.Header.Get("Access-Token") != "test-token" {
				response.WriteHeader(401)
				return
			}
			if reports.Add(1) == 1 {
				response.WriteHeader(503)
				return
			}
			body = `{"err_no":0,"data":{"sum":{"active_user_num":0,"new_user_num":1,"total_user_num":9223372036854775807,"open_time":2,"share_time":3}}}`
		default:
			response.WriteHeader(404)
			return
		}
		if _, err := io.WriteString(response, body); err != nil {
			t.Errorf("write fixture response: %v", err)
		}
	}))
	defer server.Close()
	local, err := url.Parse(server.URL)
	require.NoError(t, err)
	reference := sdkgo.ConnectionRef{Provider: "douyin", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[douyin.Credentials]{reference: {ClientKey: "tt-test-app", ClientSecret: sdkgo.NewSecretString("test-client-secret")}}
	client, err := douyin.New(douyin.Config{}, credentials, douyin.WithHTTPClient(&http.Client{Transport: localAnalyticsTransport{local, server.Client().Transport}}))
	require.NoError(t, err)
	connection, err := douyin.NewConnection(client, reference)
	require.NoError(t, err)
	result := readSummary(t, connection, date.Format("2006-01-02"))
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output douyin.GetBehaviorSummaryOutput
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.Equal(t, int64(math.MaxInt64), output.TotalUserCount)
	require.EqualValues(t, 1, tokens.Load())
	require.EqualValues(t, 2, reports.Load())
}

type localAnalyticsTransport struct {
	endpoint  *url.URL
	transport http.RoundTripper
}

func (local localAnalyticsTransport) RoundTrip(request *http.Request) (*http.Response, error) {
	if request.URL.Scheme != "https" || request.URL.Host != "open.douyin.com" {
		return nil, errors.New("unexpected analytics origin")
	}
	forwarded := request.Clone(request.Context())
	forwarded.URL.Scheme = local.endpoint.Scheme
	forwarded.URL.Host = local.endpoint.Host
	return local.transport.RoundTrip(forwarded)
}

func readSummary(t *testing.T, connection douyin.Connection, date string) dex.FlowResult {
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
	flowID := "douyin-get-behavior-summary-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, douyin.GetBehaviorSummaryInput{Date: date}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	return result
}
