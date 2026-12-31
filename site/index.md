# CLOGD

CLOGD (Compact Log Directives) is an open specification for configuring logging through
environment variables: which sinks are active, and which records reach each of them.

```bash
LOG_SINKS=stderr,file
LOG_STDERR='info, db=warning, !health'
LOG_FILE='debug, app{user.id=5}=trace'
```

## Specification

Read the [current version ({latest})](spec/{latest}/), or browse the source, the conformance
vectors and the changelog in [clogd-spec](https://github.com/clogd/clogd-spec). Every version
stays at its own address, `clogd.github.io/spec/<version>/`.

## Implementations

Each implements every profile of CLOGD 0.2.

| Language | Install | Repository |
| --- | --- | --- |
| Go | `go get github.com/clogd/clogd-go` | [clogd-go](https://github.com/clogd/clogd-go) |
| Java | `io.github.clogd:clogd` (Maven Central) | [clogd-java](https://github.com/clogd/clogd-java) |
| JavaScript | `npm install @clogd/extended` | [clogd-js](https://github.com/clogd/clogd-js) |
| PHP | `composer require clogd/extended` | [clogd-php](https://github.com/clogd/clogd-php) |
| Python | `pip install clogd` | [clogd-python](https://github.com/clogd/clogd-python) |
| Rust | `cargo add clogd` | [clogd-rust](https://github.com/clogd/clogd-rust) |

Integrations with logging libraries: `log/slog` (Go), `logging` (Python) and the `log` crate (Rust)
come with their implementation; more follow.

Questions, ideas and contributions are welcome on [GitHub](https://github.com/clogd).
