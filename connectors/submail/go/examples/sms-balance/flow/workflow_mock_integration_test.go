//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package smsbalance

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
	"github.com/superdurable/dex-connectors-library/connectors/submail/go"
	"github.com/superdurable/dex-connectors-library/connectors/submail/go/submailmock"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestSMSBalanceUsesDefaultMockWithRealDex(t *testing.T) {
	mock := submailmock.New(t, ConnectionName)
	output := runBalanceFlow(t, mock.Connection())
	require.Equal(t, "9410", output.GeneralCredits)
	require.Equal(t, "9775", output.TransactionalCredits)
	require.Len(t, mock.GetSMSBalance().Calls(), 1)
}

func TestBalanceRetriesFormAndPreservesBothCounts(t *testing.T) {
	var requests atomic.Int32
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method != "POST" || r.URL.Path != "/balance/sms.json" || r.URL.RawQuery != "" || r.Header.Get("Accept") != "application/json" || r.Header.Get("Content-Type") != "application/x-www-form-urlencoded" || r.ParseForm() != nil || len(r.PostForm) != 2 || r.PostForm.Get("appid") != "test-app-id" || r.PostForm.Get("signature") != "test&app+key" {
			w.WriteHeader(http.StatusBadRequest)
			return
		}
		if requests.Add(1) == 1 {
			w.WriteHeader(http.StatusServiceUnavailable)
			return
		}
		if _, err := io.WriteString(w, `{"status":"success","balance":"000000000000000000000000000019","transactional_balance":"999999999999999999999999999999"}`); err != nil {
			t.Errorf("write balance fixture: %v", err)
		}
	}))
	defer server.Close()
	reference := sdkgo.ConnectionRef{Provider: "submail", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[submail.Credentials]{reference: {AppID: "test-app-id", AppKey: sdkgo.NewSecretString("test&app+key")}}
	provider, err := submail.New(submail.Config{BaseURL: server.URL}, credentials)
	require.NoError(t, err)
	connection, err := submail.NewConnection(provider, reference)
	require.NoError(t, err)
	require.Equal(t, submail.SMSBalance{GeneralCredits: "000000000000000000000000000019", TransactionalCredits: "999999999999999999999999999999"}, runBalanceFlow(t, connection))
	require.EqualValues(t, 2, requests.Load())
}
func runBalanceFlow(t *testing.T, connection submail.Connection) submail.SMSBalance {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	serverAddress := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	if serverAddress == "" {
		serverAddress = "127.0.0.1:8801"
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
	flowID := "submail-smsbalance-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, submail.GetSMSBalanceInput{}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output submail.SMSBalance
	require.NoError(t, result.DecodeSingleOutput(&output))
	return output
}
