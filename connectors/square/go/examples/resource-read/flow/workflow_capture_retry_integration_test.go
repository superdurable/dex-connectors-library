//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package resourceread

import (
	"context"
	"errors"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strconv"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/square/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

// captureProviderFake answers one capture whose first outcome is unknown and whose retries Square refuses.
type captureProviderFake struct {
	mu       sync.Mutex
	requests []string
}

func (fake *captureProviderFake) ServeHTTP(writer http.ResponseWriter, request *http.Request) {
	fake.mu.Lock()
	fake.requests = append(fake.requests, request.Method+" "+request.URL.Path)
	requestNumber := len(fake.requests)
	fake.mu.Unlock()
	writer.Header().Set("Content-Type", "application/json")
	switch requestNumber {
	case 1, 2:
		// The capture and its read-back both fail, so the first attempt cannot learn the outcome.
		writer.WriteHeader(http.StatusInternalServerError)
		_, _ = writer.Write([]byte(`{}`))
	case 3, 5:
		writer.WriteHeader(http.StatusBadRequest)
		_, _ = writer.Write([]byte(`{"errors":[{"category":"INVALID_REQUEST_ERROR","code":"BAD_REQUEST"}]}`))
	case 4:
		// The second attempt's refusal is not final while the payment is still APPROVED.
		_, _ = writer.Write([]byte(`{"payment":{"id":"pay_101","status":"APPROVED","amount_money":{"amount":2900,"currency":"USD"}}}`))
	default:
		_, _ = writer.Write([]byte(`{"payment":{"id":"pay_101","status":"COMPLETED","amount_money":{"amount":2900,"currency":"USD"}}}`))
	}
}

func (fake *captureProviderFake) recordedRequests() []string {
	fake.mu.Lock()
	defer fake.mu.Unlock()
	return append([]string(nil), fake.requests...)
}

func TestCaptureConvergesAfterUnknownOutcomeWithRealDex(t *testing.T) {
	provider := &captureProviderFake{}
	server := httptest.NewServer(provider)
	t.Cleanup(server.Close)
	reference := sdkgo.ConnectionRef{Provider: "square", Name: ConnectionName}
	squareClient, err := square.New(square.Config{BaseURL: server.URL}, sdkgo.StaticCredentialProvider[square.Credentials]{
		reference: {AccessToken: sdkgo.NewSecretString("test-token")},
	}, square.WithHTTPClient(server.Client()))
	require.NoError(t, err)
	connection, err := square.NewConnection(squareClient, reference)
	require.NoError(t, err)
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
		ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(worker.Stop(ctx), <-workerResult, client.Close(), cache.Close()))
	})
	registrationContext, cancelRegistration := context.WithTimeout(t.Context(), 30*time.Second)
	registrationError := worker.WaitPullRegistered(registrationContext)
	cancelRegistration()
	require.NoError(t, registrationError)

	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	flowID := "square-capture-retry-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, Request{CapturePaymentID: "pay_101"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var outcome Outcome
	require.NoError(t, result.DecodeSingleOutput(&outcome))
	require.Equal(t, square.Payment{ID: "pay_101", Status: "COMPLETED", AmountMoney: square.Money{Amount: 2900, Currency: "USD"}}, outcome.CapturedPayment)
	require.Equal(t, []string{
		"POST /payments/pay_101/complete", "GET /payments/pay_101",
		"POST /payments/pay_101/complete", "GET /payments/pay_101",
		"POST /payments/pay_101/complete", "GET /payments/pay_101",
	}, provider.recordedRequests())
}
