// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package close

import (
	"encoding/json"
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/api/v1"
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	connection := sdkgo.ConnectionRef{Provider: "close", Name: "close"}
	config := Config{BaseURL: endpoint}
	key := testAPIKey
	switch scenario.Name {
	case "getLead-missing-key":
		key = ""
	case "getLead-oversize":
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		connection: {APIKey: sdkgo.NewSecretString(key)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	writeContext := &closeMutationConformanceContext{attempt: 1}
	prior := conformancePriorAttempt(t, scenario.PriorHeartbeat, func(value []byte) { writeContext.heartbeat = value })
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) { writeContext.attempt = prior + int32(attempt) }, actions: map[string]conformanceOperationInvocation{
		"sendEmailDraft":    newConformanceMutationInvocation(t, scenario.Input, writeContext, client.SendEmailDraft(), connection, scenario.CallID),
		"sendSMSDraft":      newConformanceMutationInvocation(t, scenario.Input, writeContext, client.SendSMSDraft(), connection, scenario.CallID),
		"listMeetings":      newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListMeetings(), connection),
		"getMeeting":        newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetMeeting(), connection),
		"updateMeeting":     newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateMeeting(), connection, scenario.CallID),
		"deleteMeeting":     newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteMeeting(), connection, scenario.CallID),
		"listSMS":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListSMS(), connection),
		"getSMS":            newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetSMS(), connection),
		"createSMS":         newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateSMS(), connection, scenario.CallID),
		"updateSMSDraft":    newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateSMSDraft(), connection, scenario.CallID),
		"deleteSMS":         newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteSMS(), connection, scenario.CallID),
		"listEmails":        newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListEmails(), connection),
		"getEmail":          newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetEmail(), connection),
		"createEmail":       newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateEmail(), connection, scenario.CallID),
		"updateEmailDraft":  newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateEmailDraft(), connection, scenario.CallID),
		"deleteEmail":       newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteEmail(), connection, scenario.CallID),
		"listCalls":         newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListCalls(), connection),
		"getCall":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetCall(), connection),
		"logCall":           newConformanceMutationInvocation(t, scenario.Input, writeContext, client.LogCall(), connection, scenario.CallID),
		"updateCall":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateCall(), connection, scenario.CallID),
		"deleteCall":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteCall(), connection, scenario.CallID),
		"listNotes":         newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListNotes(), connection),
		"getNote":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetNote(), connection),
		"createNote":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateNote(), connection, scenario.CallID),
		"updateNote":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateNote(), connection, scenario.CallID),
		"deleteNote":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteNote(), connection, scenario.CallID),
		"listTasks":         newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListTasks(), connection),
		"getTask":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetTask(), connection),
		"createTask":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateTask(), connection, scenario.CallID),
		"updateTask":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateTask(), connection, scenario.CallID),
		"deleteTask":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteTask(), connection, scenario.CallID),
		"listOpportunities": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListOpportunities(), connection),
		"getOpportunity":    newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetOpportunity(), connection),
		"createOpportunity": newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateOpportunity(), connection, scenario.CallID),
		"updateOpportunity": newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateOpportunity(), connection, scenario.CallID),
		"deleteOpportunity": newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteOpportunity(), connection, scenario.CallID),
		"createLead":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateLead(), connection, scenario.CallID),
		"createContact":     newConformanceMutationInvocation(t, scenario.Input, writeContext, client.CreateContact(), connection, scenario.CallID),
		"listLeads":         newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListLeads(), connection),
		"getLead":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetLead(), connection),
		"updateLead":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateLead(), connection, scenario.CallID),
		"deleteLead":        newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteLead(), connection, scenario.CallID),
		"listContacts":      newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListContacts(), connection),
		"getContact":        newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetContact(), connection),
		"updateContact":     newConformanceMutationInvocation(t, scenario.Input, writeContext, client.UpdateContact(), connection, scenario.CallID),
		"deleteContact":     newConformanceMutationInvocation(t, scenario.Input, writeContext, client.DeleteContact(), connection, scenario.CallID),
	}}
}

type closeMutationConformanceContext struct {
	queryContext
	attempt   int32
	heartbeat json.RawMessage
}

func (context *closeMutationConformanceContext) Attempt() int32 { return context.attempt }

func (context *closeMutationConformanceContext) RecordHeartbeat(value any) error {
	encoded, err := json.Marshal(value)
	if err != nil {
		return err
	}
	context.heartbeat = encoded
	return nil
}

func (context *closeMutationConformanceContext) GetLastHeartbeatValue(target any) (bool, error) {
	if len(context.heartbeat) == 0 {
		return false, nil
	}
	return true, json.Unmarshal(context.heartbeat, target)
}
