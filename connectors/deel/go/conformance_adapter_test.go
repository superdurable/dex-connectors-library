// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package deel

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/api"
const conformanceFixturePathPrefix = "/api"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "deel", Name: "deel"}
	config := Config{BaseURL: endpoint}
	token := "sample-deel-api-token"
	if scenario.Name == "getContract-missingToken" {
		token = ""
	}
	if scenario.Name == "listContracts-oversized" {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		reference: {APIToken: sdkgo.NewSecretString(token)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getContract":            newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetContract(), reference),
		"listContracts":          newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListContracts(), reference),
		"listContractTasks":      newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListContractTasks(), reference),
		"listContractAmendments": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListContractAmendments(), reference),
		"listTerminationReasons": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListTerminationReasons(), reference),
	}}
}
