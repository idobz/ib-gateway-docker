# Fork notes (idobz/ib-gateway-docker)

This fork tracks `gnzsnz/ib-gateway-docker` and keeps its own changes as small as
possible, so that upgrading is a plain merge of `upstream/master`.

## Base

- Upstream `master` @ `7d592a1` (2026-09-15).
- Channel used: `stable` = IB Gateway **10.45.1j**, IBC **3.24.1**.

## Why this rebuild (2026-09-19)

The Trading repo moved to nautilus-trader 2.0, whose Rust IB client (`ibapi` 3.3.0)
handshakes `v213..225` and rejects any gateway reporting an API server version below
213. The previous gateway, 10.37.1l, reports 203, so every connection failed with the
generic `Failed to connect to IB Gateway/TWS`. Server version 219 = TWS 10.43 and
223 = 10.45, so 10.45.1j clears the floor.

## Differences from upstream

1. `docker-compose.yml`: use the `stable` build context and image tag, project name
   `algo-trader-gateway`, `restart: unless-stopped`.
   - The tag matters: `notebooks/maintenance/monitor.py` finds the container with
     `ancestor=ghcr.io/gnzsnz/ib-gateway:stable` and rebuilds through
     `docker compose -f ../ib-gateway-docker/docker-compose.yml up -d`.
2. `docker-compose.yml`: named volume `tws_settings` mounted at
   `/home/ibgateway/tws_settings`, with `TWS_SETTINGS_PATH` defaulting to it.
   - Settings (`jts.ini`, the auto-restart token directory, `launcher.log`) persist
     across container recreation, so the 04:00 restart stays a silent token restart.
   - It is deliberately NOT mounted over `/home/ibgateway/Jts`: that is the install
     directory, and a non-empty named volume is never refilled from a new image, so a
     version bump would launch into a missing `Jts/ibgateway/<version>`.
   - The volume name is unchanged from the old fork (`algo-trader-gateway_tws_settings`),
     so the existing token and `jts.ini` are reused. Its leftover `ibgateway/` and
     `jars/` directories are harmless and can be deleted.
3. `stable/config/ibc/config.ini.tmpl`: `CommandServerPort=7462` (was `0`).
   - `monitor.py` uses it for the IBC `RESTART` fast path (no re-authentication).
   - The file has CRLF line endings; keep them when editing.

## Deliberately not carried over from `WORKING_VERSION` (b13e0ef..ba91d78)

- The x11vnc -> tightvnc swap (Dockerfile packages, `run.sh`, `common.sh`).
  Verified 2026-09-19 that upstream's x11vnc setup (with its Xvfb socket wait) works
  with the VNC client in use, so upstream's scripts are kept as-is.
- Extra debug packages (nano, net-tools, lsof, scrot, ...).
- The `Jts`-wide volume (see above).
- `vnc_handshake_simulator.py` still lives on `WORKING_VERSION`; restore it with
  `git checkout WORKING_VERSION -- vnc_handshake_simulator.py` if wanted.

## Dependents in the Trading repo

`notebooks/maintenance/monitor.py`: `GATEWAY_IMAGE`, `GATEWAY_COMPOSE`,
`IBC_COMMAND_PORT` and `GATEWAY_SETTINGS_DIR` (where `launcher.log` is read).

## Upgrading

```
git fetch upstream
git merge upstream/master
```

Expected conflicts are limited to `docker-compose.yml` and `stable/config/ibc/config.ini.tmpl`.
The old branch is kept as `backup/working-version-10.37`.
