# Publishing

## On claude.ai (artifacts available)

Publish the built HTML as an artifact and declare the Strava connector so the page refreshes itself when the user opens it:

```json
"capabilities": {"mcp": {"servers": [{"server": "Strava", "tools": ["list_activities", "get_gear"]}]}}
```

- Set `"live": {"enabled": true, "rangeStart": "<26 weeks ago>"}` in data.json before building.
- The page first renders the snapshot, then swaps in live data after the viewer allows Strava. If the viewer has no Strava connection, the snapshot stays and the status line says why.
- Updates: republish to the same artifact so the link stays. Keep `data.json` (offer to save it in the user's project or files) so the next update starts from it.
- Artifacts are private until the user shares them. Health data is in the page: remind the user of that before they share the link.

## Elsewhere (Claude Code, other agents)

Set `"live": {"enabled": false}`, build, and hand over `season.html`. It works offline from the snapshot. Rebuild to refresh.

## Privacy

- Never put another person's data in the page.
- Do not publish the page publicly on the user's behalf.
- The repo's `assets/example.json` is fictional; never replace it with a real athlete's data.
