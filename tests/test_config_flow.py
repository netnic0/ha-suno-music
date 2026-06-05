"""Tests for the Suno Music config flow."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType

from custom_components.suno_music.const import CONF_BASE_URL, DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def test_user_step_success(hass):
    with patch(
        "custom_components.suno_music.config_flow._probe_suno_api",
        new=AsyncMock(return_value=None),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "user"

        result2 = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={CONF_BASE_URL: "http://localhost:3000"},
        )
        assert result2["type"] == FlowResultType.CREATE_ENTRY
        assert result2["data"][CONF_BASE_URL] == "http://localhost:3000"


async def test_user_step_cannot_connect(hass):
    from custom_components.suno_music.api.exceptions import SunoConnectionError

    with patch(
        "custom_components.suno_music.config_flow._probe_suno_api",
        new=AsyncMock(side_effect=SunoConnectionError("refused")),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result2 = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={CONF_BASE_URL: "http://badhost:9999"},
        )
        assert result2["type"] == FlowResultType.FORM
        assert result2["errors"]["base"] == "cannot_connect"


async def test_already_configured_abort(hass):
    from homeassistant.data_entry_flow import FlowResultType

    with patch(
        "custom_components.suno_music.config_flow._probe_suno_api",
        new=AsyncMock(return_value=None),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={CONF_BASE_URL: "http://localhost:3000"},
        )

        result2 = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result3 = await hass.config_entries.flow.async_configure(
            result2["flow_id"],
            user_input={CONF_BASE_URL: "http://localhost:3000"},
        )
        assert result3["type"] == FlowResultType.ABORT
        assert result3["reason"] == "already_configured"
