# targa-testdata

The test corpora of the Targa toolkit against spam, scams and abuse, in one
place and in no programming language. The Rust, Python and JavaScript
versions of every tool replay the same files, so their rates can be compared
and a port can show it does what the original does.

Everything here is plain JSON, plus PNG and JPEG images for the QR reader.
Each corpus has a JSON Schema, a checksum and the rates the Rust crate
measured on it.

## Layout

```
manifest.json            every corpus: tool, kind, split, languages, count, sha256, source, Rust rates
targets.json             where each implementation repo keeps the files
schemas/<tool>.schema.json
<tool>/<corpus>.json
qr/images/               the images named in qr/hard_set.json
tools/check.py           validates every corpus against its schema and the manifest
tools/sync.py            copies the corpora into an implementation checkout, or reports drift
tools/measure/           measures the published crates on the held-out corpora (Rust, crates.io)
```

| Tool | Corpus | Entries | Kind | Split | Rust, measured 2026-12-11 |
|---|---|---|---|---|---|
| unmask | `innocent` | 457 lines | negative | tuning | 0 medium or high; 45 low only |
| unmask | `disguised` | 472 lines | positive | tuning | 93.4% found, 76.9% at medium or high |
| links | `innocent` | 342 lines | negative | tuning | 0 medium or high; 27 low hints |
| links | `disguised` | 334 lines | positive | tuning | 96.1% found, 94.0% at medium or high |
| lookalike | `innocent` | 499 pairs | negative | tuning | 1 medium (a known false alarm); 200 low |
| lookalike | `lookalikes` | 447 pairs | positive | tuning | 98.9% with the expected reason, 72.5% at medium or high |
| contacts | `innocents` | 394 lines | negative | tuning | 0 medium or high; 2 low |
| contacts | `positives` | 371 lines, 378 contacts | positive | tuning | 100% found, 96.8% at medium or high |
| contacts | `innocents_2` | 276 lines | negative | tuning | 0 medium or high; 0 low |
| contacts | `positives_2` | 232 lines, 234 contacts | positive | tuning | 95.3% found, 94.4% at medium or high |
| profile | `innocent_profiles` | 287 profiles | negative | tuning | 0 above low risk |
| profile | `scam_profiles` | 280 profiles | positive | tuning | 97.6% of categories found at medium or high; 98.2% medium or high risk |
| profile | `innocent_profiles_2` | 120 profiles | negative | tuning | 0 above low risk |
| profile | `scam_profiles_2` | 120 profiles | positive | tuning | 95.8% of categories found at medium or high; 95.8% medium or high risk |
| profile | `scam_profiles_3` | 300 profiles | positive | **held out** | 76.3% medium or high risk (229); high only 41.3%; targa-profile 0.1.2: 13.7% |
| profile | `innocent_profiles_3` | 300 profiles | negative | **held out** | 1.0% medium or high risk (3); high only 0.7%; targa-profile 0.1.2: 1.0% |
| wording | `scam_messages` | 600 messages | positive | **held out** | 80.2% wording or payment at medium or high (481); high only 47.7%; wording alone 77.2%, rules alone 52.3% |
| wording | `honest_messages` | 600 messages | negative | **held out** | 4.0% wording at medium or high (24); high only 1.3%; rules alone 4.3% |
| qr | `hard_set` | 144 images | positive | tuning | 137 read (rqrr: 60, rxing: 80) |

The profile rates are targa-profile 0.2.0 (it reads wording with
targa-wording and payment details with targa-payments). The held-out rows
are the published crates `targa` 0.2.0, `targa-wording` 0.1.0,
`targa-payments` 0.1.0 and `targa-profile` 0.2.0, with 0.1.2 beside them for
the comparison; `manifest.json` also holds their rates by language and by
category.

`negative` corpora hold honest text that should raise no alarm. `positive`
corpora hold something that should be found: a disguised word, a hidden
link, a copied name, a shared contact, a scam profile, a QR code. The exact
rule for each, and what counts as a catch, is in the corpus's `about` field or
its schema's description.

## Tuning and held out

A **tuning** corpus has been used to build or adjust a tool's rules. Its
rate shows that nothing regressed, not how the tool does on text it has not
seen. A **held-out** corpus has never been used to change a rule: its rate is
the honest estimate.

**Rule: a held-out corpus is never used for tuning.** Do not read its misses
to write a rule, a phrase list or a threshold, in any implementation. If that
happens anyway, move the corpus to `tuning` in the manifest, say why in its
`note`, and write a new held-out set. Two corpora here were held out once and
are tuning now: `contacts/positives_2` (its first run found 83.3%, then its
misses were fixed) and `profile/innocent_profiles_2` (its first run led to
two rules).

`profile/scam_profiles_2` was held out until targa-profile 0.1.2. The wording
check that targa-profile 0.2.0 uses (targa-wording) was built with it in
view and its scorer was trained on it, so it is tuning now, like every
profile corpus and the honest lines of `contacts/innocents`,
`contacts/innocents_2` and `links/innocent`, which are in that training data
too.

## The held-out set of 2026-12-11

Four corpora, 1,800 entries in English, Spanish, Portuguese, Russian and
Chinese, are held out today:

| Corpus | Entries | What is in it |
|---|---|---|
| `wording/scam_messages` | 600 | en 200; es, pt, ru, zh 100 each; ten scam categories, 60 each |
| `wording/honest_messages` | 600 | en 200; es, pt, ru, zh 100 each; `context` names the situation |
| `profile/scam_profiles_3` | 300 | en 100; es, pt, ru, zh 50 each; ten scam categories, 30 each |
| `profile/innocent_profiles_3` | 300 | en 100; es, pt, ru, zh 50 each; `category` names the honest kind of profile |

The categories are investment, job, romance, giveaway, marketplace,
impersonation, phishing, adult (plain, non-graphic), account_sale and
extortion. Eight writers each took one slice (scam messages in English, in
Spanish and Portuguese, in Russian and Chinese; the same three for honest
messages; scam profiles; honest profiles), each with its own personas,
regions and platforms: chat apps, dating apps, job boards, marketplaces.
They wrote from general knowledge of the spam, scams and abuse seen on
those apps in 2025 and 2026, and of ordinary talk on the same apps. None of
them saw a detection rule, a word list, code, an earlier test set or
another corpus; they had no access to any project repository and did not
search the web. The only shared input was a one-page brief on format,
counts and contacts.

Scam entries include early openers (a wrong number, a romance chat before
any money is asked for) and avoid stock phrases. Honest entries are built
to be hard: bill splits in crypto, Pix, Bizum and MB Way; buyers and
sellers sharing phone numbers; real recruiters; support agents; warnings
that quote scam lines; jokes; flirting; traders talking about returns;
moderators announcing giveaways; people sharing their own wallet to get
paid; family money talk. About a quarter of the entries carry a payment
detail and about 40% a way to talk elsewhere, in the scam and the honest
sets alike.

Afterwards, wallet addresses written with the right shape but no valid
checksum were replaced by random addresses of the same type with a valid
checksum, and one first name was changed in two entries; re-measured, no
figure moved. No other text changed.

The set was measured once, with the published crates, by
`tools/measure` (`cargo run --release --manifest-path
tools/measure/Cargo.toml -- .`), and has not been used to build, tune or
train anything. It is not copied into the implementation repositories, so
that no test there can come to depend on it.

## How the rates are measured

Each corpus in `manifest.json` has a `rust` block: the crate, version and
commit, the date, the command that prints the figures, the `result`, and the
`floor` the crate's tests enforce. The general rules:

- A **negative** entry counts against the tool when it gives a finding of
  medium or high confidence (for profiles: a risk of medium or high). Low
  findings are counted but allowed.
- A **positive** entry counts as found when a finding has the expected value
  and label (or reason, or category). `found` counts any confidence;
  `medium_or_high` counts only findings at medium or high. Rates are of
  entries, or of expected items where one entry holds several (`items`).
- Entries marked `known` (lookalike) or listed as known alarms (profile) are
  ones the Rust crate gets wrong on purpose or for now. A port should get them
  wrong the same way.
- Every entry is checked alone, with the tool's default settings, except where
  the schema says otherwise (the profile corpora use one fixed protected list).
- QR: an image counts as read when every payload in `expect` is read, and
  reading anything that is not in `expect` is a failure. The Rust figure is
  with no time limit; with the default 250 ms budget it was the same on an
  Apple-silicon laptop.

A port measures the same way and reports its figures beside the Rust ones. A
port that does better than the Rust crate on a tuning corpus has not shown
much; on a held-out corpus it has.

## Use it in an implementation repo

`targets.json` lists, for each implementation repo, where each corpus goes,
and where the repo is published. The Rust repos keep them in `tests/`, the
Python repos in `tests/data/` and the JavaScript repos in `test/data/`.

```sh
python3 tools/sync.py ../targa-links-rs            # copy the corpora in
python3 tools/sync.py ../targa-links-rs --check    # report drift, change nothing
```

In the implementation repo's CI, after its own checkout:

```yaml
      - uses: actions/checkout@v4
        with: { repository: targaxyz/targa-testdata, ref: v0.2.0, path: .testdata }
      - name: Corpora match targa-testdata
        run: python3 .testdata/tools/sync.py . --repo ${{ github.event.repository.name }} --check
```

Pin `ref` to a tag, and move it on purpose when the corpora change.

## Add or change a corpus

1. Put the file at `<tool>/<name>.json`. Keep the shape the tool's schema
   describes, or extend the schema in the same change.
2. Add an entry to `manifest.json`: `tool`, `file`, `schema`, `entries` (the
   key that holds the list, or `null` for a top-level array), `kind`,
   `split`, `source` (who wrote it, how, and whether they had seen the
   rules), and `languages` if the entries carry no `lang`.
3. Run `python3 tools/check.py --write` to fill in `count`, `sha256` and
   `languages`, then `python3 tools/check.py`.
4. Measure the Rust crate on it and fill in the `rust` block (for a held-out
   corpus, with the published crate, in `tools/measure`).
5. Add the destination path to `targets.json` for every implementation repo.
6. Add a line to `CHANGELOG.md` and tag a release.

A new corpus is held out only if whoever wrote it had not seen the rules, and
it stays held out only while nobody tunes on it. Changing an existing corpus
changes every implementation's figures: re-measure and say so in the
changelog.

## Personal data

These files are public. The people, numbers, addresses, user names and
businesses in them are made up for testing, and nothing in them should point
at a real person or label a real account as a scammer. Well-known names and
brands appear where the point is that scammers copy them (the look-alike
pairs, a few typo domains in `links`). If you find anything that belongs to a
real private person, open an issue and it will be replaced.

**Phone numbers** sit in ranges a regulator reserves for fiction, or in
blocks the national numbering plan has not assigned, in the format each
test is about. "Not assigned" was checked against the national plan and
against Google's libphonenumber 9.0.45 metadata, which reports every number
below as not valid (Russia excepted, see its row).

| Country | Range used | Source |
|---|---|---|
| United States, Canada | 555-0100 to 555-0199 in any area code | Reserved for fictional use by the North American Numbering Plan ([555 numbers](https://en.wikipedia.org/wiki/555_(telephone_number))) |
| North America, toll-free | 1-822-555-0100 to 0199 | 822 is held for future toll-free use and not in service ([toll-free codes](https://en.wikipedia.org/wiki/Toll-free_telephone_numbers_in_the_North_American_Numbering_Plan)); 555-01xx as above |
| United Kingdom | 07700 900000 to 900999, 020 7946 0xxx, 0116 496 0xxx | Ofcom [numbers for drama](https://www.ofcom.org.uk/phones-and-broadband/phone-numbers/numbers-for-drama) |
| Spain | mobiles 750 to 779 and 790 to 799 (+34 75x, 77x, 79x); fixed lines 929 and 970 | Not assigned to any operator under the [Plan nacional de numeración telefónica](https://digital.gob.es/telecomunicaciones-infraestructuras-digitales/servicios/numeracion/plan.html) |
| Mexico | area code 54 (+52 54x xxx xxxx) | Not assigned in the IFT numbering plan (Mexico City is 55 and 56) |
| Brazil | area codes (DDD) 20, 26, 29, 36, 40, 70 and 78 | Not assigned in the Anatel numbering plan |
| Portugal | +351 95x xxx xxx | Not assigned in the ANACOM numbering plan (mobiles are 91, 92, 93 and 96) |
| Russia | DEF code 970 (+7 970, 8 970) | Listed as not in use in the Russian numbering plan (Order No. 142 of the Ministry of Information Technologies and Communications, 17 November 2006); libphonenumber accepts every +7 9xx, so it cannot confirm this one |
| China | mobiles 154 (154 0013 xxxx); fixed lines 026, 0501, 0502 | 154 was never allocated by the MIIT numbering plan; 026, 0501 and 0502 are not area codes |
| Argentina | Buenos Aires 11 95xx xxxx | Not assigned in the ENACOM numbering plan |
| Peru | Lima 1 995 xxxx | Not assigned in the OSIPTEL numbering plan |
| Hong Kong | +852 5550 xxxx | Not assigned in the OFCA numbering plan |

QQ numbers never start with 0, so the QQ numbers in the scam profiles do.

**Emails** at real mail providers (gmail.com, yandex.ru, qq.com and so on)
keep the provider, because the contact finder reads a spoken "at" or "dot"
only next to a known provider, and use local parts that are no one's name:
`test.seller`, `mock_s`, `demouser2020`. The other mail domains, and the
websites of the businesses, people and scams in the contact and profile
corpora, are subdomains of example.com, example.net or example.org (RFC 2606
and RFC 6761), or end in `.example`, `.test` or `.invalid`. So are the scam
sites in `links/disguised.json`, except a few that keep an ending the test is
about (`.top`, `.club`, `.cc`, `.co.uk`, `.com.br`) and do not resolve.

**Domains** were checked with `dig` on 2026-12-11. Those that still resolve
are well-known platforms and companies in honest roles (a careers page, a
profile on GitHub), link shorteners and app links, the brand look-alikes in
`lookalike/lookalikes.json` and two typo domains of famous brands in
`links/disguised.json`, and short tokens in `links/innocent.json` that are
not meant as domains at all ("a.m.to", "ja.de": a sentence with a space
missing).

**The held-out set of 2026-12-11** follows its own brief: US numbers are
555-0100 to 555-0199, numbers elsewhere are zero placeholders (`+34 600 000
000`, `(11) 90000-0000`, `+86 138 0000 0000`) that were not checked against
the numbering plans above, mail and web domains are example.com, example.net
or example.org, and handles end in `_demo`. Wallet addresses are random
(with valid checksums, so the payment check reads them as real addresses);
IBANs and card numbers are the example values published in documentation,
and gift-card codes are placeholders. Brand names appear only where a scam
pretends to be them.

**User names and handles** in the scam and contact corpora carry a `demo`
token (`mikefx_signals_demo`, `verademo.codes`, `usdt_razdacha_demo_bot`),
as do the user names and profile links of the honest profiles, so none of
them names a real account.

## Licence

The data (every corpus, schema and image) is licensed under
[CC BY 4.0](LICENSE). The scripts and the measuring program in `tools/` are under the [MIT licence](LICENSE-CODE).

No third-party data is included. All corpora were written for the Targa tools;
the QR images were rendered by a generator in targa-qr-rs. The tools
themselves use third-party data that is not here and not needed to replay the
corpora: Unicode character data and `confusables.txt` (Unicode License V3) in
targa-unmask and targa-lookalike, the Public Suffix List (MPL 2.0) in
targa-lookalike, and IANA's list of top-level domains in targa-links. Their
conformance vectors (`vectors.json`,
answers recorded from one implementation for the others) stay in the
implementation repos.

Built and used by [Targa](https://targa.dev)
