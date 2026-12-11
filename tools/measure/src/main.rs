//! Measures the published Targa crates on the held-out corpora and prints, as
//! JSON, the `result` block of each corpus in manifest.json.
//!
//!     cargo run --release --manifest-path tools/measure/Cargo.toml -- .
//!
//! Messages are read with `targa::scan` and `targa_wording::find_with`;
//! profiles with `targa::scan_profile` and default options (no protected
//! list), and with targa-profile 0.1.2 for the comparison. A level counts
//! "or more": `medium_or_high` is Medium or High, `high` is High only.
use serde_json::{json, Map, Value};
use std::collections::BTreeMap;
use targa::{Confidence, Kind};

fn load(path: &str) -> Vec<Value> {
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| panic!("{path}: {e}"));
    serde_json::from_str(&text).unwrap_or_else(|e| panic!("{path}: {e}"))
}
fn s(v: &Value, k: &str) -> String { v.get(k).and_then(|x| x.as_str()).unwrap_or("").to_string() }
fn pct(x: u32, n: u32) -> f64 { (1000.0 * x as f64 / n as f64).round() / 10.0 }

#[derive(Default)]
struct Count { n: u32, hits: BTreeMap<&'static str, u32> }
impl Count {
    fn add(&mut self, row: &[(&'static str, bool)]) {
        self.n += 1;
        for (k, b) in row { *self.hits.entry(k).or_default() += *b as u32; }
    }
    fn json(&self) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("entries".into(), json!(self.n));
        for (k, v) in &self.hits {
            m.insert((*k).into(), json!(v));
            m.insert(format!("{k}_pct"), json!(pct(*v, self.n)));
        }
        m
    }
}
fn groups(g: &BTreeMap<String, Count>) -> Value { Value::Object(g.iter().map(|(k, c)| (k.clone(), Value::Object(c.json()))).collect()) }

fn tally(items: &[Value], group_key: &str, row: impl Fn(&Value) -> Vec<(&'static str, bool)>) -> Map<String, Value> {
    let (mut all, mut lang, mut group) = (Count::default(), BTreeMap::<String, Count>::new(), BTreeMap::<String, Count>::new());
    for it in items {
        let r = row(it);
        all.add(&r);
        lang.entry(s(it, "lang")).or_default().add(&r);
        group.entry(s(it, group_key)).or_default().add(&r);
    }
    let mut m = all.json();
    m.insert("by_language".into(), groups(&lang));
    m.insert(format!("by_{group_key}"), groups(&group));
    m
}

fn main() {
    let root = std::env::args().nth(1).unwrap_or_else(|| ".".into());
    let rules = targa_wording::Options::new().model(false);
    let mut out = Map::new();

    for (id, file, scam, group) in [
        ("wording/scam_messages", "wording/scam_messages.json", true, "category"),
        ("wording/honest_messages", "wording/honest_messages.json", false, "context"),
    ] {
        let items = load(&format!("{root}/{file}"));
        let m = tally(&items, group, |it| {
            let text = s(it, "text");
            let only_rules = targa_wording::find_with(&text, &rules);
            let found = targa::scan(&text);
            let wording = |level: Confidence| found.iter().any(|f| f.kind == Kind::Wording && f.confidence >= level);
            let payment = |level: Confidence| found.iter().any(|f| f.label.starts_with("payment_") && f.confidence >= level);
            // A scam counts when the wording or a payment detail is found; an honest
            // message counts against the tools only for its wording (a payment detail
            // in an honest message is there: finding it is right).
            let hit = |level: Confidence| wording(level) || (scam && payment(level));
            vec![
                (if scam { "found" } else { "any_level" }, hit(Confidence::Low)),
                ("medium_or_high", hit(Confidence::Medium)),
                ("high", hit(Confidence::High)),
                ("wording_medium_or_high", wording(Confidence::Medium)),
                ("wording_high", wording(Confidence::High)),
                ("rules_only_medium_or_high", only_rules.iter().any(|f| f.confidence >= Confidence::Medium)),
                ("payment_medium_or_high", payment(Confidence::Medium)),
            ]
        });
        out.insert(id.into(), Value::Object(m));
    }

    for (id, file, scam) in [
        ("profile/scam_profiles_3", "profile/scam_profiles_3.json", true),
        ("profile/innocent_profiles_3", "profile/innocent_profiles_3.json", false),
    ] {
        let items = load(&format!("{root}/{file}"));
        let m = tally(&items, "category", |it| {
            let profile: targa::profile::Profile = serde_json::from_value(it.clone()).unwrap();
            let report = targa::scan_profile(&profile, &targa::ScanOptions::default());
            let old: old_profile::Profile = serde_json::from_value(it.clone()).unwrap();
            let old = old_profile::scan_profile(&old, &old_profile::ProfileOptions::default()).risk;
            use targa::profile::Risk;
            let category = s(it, "category");
            let mut row = vec![
                ("risk_low", report.risk == Risk::Low),
                ("risk_medium", report.risk == Risk::Medium),
                ("risk_high", report.risk == Risk::High),
                ("risk_medium_or_high", report.risk >= Risk::Medium),
                ("old_0_1_2_risk_medium_or_high", old >= old_profile::Risk::Medium),
                ("old_0_1_2_risk_high", old >= old_profile::Risk::High),
            ];
            // A scam profile's category is found when a wording finding names it.
            if scam {
                row.push(("found", report.findings.iter().any(|f| f.kind == Kind::Wording && f.label == category)));
            }
            row
        });
        out.insert(id.into(), Value::Object(m));
    }
    println!("{}", serde_json::to_string_pretty(&Value::Object(out)).unwrap());
}
