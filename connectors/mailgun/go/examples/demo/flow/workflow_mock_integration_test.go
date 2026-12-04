//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package demo

import (
	"context"
	"errors"
	"io"
	"net/http"
	"net/http/httptrace"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync/atomic"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/mailgun/go"
	"github.com/superdurable/dex-connectors-library/connectors/mailgun/go/mailgunmock"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestDemoUsesDefaultMockWithRealDex(t *testing.T) {
	mock := mailgunmock.New(t, ConnectionName)
	flow := NewFlow(mock.Connection())
	sendFlow := NewSendFlow(mock.Connection())
	ctx, client := startExampleWorker(t, []dex.Flow{flow, sendFlow})
	flowID := "mailgun-demo-mock-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err := client.StartFlow(ctx, flow, flowID, mailgun.GetEventsInput{Domain: "example.test", Limit: 20}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output mailgun.EventsOutput
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.Len(t, output.Events, 1)
	require.Len(t, mock.GetEvents().Calls(), 1)
	sendFlowID := "mailgun-send-mock-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, sendFlow, sendFlowID, mailgun.SendMessageInput{DomainName: "example.test", From: "sender@example.test", To: []string{"to@example.test"}, Subject: "Example subject", Text: "Example body"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	sendResult, err := client.WaitForFlow(ctx, sendFlowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, sendResult.Status, sendResult.ErrorMessage)
	var sent mailgun.SentMessage
	require.NoError(t, sendResult.DecodeSingleOutput(&sent))
	require.Equal(t, "<20261116.example@example.test>", sent.ID)
	require.Len(t, mock.SendMessage().Calls(), 1)
}

func TestSendPreservesBudgetAfterConnectionFailures(t *testing.T) {
	reference := sdkgo.ConnectionRef{Provider: "mailgun", Name: ConnectionName}
	transport := &connectionFailureTransport{}
	provider, err := mailgun.New(mailgun.Config{}, sdkgo.StaticCredentialProvider[mailgun.Credentials]{
		reference: {APIKey: sdkgo.NewSecretString("example-key")},
	}, mailgun.WithHTTPClient(&http.Client{Transport: transport}))
	require.NoError(t, err)
	connection, err := mailgun.NewConnection(provider, reference)
	require.NoError(t, err)
	flow := NewSendFlow(connection)
	ctx, client := startExampleWorker(t, []dex.Flow{flow})
	flowID := "mailgun-connect-retry-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, mailgun.SendMessageInput{DomainName: "example.test", From: "from@example.test", To: []string{"to@example.test"}, Subject: "Example", Text: "Example"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var message mailgun.SentMessage
	require.NoError(t, result.DecodeSingleOutput(&message))
	require.Equal(t, "<confirmed@example.test>", message.ID)
	require.EqualValues(t, 4, transport.attempts.Load())
}

type connectionFailureTransport struct{ attempts atomic.Int32 }

func (transport *connectionFailureTransport) RoundTrip(request *http.Request) (*http.Response, error) {
	if transport.attempts.Add(1) <= 3 {
		err := errors.New("connection refused before sending")
		if trace := httptrace.ContextClientTrace(request.Context()); trace != nil && trace.ConnectDone != nil {
			trace.ConnectDone("tcp", request.URL.Host, err)
		}
		return nil, err
	}
	return &http.Response{StatusCode: http.StatusAccepted, Header: make(http.Header), Body: io.NopCloser(strings.NewReader(`{"id":"<confirmed@example.test>"}`))}, nil
}

func startExampleWorker(t *testing.T, flows []dex.Flow) (context.Context, *dex.Client) {
	t.Helper()
	registry, err := dex.NewRegistry(flows)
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
	t.Cleanup(cancel)
	require.NoError(t, worker.WaitPullRegistered(ctx))
	return ctx, client
}
