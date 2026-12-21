# knotum Bot

The Discord bot of the knotum platform: tutoring management on Discord, backed by the
[knotum API](https://github.com/knotum/api).

The Discord rules it keeps and its contracts with the knotum API are in [`docs/`](docs/README.md).

## Development

Needs `uv`, `just` and a `.env` (see [`.env.example`](.env.example)).

| Command | |
|---|---|
| `just dev` | run the bot |
| `just dev-synced` | run it and sync the slash commands |
| `just dev-local-core` | run it against the local knotum-core checkout (`core_path` in the justfile) |
| `just check` | lint, format check, typecheck and tests - keep green before every push |

Everything else is in the [`justfile`](justfile).

See the [contributor guide](https://github.com/knotum/.github/blob/main/CONTRIBUTING.md) for the shared workflow, reviews
and rules for agents.

## Releasing

Merging the release PR (`chore(main): release X.Y.Z`) is the release: tag, image and deploy follow. Never bump
the version or tag by hand - the conventional commits on `main` (`feat`, `fix`, `!`) drive both.

See the [shared release contract](https://github.com/knotum/workflows/blob/main/docs/specs/release-flow.md)
and [deployment inputs](https://github.com/knotum/workflows#calling-deployyml).
The [API rollback example](https://github.com/knotum/api#rolling-back) includes API-specific migration steps.
Check the target service's compose file and storage compatibility before restoring a release.
