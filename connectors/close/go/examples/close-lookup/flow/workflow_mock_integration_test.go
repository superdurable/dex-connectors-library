//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package closelookup

import (
	"context"
	"errors"
	"os"
	"path/filepath"
	"strconv"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/close/go/closemock"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestMockAnswersWithRealDex(t *testing.T) {
	mock := closemock.New(t, ConnectionName)
	flow := NewFlow(mock.Connection())
	sendFlow := NewSendDraftsFlow(mock.Connection())
	client := startExampleWorker(t, flow, sendFlow)
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	flowID := "close-lookup-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err := client.StartFlow(ctx, flow, flowID, Request{}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var outcome Outcome
	require.NoError(t, result.DecodeSingleOutput(&outcome))
	require.Len(t, mock.ListLeads().Calls(), 1)
	require.Len(t, mock.GetLead().Calls(), 1)
	require.Len(t, mock.CreateContact().Calls(), 1)
	require.Len(t, mock.ListContacts().Calls(), 1)
	require.Len(t, mock.ListOpportunities().Calls(), 1)
	require.Len(t, mock.ListTasks().Calls(), 1)
	require.Len(t, mock.ListNotes().Calls(), 1)
	require.Len(t, mock.ListCalls().Calls(), 1)
	require.Len(t, mock.ListEmails().Calls(), 1)
	require.Len(t, mock.ListSMS().Calls(), 1)
	require.Len(t, mock.ListMeetings().Calls(), 1)
	require.Len(t, outcome.Contacts, 1)
	require.Len(t, outcome.Opportunities, 1)
	require.Len(t, outcome.Tasks, 1)
	require.Len(t, outcome.Notes, 1)
	require.Len(t, outcome.Calls, 1)
	require.Len(t, outcome.Emails, 1)
	require.Len(t, outcome.Messages, 1)
	require.Len(t, outcome.Meetings, 1)
	sendFlowID := "close-send-drafts-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, sendFlow, sendFlowID, SendDraftsRequest{EmailID: "acti_email_meridian1", SMSID: "acti_sms_meridian1"}, dex.StartFlowOptions{})
	require.NoError(t, err)
	sendResult, err := client.WaitForFlow(ctx, sendFlowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	require.Equal(t, dex.FlowCompleted, sendResult.Status, sendResult.ErrorMessage)
	var sentDrafts SendDraftsOutcome
	require.NoError(t, sendResult.DecodeSingleOutput(&sentDrafts))
	require.Equal(t, "outbox", sentDrafts.Email.Status)
	require.Equal(t, "outbox", sentDrafts.Message.Status)
	require.Len(t, mock.SendEmailDraft().Calls(), 1)
	require.Len(t, mock.SendSMSDraft().Calls(), 1)
}

func startExampleWorker(t *testing.T, flows ...dex.Flow) *dex.Client {
	t.Helper()
	registry, err := dex.NewRegistry(flows)
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	t.Cleanup(func() { require.NoError(t, cache.Close()) })
	server := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	if server == "" {
		server = "127.0.0.1:8801"
	}
	worker, err := dex.NewWorker(registry, cache, dex.WorkerOptions{FlowServiceAddress: server})
	require.NoError(t, err)
	workerResult := make(chan error, 1)
	go func() { workerResult <- worker.Start() }()
	t.Cleanup(func() {
		ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(worker.Stop(ctx), <-workerResult))
	})
	{
		registrationContext, cancelRegistration := context.WithTimeout(t.Context(), 30*time.Second)
		registrationError := worker.WaitPullRegistered(registrationContext)
		cancelRegistration()
		require.NoError(t, registrationError)
	}
	client, err := dex.NewClient(registry, cache, dex.ClientOptions{FlowServiceAddress: server})
	require.NoError(t, err)
	t.Cleanup(func() { require.NoError(t, client.Close()) })
	return client
}
