# Changelog

## 0.2.0 (2026-12-11)

A held-out set for the new wording and payment checks, and every corpus they
were built from marked as tuning.

- Added, held out: `wording/scam_messages` (600) and `wording/honest_messages`
  (600), `profile/scam_profiles_3` (300) and `profile/innocent_profiles_3`
  (300), in five languages, written by eight writers who had seen no rule,
  code or earlier corpus (README, "The held-out set of 2026-12-11"). One
  first name was changed in two entries before publishing; the figures did
  not move. Schemas: `schemas/wording.schema.json`, and `flat_scam` and
  `flat_innocent` in `schemas/profile.schema.json`.
- Measured once with the published crates (`targa` 0.2.0, `targa-wording`
  0.1.0, `targa-payments` 0.1.0, `targa-profile` 0.2.0) by the new
  `tools/measure`; the rates by language and by category are in
  `manifest.json`:
  - scam messages: 80.2% (481 of 600) with a wording or payment finding at
    medium or high; the wording alone 77.2%, its rules alone 52.3%; high
    only 47.7%;
  - honest messages: 4.0% (24 of 600) with wording at medium or high; rules
    alone 4.3%; high only 1.3%;
  - scam profiles: 76.3% (229 of 300) at medium or high risk, against 13.7%
    for targa-profile 0.1.2 on the same profiles; high only 41.3%;
  - honest profiles: 1.0% (3 of 300) at medium or high risk, 1.0% for 0.1.2;
    high only 0.7%.
- `profile/scam_profiles_2` is tuning now: targa-wording was built with it
  in view and its scorer trained on it. The notes of the other profile
  corpora, `contacts/innocents`, `contacts/innocents_2` and `links/innocent`
  say they are in that training data too.
- The four profile corpora re-measured with targa-profile 0.2.0.
- A fictional profile's first name changed in `profile/innocent_profiles_2`
  (after 0.1.1).
- `targets.json`: entries for targa-wording and targa-payments (Rust, Python,
  JavaScript); the Python and JavaScript repos are marked active, with the
  registry each publishes to.

## 0.1.1 (2026-12-11)

Remaining example domains, mailboxes, handles and phone numbers moved to
fictional or reserved forms. Rates unchanged.

## 0.1.0 (2026-12-11)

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
