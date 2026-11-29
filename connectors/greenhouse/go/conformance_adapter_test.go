// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package greenhouse

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/v3"
const conformanceFixturePathPrefix = "/v3"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "greenhouse", Name: "greenhouse"}
	config := Config{BaseURL: endpoint}
	if scenario.Name == "listCandidates-oversized" || scenario.Name == "listCandidates-server-before-body-limit" {
		config.MaxResponseBytes = 16
	}
	credentials := Credentials{ClientID: "sample-client-id", ClientSecret: sdkgo.NewSecretString("sample-client-secret"), AccessToken: sdkgo.NewSecretString("sample-access-token")}
	switch scenario.Name {
	case "getCandidate-shared-credential":
		require.NoError(t, credentials.UnmarshalSharedCredential([]byte(`{"client_id":"sample-client-id","access_token":"sample-access-token"}`)))
	case "getCandidate-missing-token":
		credentials.AccessToken = sdkgo.NewSecretString("")
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{reference: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getCandidate":   newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetCandidate(), reference),
		"listCandidates": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListCandidates(), reference),
	}}
}
