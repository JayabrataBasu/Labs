//! Observation windows and counterfactual forks through the command line.
use std::path::{Path, PathBuf};
use std::process::Command;

fn scratch(name: &str) -> PathBuf {
    let d = Path::new(env!("CARGO_TARGET_TMPDIR")).join("observe").join(name);
    let _ = std::fs::remove_dir_all(&d);
    std::fs::create_dir_all(&d).unwrap();
    d
}
/// The imposed-specialist world, small.
fn world(dir: &Path) -> PathBuf {
    let text = std::fs::read_to_string(concat!(env!("CARGO_MANIFEST_DIR"), "/../../configs/positive-control.toml")).unwrap();
    let path = dir.join("w.toml");
    std::fs::write(&path, text.replace("width = 48\nheight = 48", "width = 12\nheight = 12").replace("count = 1500", "count = 94")).unwrap();
    path
}
fn lab(args: &[&str]) -> (bool, String) {
    let out = Command::new(env!("CARGO_BIN_EXE_lab")).args(args).output().unwrap();
    (out.status.success(), format!("{}{}", String::from_utf8_lossy(&out.stdout), String::from_utf8_lossy(&out.stderr)))
}
fn ok(args: &[&str]) -> String {
    let (success, text) = lab(args);
    assert!(success, "{args:?}: {text}");
    text
}
fn rows(path: &Path) -> Vec<Vec<String>> {
    std::fs::read_to_string(path).unwrap().lines().skip(1).map(|l| l.split(',').map(str::to_owned).collect()).collect()
}
fn s(p: &Path) -> &str {
    p.to_str().unwrap()
}

#[test]
fn observation_windows_are_written_and_do_not_change_the_run() {
    let dir = scratch("windows");
    let w = world(&dir);
    let plain = ok(&["run", s(&w), "--ticks", "100", "--threads", "2", "--out", s(&dir.join("a"))]);
    let watched = ok(&["run", s(&w), "--ticks", "100", "--threads", "3", "--out", s(&dir.join("b")), "--observe-window", "20", "--observe-count", "2"]);
    assert_eq!(plain, watched, "same final hash");
    let mut windows: Vec<_> = std::fs::read_dir(dir.join("b/obs")).unwrap().map(|e| e.unwrap().file_name().into_string().unwrap()).collect();
    windows.sort();
    assert_eq!(windows, ["window-0000000060-0000000080", "window-0000000080-0000000100"]);
    let first = dir.join("b/obs").join(&windows[0]);
    let flows = rows(&first.join("flows.csv"));
    assert!(flows.iter().any(|f| f[2] == "3" && f[4] != "0") && flows.iter().any(|f| f[2] == "3" && f[3] != "0"), "B is released and taken");
    let start = rows(&first.join("entities-start.csv"));
    let end = rows(&first.join("entities-end.csv"));
    let births = rows(&first.join("births.csv"));
    let deaths = rows(&first.join("deaths.csv"));
    assert_eq!(start.len() + births.len() - deaths.len(), end.len(), "population balances over the window");
    let meta: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(first.join("meta.json")).unwrap()).unwrap();
    assert_eq!((meta["width"].as_u64(), meta["height"].as_u64(), meta["start"].as_u64()), (Some(12), Some(12), Some(60)));
    let (success, text) = lab(&["run", s(&w), "--ticks", "10", "--threads", "1", "--out", s(&dir.join("c")), "--observe-window", "20", "--observe-count", "1"]);
    assert!(!success && text.contains("fit"), "{text}");
}

#[test]
fn counterfactual_forks_measure_what_members_achieve_without_partners() {
    let dir = scratch("forks");
    let w = world(&dir);
    ok(&["run", s(&w), "--ticks", "200", "--threads", "2", "--out", s(&dir.join("base"))]);
    let ckpt = dir.join("base/ckpt-200.bin");
    ok(&["dump", s(&ckpt), "--out", s(&dir.join("e.csv"))]);
    let entities = rows(&dir.join("e.csv"));
    // A B-maker (its second gene converts A -> B, resource 3).
    let maker = entities.iter().find(|e| e.last().unwrap().contains("convert:2>3")).unwrap()[0].clone();
    let sets = format!(r#"{{"sets": [{{"name": "all", "keep": null, "report": [{maker}]}}, {{"name": "solo", "keep": [{maker}], "report": [{maker}]}}]}}"#);
    std::fs::write(dir.join("sets.json"), sets).unwrap();
    let go = |out: &str, threads: &str| {
        ok(&["counterfactual", s(&ckpt), "--config", s(&w), "--sets", s(&dir.join("sets.json")), "--ticks", "300", "--threads", threads, "--out", s(&dir.join(out))]);
        std::fs::read_to_string(dir.join(out)).unwrap()
    };
    let text = go("r.json", "1");
    assert_eq!(text, go("r2.json", "4"), "forks are deterministic");
    let json: serde_json::Value = serde_json::from_str(&text).unwrap();
    let (all, solo) = (&json["results"][0], &json["results"][1]);
    assert!(all["final_population"].as_u64().unwrap() > 100);
    // Alone, a B-maker can only use C left over at the fork (in its own stocks and at its site),
    // so what its lineage makes of F stops growing; B, which it makes itself, keeps being made.
    let made = |r: &serde_json::Value, resource: usize| r["members"][0]["lineage_produced"][resource].as_u64().unwrap();
    assert!(solo["final_population"].as_u64().unwrap() <= 2);
    let sets = std::fs::read_to_string(dir.join("sets.json")).unwrap();
    assert!(sets.contains("solo"));
    ok(&["counterfactual", s(&ckpt), "--config", s(&w), "--sets", s(&dir.join("sets.json")), "--ticks", "600", "--threads", "1", "--out", s(&dir.join("long.json"))]);
    let long: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(dir.join("long.json")).unwrap()).unwrap();
    let solo_long = &long["results"][1];
    if solo_long["members"][0]["alive"] == true {
        assert!(made(solo_long, 3) > made(solo, 3), "it keeps making its own product B");
        assert!(made(solo_long, 1) <= made(solo, 1) + 30, "but gets no new C to make F: {} then {}", made(solo, 1), made(solo_long, 1));
    }
    assert_eq!(all["members"][0]["id"], solo["members"][0]["id"]);
    std::fs::write(dir.join("bad.json"), r#"{"sets": [{"name": "x", "keep": [999999999], "report": []}]}"#).unwrap();
    let (success, message) = lab(&["counterfactual", s(&ckpt), "--config", s(&w), "--sets", s(&dir.join("bad.json")), "--ticks", "1", "--threads", "1", "--out", s(&dir.join("x.json"))]);
    assert!(!success && message.contains("not alive"), "{message}");
}

#[test]
fn bonds_alive_or_ended_in_a_window_are_listed_and_watching_changes_nothing() {
    let dir = scratch("bonds");
    let w = concat!(env!("CARGO_MANIFEST_DIR"), "/../../configs/bonds.toml");
    let plain = ok(&["run", w, "--ticks", "60", "--threads", "1", "--out", s(&dir.join("a"))]);
    let watched = ok(&["run", w, "--ticks", "60", "--threads", "4", "--out", s(&dir.join("b")), "--observe-window", "20", "--observe-count", "2"]);
    assert_eq!(plain, watched, "same final hash");
    let window = |name: &str| dir.join("b/obs").join(name);
    let (first, last) = (window("window-0000000020-0000000040"), window("window-0000000040-0000000060"));
    assert!(std::fs::read_to_string(first.join("bonds.csv")).unwrap().starts_with("a,b,formed,ended\n"));
    let split = |d: &Path| rows(&d.join("bonds.csv")).into_iter().partition::<Vec<_>, _>(|r| r[3].is_empty());
    let ((alive, _), (alive_later, ended_later)) = (split(&first), split(&last));
    assert!(alive.len() > 20 && !ended_later.is_empty(), "{} alive, {} ended later", alive.len(), ended_later.len());
    // Every bond alive at the end of one window is, in the next, either still alive or listed as ended.
    for bond in &alive {
        let same = |r: &&Vec<String>| r[..3] == bond[..3];
        assert_eq!(alive_later.iter().filter(same).count() + ended_later.iter().filter(same).count(), 1, "{bond:?}");
    }
    assert!(ended_later.iter().all(|r| (40..60).contains(&r[3].parse::<u64>().unwrap())));
    // Partners are entities alive at the window's end, each in one bond.
    let living: std::collections::BTreeSet<String> = rows(&last.join("entities-end.csv")).into_iter().map(|e| e[0].clone()).collect();
    let partners: Vec<&String> = alive_later.iter().flat_map(|r| &r[..2]).collect();
    assert!(partners.iter().all(|p| living.contains(*p)));
    assert_eq!(partners.iter().collect::<std::collections::BTreeSet<_>>().len(), partners.len());
}

#[test]
fn what_partners_hand_each_other_is_listed_and_the_series_counts_the_bonded() {
    let dir = scratch("handovers");
    let w = concat!(env!("CARGO_MANIFEST_DIR"), "/../../configs/bonds.toml");
    ok(&["run", w, "--ticks", "60", "--threads", "2", "--out", s(&dir), "--series-every", "20", "--observe-window", "20", "--observe-count", "1"]);
    let d = dir.join("obs/window-0000000040-0000000060");
    assert!(std::fs::read_to_string(d.join("handovers.csv")).unwrap().starts_with("from,to,resource,amount\n"));
    let handed = rows(&d.join("handovers.csv"));
    assert!(handed.len() > 20, "{}", handed.len());
    let bonds = rows(&d.join("bonds.csv"));
    for h in &handed {
        assert!(bonds.iter().any(|b| b[..2] == h[..2] || (b[0] == h[1] && b[1] == h[0])), "{h:?}: only partners hand anything over in this world");
        assert!((h[2] == "2" || h[2] == "3") && h[3].parse::<u64>().unwrap() > 0, "{h:?}: only B and C are shared");
    }
    let series = std::fs::read_to_string(dir.join("series.csv")).unwrap();
    let column = series.lines().next().unwrap().split(',').position(|c| c == "bonded").expect("a bonded column");
    let bonded: Vec<usize> = rows(&dir.join("series.csv")).iter().map(|r| r[column].parse().unwrap()).collect();
    assert_eq!((bonded[0], bonded[3]), (0, 2 * bonds.iter().filter(|b| b[3].is_empty()).count()));
}

#[test]
fn a_fork_can_undo_a_bond_for_good() {
    let dir = scratch("unbond");
    let w = dir.join("w.toml");
    // Joint division on top of the bonds world, and bonds that form at once: a pair left to itself would bond again.
    let text = std::fs::read_to_string(concat!(env!("CARGO_MANIFEST_DIR"), "/../../configs/bonds.toml")).unwrap().replace("form_ppm = 100000", "form_ppm = 1000000");
    let division = text.split("[[rules]]").find(|r| r.contains("reproduction.division")).unwrap();
    let joint = division.replace("reproduction.division", "bond.joint_division").replace("version = 3", "version = 1").replace("stream = 11", "stream = 15");
    std::fs::write(&w, format!("{text}\n[[rules]]{joint}")).unwrap();
    ok(&["run", s(&w), "--ticks", "40", "--threads", "2", "--out", s(&dir.join("base")), "--observe-window", "1", "--observe-count", "1"]);
    let bond = rows(&dir.join("base/obs/window-0000000039-0000000040/bonds.csv")).into_iter().find(|b| b[3].is_empty()).unwrap();
    let pair = format!("[{}, {}]", bond[0], bond[1]);
    let sets = format!(r#"{{"sets": [{{"name": "kept", "keep": {pair}, "report": {pair}}}, {{"name": "undone", "keep": {pair}, "report": {pair}, "unbonded": true}}]}}"#);
    std::fs::write(dir.join("sets.json"), sets).unwrap();
    let go = |ticks: &str| -> serde_json::Value {
        let out = dir.join(ticks);
        ok(&["counterfactual", s(&dir.join("base/ckpt-40.bin")), "--config", s(&w), "--sets", s(&dir.join("sets.json")), "--ticks", ticks, "--threads", "1", "--out", s(&out)]);
        serde_json::from_str(&std::fs::read_to_string(out).unwrap()).unwrap()
    };
    let soon = go("2");
    assert!(soon["results"][0]["final_bonds"].as_u64().unwrap() > 0, "left alone, the pair keeps its bond");
    assert_eq!(soon["results"][1]["final_bonds"], 0);
    let later = go("150");
    assert_eq!(later["results"][1]["final_bonds"], 0, "nobody in the fork bonds again");
    assert!(later["results"][1]["final_population"].as_u64().unwrap() > 2, "and those no longer bonded divide alone");
}
