// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package zego

import (
	"errors"
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{AppID: "12345", ServerSecret: sdkgo.NewSecretString("test-secret")}

	readNonce := newConformanceSyntheticRandomReader(scenario.RandomSeed).Read
	switch scenario.Name {
	case "getRoomUserCount-missing-secret":
		credentials.ServerSecret = sdkgo.NewSecretString("")
	case "getRoomUserCount-invalid-app-id":
		credentials.AppID = "012345"
	case "getRoomUserCount-nonce-failure":
		readNonce = func([]byte) (int, error) { return 0, errors.New("synthetic entropy failure") }
	}

	configuration := Config{}
	if scenario.Name == "getRoomUserCount-oversized" {
		configuration.MaxResponseBytes = 16
	}
	client, err := New(configuration, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport), nonceSourceOption{read: readNonce}, clockOption{now: conformanceFixedClock(t, scenario)})
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getRoomUserCount": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetRoomUserCount(), testConnection),
	}}
}
