"""SG-TODO-045: campaign tokens in Campaign Setup, and Fled/Captured when a foe leaves a battle."""
import json
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from playwright.sync_api import expect

from helpers import open_workflow, prepare_battle, row, show_rosters, start_battle


def call(server, token, path):
    request = Request(server.admin + '/api/integration/v1' + path, headers={'Authorization': f'Bearer {token}'})
    try:
        with urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read())
    except HTTPError as error:
        return error.code, json.loads(error.read())


def test_campaign_token_create_use_replace_and_revoke(sessions, server):
    dm = sessions("dm").login("admin")
    open_workflow(dm, "campaign")
    dm.locator("#campaignTokensTitle").click()
    expect(dm.locator("#integrationTokenNotice")).to_contain_text("no integration tokens")
    dm.fill("#integrationTokenName", "Looking Glass – Thursday")
    dm.select_option("#integrationTokenScopes", "read")
    dm.click("#createIntegrationToken")
    value = dm.locator("#integrationTokenValue")
    expect(value).to_have_value(re.compile(r"^sgc_[A-Za-z0-9_-]{40,}$"))
    token = value.input_value()
    token_row = dm.locator("#integrationTokenRows tr", has_text="Looking Glass – Thursday")
    expect(token_row).to_contain_text("Read only")
    expect(token_row).to_contain_text("…" + token[-4:])
    last_used = token_row.locator("td").nth(3)
    expect(last_used).to_have_text("Never")

    status, body = call(server, token, "/whoami")
    assert status == 200 and body["campaign"]["name"] == "Default"
    campaign = body["campaign"]["id"]
    assert call(server, token, f"/campaigns/{campaign}")[0] == 200

    dm.click("#hideIntegrationToken")
    expect(dm.locator("#integrationTokenShown")).to_be_hidden()
    dm.locator("#campaignTokensTitle").click()
    dm.locator("#campaignTokensTitle").click()  # reopen: the list shows the last use
    expect(last_used).not_to_have_text("Never")
    expect(last_used).to_contain_text("127.0.0.1")

    token_row.get_by_role("button", name="Replace").click()
    expect(dm.locator("#integrationTokenShown")).to_be_visible()
    replaced = value.input_value()
    assert replaced.startswith("sgc_") and replaced != token
    assert call(server, token, "/whoami")[0] == 401
    assert call(server, replaced, "/whoami")[0] == 200

    token_row.get_by_role("button", name="Revoke").click()
    expect(dm.locator("#integrationTokenRows tr")).to_have_count(0)
    expect(dm.locator("#integrationTokenShown")).to_be_hidden()
    assert call(server, replaced, "/whoami")[0] == 401


def test_leaving_a_running_battle_asks_fled_or_captured(sessions, server):
    dm = sessions("dm").login("admin")
    open_workflow(dm, "campaign")
    dm.locator("#campaignTokensTitle").click()
    dm.fill("#integrationTokenName", "history")
    dm.click("#createIntegrationToken")
    value = dm.locator("#integrationTokenValue")
    expect(value).to_have_value(re.compile(r"^sgc_"))  # the token arrives after the request
    token = value.input_value()
    status, body = call(server, token, "/whoami")
    assert status == 200, body
    campaign = body["campaign"]["id"]

    open_workflow(dm, "preparation")
    prepare_battle(dm, monsters=(("Orc", 10, 15), ("Kobold", 8, 5)))
    start_battle(dm)
    show_rosters(dm)
    leave = row(dm, "monsters", "Kobold").locator("button[data-ma]")
    leave.click()
    dialog = dm.locator("dialog.departure-dialog")
    expect(dialog).to_be_visible()
    expect(dialog).to_contain_text("Kobold")
    dialog.get_by_role("button", name="Cancel").click()
    expect(dialog).to_have_count(0)
    expect(leave).to_have_text("In Battle")
    leave.click()
    dm.locator("dialog.departure-dialog").get_by_role("button", name="Captured").click()
    expect(leave).to_have_text("Join Battle")

    status, body = call(server, token, f"/campaigns/{campaign}/battles")
    assert status == 200
    battle = body["battles"][0]
    assert battle["outcome"] == "running"
    assert {foe["name"]: foe["state"] for foe in battle["foes"]}["Kobold"] == "captured"
