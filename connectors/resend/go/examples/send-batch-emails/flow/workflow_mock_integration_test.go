//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package sendbatchemails

import (
	"context"
	"encoding/json"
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
	"github.com/superdurable/dex-connectors-library/connectors/resend/go"
	"github.com/superdurable/dex-connectors-library/connectors/resend/go/resendmock"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestMockBackedFlowWithRealDex(t *testing.T) {
	mock := resendmock.New(t, ConnectionName)
	input := deliveryBatch()
	_, flowID := sendBatch(t, mock.Connection(), input)
	calls := mock.SendBatchEmails().Calls()
	require.Len(t, calls, 1)
	require.Equal(t, flowID, calls[0].FlowID)
	require.Equal(t, resend.SendBatchEmailsInput(input), calls[0].Input)
	require.Equal(t, resend.SendBatchEmailsBranchSent, calls[0].Branch)
}

func TestBatchRetryUsesSameKeyAndPreservesAcknowledgementOrder(t *testing.T) {
	type submission struct {
		key    string
		emails []resend.SendEmailInput
	}
	submissions := make(chan submission, 4)
	var attempts atomic.Int32
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.URL.Path != "/emails/batch" || r.Header.Get("Authorization") != "Bearer local-test-key" {
			w.WriteHeader(http.StatusUnauthorized)
			return
		}
		var emails []resend.SendEmailInput
		if err := json.NewDecoder(r.Body).Decode(&emails); err != nil {
			w.WriteHeader(http.StatusBadRequest)
			return
		}
		select {
		case submissions <- submission{r.Header.Get("Idempotency-Key"), emails}:
		default:
			w.WriteHeader(http.StatusBadRequest)
			return
		}
		body := `{"data":[{"id":"email-z"},{"id":"email-a"}]}`
		if attempts.Add(1) == 1 {
			w.WriteHeader(http.StatusUnprocessableEntity)
			body = `{"id":"possible-delivery","name":"ambiguous"}`
		}
		if _, err := io.WriteString(w, body); err != nil {
			t.Errorf("write fixture acknowledgement: %v", err)
		}
	}))
	defer provider.Close()
	ref := sdkgo.ConnectionRef{Provider: "resend", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[resend.Credentials]{ref: {APIKey: sdkgo.NewSecretString("local-test-key")}}
	client, err := resend.New(resend.Config{BaseURL: provider.URL}, credentials)
	require.NoError(t, err)
	connection, err := resend.NewConnection(client, ref)
	require.NoError(t, err)
	input := deliveryBatch()
	output, _ := sendBatch(t, connection, input)
	require.Equal(t, []resend.SentEmail{{ID: "email-z"}, {ID: "email-a"}}, output.Data)
	require.Len(t, submissions, 2)
	first, second := <-submissions, <-submissions
	require.NotEmpty(t, first.key)
	require.Equal(t, input.Emails, first.emails)
	require.Equal(t, first, second)
}

func deliveryBatch() Request {
	return Request{Emails: []resend.SendEmailInput{{From: "Acme <hello@example.test>", To: []string{"reader@example.test"}, Subject: "Welcome", HTML: "<p>Hello</p>"}, {From: "Acme <hello@example.test>", To: []string{"second@example.test"}, Subject: "Follow up", HTML: "<p>Hi</p>"}}}
}
func sendBatch(t *testing.T, connection resend.Connection, input Request) (resend.SentEmailPage, string) {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	worker, err := dex.NewWorker(registry, cache, dex.WorkerOptions{FlowServiceAddress: os.Getenv("DEX_FLOW_SERVICE_ADDRESS")})
	require.NoError(t, err)
	client, err := dex.NewClient(registry, cache, dex.ClientOptions{FlowServiceAddress: os.Getenv("DEX_FLOW_SERVICE_ADDRESS")})
	require.NoError(t, err)
	workerResult := make(chan error, 1)
	go func() { workerResult <- worker.Start() }()
	t.Cleanup(func() {
		stopContext, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(worker.Stop(stopContext), <-workerResult, client.Close(), cache.Close()))
	})
	registrationContext, cancelRegistration := context.WithTimeout(t.Context(), 30*time.Second)
	require.NoError(t, worker.WaitPullRegistered(registrationContext))
	cancelRegistration()
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	flowID := "resend-send-batch-emails-" + strconv.FormatInt(time.Now().UnixNano(), 10)

	_, err = client.StartFlow(ctx, flow, flowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	var result dex.FlowResult
	for {
		result, err = client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
		var timeout *dex.LongPollTimeoutError
		if errors.As(err, &timeout) {
			continue
		}
		require.NoError(t, err)
		break
	}
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output resend.SentEmailPage
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.Len(t, output.Data, 2)
	return output, flowID
}
