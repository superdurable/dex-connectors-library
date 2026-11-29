// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package facebookleadads

import (
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"net/http"
	"strings"
	"testing"
)

const conformanceEndpointPath = "/v25.0"
const conformanceFixturePathPrefix = "/v25.0"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "facebook-lead-ads", Name: "facebook-lead-ads"}
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-smallLimit") {
		config.MaxResponseBytes = 16
	}
	token := "test-page-token"
	if strings.HasSuffix(scenario.Name, "-invalidKey") {
		token = "invalid\nkey"
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{reference: {PageAccessToken: sdkgo.NewSecretString(token)}}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listLeads":     newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListLeads(), reference),
		"listLeadForms": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListLeadForms(), reference),
		"getLead":       newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetLead(), reference),
	}}
}
