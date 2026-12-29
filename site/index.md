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

| Language | Repository |
| --- | --- |
| Go | [clogd-go](https://github.com/clogd/clogd-go) |
| Java | [clogd-java](https://github.com/clogd/clogd-java) |
| JavaScript | [clogd-js](https://github.com/clogd/clogd-js) |
| PHP | [clogd-php](https://github.com/clogd/clogd-php) |
| Python | [clogd-python](https://github.com/clogd/clogd-python) |
| Rust | [clogd-rust](https://github.com/clogd/clogd-rust) |

Questions, ideas and contributions are welcome on [GitHub](https://github.com/clogd).
