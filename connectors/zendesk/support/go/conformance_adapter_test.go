// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package support_test

import (
	"encoding/json"
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/zendesk/support/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/api/v2"
const conformanceFixturePathPrefix = "/api/v2"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := testCredentialProvider()
	if scenario.Name == "countOrganizations-missing-credentials" {
		credentials = sdkgo.StaticCredentialProvider[support.Credentials]{}
	}
	client, err := support.New(support.Config{Subdomain: testSubdomain}, credentials, support.WithAPIBaseURL(endpoint), support.WithHTTPClient(transport))
	require.NoError(t, err)
	context := newZendeskDexContext("conformance")
	if len(scenario.PriorHeartbeat) != 0 {
		context.previousHeartbeat = append(json.RawMessage(nil), scenario.PriorHeartbeat...)
		var marker struct {
			Attempt int32 `json:"attempt"`
		}
		require.NoError(t, json.Unmarshal(scenario.PriorHeartbeat, &marker))
		context.attempt = marker.Attempt + 1
	}
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		if attempt > 1 {
			context.advanceAttempt()
		}
	}, actions: map[string]conformanceOperationInvocation{
		"searchTickets":          newConformanceQueryInvocation(t, scenario.Input, context, client.SearchTickets(), zendeskConnection),
		"getTicket":              newConformanceQueryInvocation(t, scenario.Input, context, client.GetTicket(), zendeskConnection),
		"createTicket":           newConformanceMutationInvocation(t, scenario.Input, context, client.CreateTicket(), zendeskConnection, scenario.CallID),
		"updateTicket":           newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateTicket(), zendeskConnection, scenario.CallID),
		"listTickets":            newConformanceQueryInvocation(t, scenario.Input, context, client.ListTickets(), zendeskConnection),
		"deleteTicket":           newConformanceMutationInvocation(t, scenario.Input, context, client.DeleteTicket(), zendeskConnection, scenario.CallID),
		"recoverSuspendedTicket": newConformanceMutationInvocation(t, scenario.Input, context, client.RecoverSuspendedTicket(), zendeskConnection, scenario.CallID),
		"listTicketFields":       newConformanceQueryInvocation(t, scenario.Input, context, client.ListTicketFields(), zendeskConnection),
		"getTicketField":         newConformanceQueryInvocation(t, scenario.Input, context, client.GetTicketField(), zendeskConnection),
		"listUsers":              newConformanceQueryInvocation(t, scenario.Input, context, client.ListUsers(), zendeskConnection),
		"getUser":                newConformanceQueryInvocation(t, scenario.Input, context, client.GetUser(), zendeskConnection),
		"searchUsers":            newConformanceQueryInvocation(t, scenario.Input, context, client.SearchUsers(), zendeskConnection),
		"createUser":             newConformanceMutationInvocation(t, scenario.Input, context, client.CreateUser(), zendeskConnection, scenario.CallID),
		"updateUser":             newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateUser(), zendeskConnection, scenario.CallID),
		"deleteUser":             newConformanceMutationInvocation(t, scenario.Input, context, client.DeleteUser(), zendeskConnection, scenario.CallID),
		"listOrganizations":      newConformanceQueryInvocation(t, scenario.Input, context, client.ListOrganizations(), zendeskConnection),
		"countOrganizations":     newConformanceQueryInvocation(t, scenario.Input, context, client.CountOrganizations(), zendeskConnection),
		"getOrganization":        newConformanceQueryInvocation(t, scenario.Input, context, client.GetOrganization(), zendeskConnection),
		"getOrganizationRelated": newConformanceQueryInvocation(t, scenario.Input, context, client.GetOrganizationRelated(), zendeskConnection),
		"listUserOrganizations":  newConformanceQueryInvocation(t, scenario.Input, context, client.ListUserOrganizations(), zendeskConnection),
		"getUserRelated":         newConformanceQueryInvocation(t, scenario.Input, context, client.GetUserRelated(), zendeskConnection),
		"createOrganization":     newConformanceMutationInvocation(t, scenario.Input, context, client.CreateOrganization(), zendeskConnection, scenario.CallID),
		"updateOrganization":     newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateOrganization(), zendeskConnection, scenario.CallID),
		"deleteOrganization":     newConformanceMutationInvocation(t, scenario.Input, context, client.DeleteOrganization(), zendeskConnection, scenario.CallID),
	}}
}
