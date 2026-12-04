// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package tiankechat

import (
	"io"
	"net/http"
	"strings"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

type conformanceRequestDependencies struct {
	clock  func() time.Time
	random io.Reader
}

func (dependencies conformanceRequestDependencies) applyClientOption(client *Client) {
	client.requestClock = dependencies.clock
	client.requestRandom = dependencies.random
}

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{AppID: "ap_REDACTED_APP_ID", AppSecret: sdkgo.NewSecretString("tks_REDACTED_APP_SECRET")}
	config := Config{BaseURL: endpoint}
	random := io.Reader(newConformanceSyntheticRandomReader(scenario.RandomSeed))
	switch scenario.Name {
	case "listKnowledgeEntries-missing-credentials":
		credentials.AppSecret = sdkgo.NewSecretString("")
	case "listKnowledgeEntries-short-app-id":
		credentials.AppID = "ap_"
	case "listKnowledgeEntries-oversize":
		config.MaxResponseBytes = 4
	case "listKnowledgeEntries-nonce-unavailable":
		random = strings.NewReader("")
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials},
		WithHTTPClient(transport), conformanceRequestDependencies{conformanceFixedClock(t, scenario), random})
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listKnowledgeEntries": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListKnowledgeEntries(), testConnection),
	}}
}
