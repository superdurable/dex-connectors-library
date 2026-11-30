//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package closelookup

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strconv"
	"sync/atomic"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/close/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestDraftSendRetainsBudgetAfterFailedDial(t *testing.T) {
	var emailWrites, emailReads atomic.Int32
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		channel := "email"
		switch r.URL.Path {
		case "/activity/email/acti_email/":
			if r.Method == http.MethodPut && emailWrites.Add(1) <= 2 {
				w.WriteHeader(http.StatusInternalServerError)
				return
			}
			if r.Method == http.MethodGet {
				emailReads.Add(1)
			}
		case "/activity/sms/acti_sms/":
			channel = "sms"
		default:
			http.NotFound(w, r)
			return
		}
		status := "outbox"
		if r.Method == http.MethodGet {
			status = "draft"
		}
		if err := json.NewEncoder(w).Encode(map[string]string{"id": "acti_" + channel, "lead_id": "lead_example", "status": status}); err != nil {
			t.Errorf("encode provider result: %v", err)
		}
	}))
	defer provider.Close()
	transport := &failThirdEmailDial{transport: provider.Client().Transport}
	reference := sdkgo.ConnectionRef{Provider: "close", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[close.Credentials]{reference: {APIKey: sdkgo.NewSecretString("example-key")}}
	providerClient, err := close.New(close.Config{BaseURL: provider.URL}, credentials, close.WithHTTPClient(&http.Client{Transport: transport}))
	require.NoError(t, err)
	connection, err := close.NewConnection(providerClient, reference)
	require.NoError(t, err)
	flow := NewSendDraftsFlow(connection)
	client := startExampleWorker(t, flow)
	ctx, cancel := context.WithTimeout(t.Context(), time.Minute)
	defer cancel()
	id := "close-dial-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, id, SendDraftsRequest{EmailID: "acti_email", SMSID: "acti_sms"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, id, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var outcome SendDraftsOutcome
	require.NoError(t, result.DecodeSingleOutput(&outcome))
	require.Equal(t, "outbox", outcome.Email.Status)
	require.Equal(t, "outbox", outcome.Message.Status)
	require.EqualValues(t, 4, transport.emailAttempts.Load())
	require.EqualValues(t, 3, emailWrites.Load())
	require.EqualValues(t, 3, emailReads.Load())
}

type failThirdEmailDial struct {
	transport     http.RoundTripper
	emailAttempts atomic.Int32
}

func (transport *failThirdEmailDial) RoundTrip(request *http.Request) (*http.Response, error) {
	if request.Method == http.MethodPut && request.URL.Path == "/activity/email/acti_email/" && transport.emailAttempts.Add(1) == 3 {
		// A closed loopback destination exercises net/http's real failed-dial trace.
		request = request.Clone(request.Context())
		request.URL.Host = "127.0.0.1:0"
	}
	return transport.transport.RoundTrip(request)
}
