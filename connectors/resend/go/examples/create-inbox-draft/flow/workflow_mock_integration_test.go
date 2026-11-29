//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package createinboxdraft

import (
	"context"
	"encoding/json"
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

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/resend/go"
	"github.com/superdurable/dex-connectors-library/connectors/resend/go/resendmock"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestMockBackedFlowWithRealDex(t *testing.T) {
	mock := resendmock.New(t, ConnectionName)
	input := Request{InboxID: "inbox-1", To: []string{"customer@example.test"}, Subject: "Hello", Text: "Draft"}
	output, flowID := runInboxDraft(t, mock.Connection(), input)
	require.Equal(t, "draft-1", output.ID)
	calls := mock.CreateInboxDraft().Calls()
	require.Len(t, calls, 1)
	require.Equal(t, flowID, calls[0].FlowID)
	require.Equal(t, resend.CreateInboxDraftInput(input), calls[0].Input)
	require.Equal(t, resend.CreateInboxDraftBranchCreated, calls[0].Branch)
}

func TestCreateInboxDraftReusesProviderKeyAfterUnknownOutcome(t *testing.T) {
	var calls atomic.Int32
	keys := make(chan string, 2)
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		assert.Equal(t, http.MethodPost, r.Method)
		assert.Equal(t, "/inboxes/inbox-1/drafts", r.URL.Path)
		assert.Equal(t, "Bearer local-test-key", r.Header.Get("Authorization"))
		var body map[string]string
		if assert.NoError(t, json.NewDecoder(r.Body).Decode(&body)) {
			assert.Equal(t, map[string]string{"text": "草稿"}, body)
		}
		select {
		case keys <- r.Header.Get("Idempotency-Key"):
		default:
			w.WriteHeader(http.StatusBadRequest)
			return
		}
		if calls.Add(1) == 1 {
			w.WriteHeader(http.StatusConflict)
			return
		}
		w.WriteHeader(http.StatusCreated)
		if _, err := io.WriteString(w, `{"id":"draft-confirmed","text":"private"}`); err != nil {
			t.Errorf("write draft reply: %v", err)
		}
	}))
	defer server.Close()
	reference := sdkgo.ConnectionRef{Provider: "resend", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[resend.Credentials]{reference: {APIKey: sdkgo.NewSecretString("local-test-key")}}
	provider, err := resend.New(resend.Config{BaseURL: server.URL}, credentials)
	require.NoError(t, err)
	connection, err := resend.NewConnection(provider, reference)
	require.NoError(t, err)
	output, _ := runInboxDraft(t, connection, Request{InboxID: "inbox-1", Text: "草稿"})
	require.Equal(t, resend.InboxDraftReference{ID: "draft-confirmed"}, output)
	require.Len(t, keys, 2)
	first, second := <-keys, <-keys
	require.NotEmpty(t, first)
	require.Equal(t, first, second)
}

func runInboxDraft(t *testing.T, connection resend.Connection, input Request) (resend.InboxDraftReference, string) {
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
	flowID := "resend-create-inbox-draft-" + strconv.FormatInt(time.Now().UnixNano(), 10)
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
	var output resend.InboxDraftReference
	require.NoError(t, result.DecodeSingleOutput(&output))
	return output, flowID
}
