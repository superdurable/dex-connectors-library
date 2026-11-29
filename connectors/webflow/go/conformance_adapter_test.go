// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package webflow

import (
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"net/http"
	"testing"
)

const conformanceEndpointPath = "/v2"
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	reference := sdkgo.ConnectionRef{Provider: "webflow", Name: "webflow"}
	config := Config{BaseURL: endpoint}
	if scenario.Name == "listCollectionItems-oversized" {
		config.MaxResponseBytes = 16
	}
	token := "test-token"
	if scenario.Name == "getCollection-missing-token" {
		token = ""
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{reference: {SiteToken: sdkgo.NewSecretString(token)}}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listCollections":         newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListCollections(), reference),
		"getCollection":           newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.GetCollection(), reference),
		"listLiveCollectionItems": newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListLiveCollectionItems(), reference),
		"getLiveCollectionItem":   newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.GetLiveCollectionItem(), reference),
		"listCollectionItems":     newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListCollectionItems(), reference),
		"getCollectionItem":       newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.GetCollectionItem(), reference),
	}}
}
