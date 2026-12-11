# Changelog

## 0.1.0 (unreleased)

Personal data pass (2026-12-11), before the first release: phone numbers
moved into fictional or unassigned ranges (README, Personal data), webmail
addresses got non-personal local parts, business and scam-side domains moved
under example.com, example.net and example.org, and handles and user names
got a `demo` token. Every crate was re-measured: the rates are unchanged
except `links/disguised` (96.1% found, 94.0% at medium or high, from 95.8%
and 92.2%), where six lines now end in .org or .net instead of .info, .live
or .online.


First version: the corpora the Rust crates replay today, copied byte for byte
from their repositories on 2026-12-11.

- unmask: `innocent` (457 lines), `disguised` (472) from targa-unmask-rs c51be0b.
- links: `innocent` (342 lines), `disguised` (334) from targa-links-rs 9f5edc5.
- lookalike: `innocent` (499 pairs), `lookalikes` (447) from targa-lookalike-rs b69437b.
- contacts: `innocents` (394), `positives` (371), `innocents_2` (276),
  `positives_2` (232) from targa-contacts-rs 6b42e5d.
- profile: `innocent_profiles` (287), `scam_profiles` (280),
  `innocent_profiles_2` (120), `scam_profiles_2` (120, held out) from
  targa-profile-rs 20d7b90.
- qr: `hard_set`, 144 generated images exported from the generator in
  targa-qr-rs 9f9bd6e (tests/common/mod.rs), with an index of the payloads in
  each.
- A JSON Schema per tool, `manifest.json` with checksums and the Rust rates
  measured on 2026-12-11, `targets.json`, `tools/check.py` and `tools/sync.py`.
