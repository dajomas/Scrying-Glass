# Troubleshooting

| Symptom | Check |
|---|---|
| No campaigns in the Admin | Campaign ownership on `/users`, or create a campaign |
| Empty encounter | Select a campaign you own and press Switch |
| Viewer sees an access message | A viewer grant for that exact campaign and a client account |
| Creature cannot join the battle | A whole-number initiative (monsters: an initiative roll) |
| Healing does not revive | An explicitly dead creature needs Standing / recover first |
| Effect does not expire | Its anchor creature must reach the boundary through Next |
| Restore or action refused as stale | Reopen the dialog or refresh the preview |
| Admin looks out of date | Restart the server after HTML or Python changes; reload the browser |
| Character missing from a setup | Characters belong to the campaign, not to setups |
| Monster lookup offers nothing | One enabled source failed or was incomplete; retry, switch it off, or enter values yourself |
| Statblock "not available on this platform" | `prlimit` on Linux, or a supported platform |
| Server does not start: port in use | Another instance or service is using that port |

Several admins can work at the same time, but most changes do not detect that someone else changed
the same thing a moment earlier. Agree who does what.

For server problems (permissions, ports, the service, the proxy), see
[Systemd deployment](Systemd-Deployment#troubleshooting).
