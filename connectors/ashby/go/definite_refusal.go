// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package ashby

import (
	"bytes"
	"encoding/json"
	"net/http"
	"strings"
)

// isDefiniteRefusalStatus identifies HTTP statuses that prove a provider refused a write.
func isDefiniteRefusalStatus(status int, body []byte) bool {
	switch status {
	case http.StatusBadRequest, http.StatusUnauthorized, http.StatusForbidden, http.StatusNotFound,
		http.StatusLengthRequired, http.StatusRequestEntityTooLarge, http.StatusRequestURITooLong,
		http.StatusUnsupportedMediaType, http.StatusUnprocessableEntity:
		var rejection map[string]json.RawMessage
		if json.Unmarshal(body, &rejection) != nil {
			return false
		}
		if accepted, ok := rejection["success"]; ok && bytes.Equal(bytes.TrimSpace(accepted), []byte("true")) {
			return false
		}
		for _, field := range []string{"data", "result", "results"} {
			if !ashbyResponseFieldEmpty(rejection[field], false) {
				return false
			}
		}
		for _, field := range []string{"code", "message", "error", "errors", "errorInfo"} {
			if !ashbyResponseFieldEmpty(rejection[field], true) {
				return true
			}
		}
	}
	return false
}

func isDefiniteAshbyBusinessRefusal(body []byte) bool {
	var response struct {
		Success   *bool `json:"success"`
		ErrorInfo struct {
			Code string `json:"code"`
		} `json:"errorInfo"`
		Results json.RawMessage `json:"results"`
		Data    json.RawMessage `json:"data"`
	}
	if json.Unmarshal(body, &response) != nil || response.Success == nil || *response.Success || strings.TrimSpace(response.ErrorInfo.Code) == "" {
		return false
	}
	for _, value := range []json.RawMessage{response.Results, response.Data} {
		if !ashbyResponseFieldEmpty(value, false) {
			return false
		}
	}
	return true
}

func ashbyResponseFieldEmpty(value json.RawMessage, allowEmptyString bool) bool {
	if len(value) == 0 {
		return true
	}
	var compact bytes.Buffer
	if err := json.Compact(&compact, value); err != nil {
		return false
	}
	switch compact.String() {
	case "null", "{}", "[]":
		return true
	case `""`:
		return allowEmptyString
	}
	return false
}
