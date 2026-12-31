//! Partnerships (DR-027): who may bond, what partners do for each other, and how bonds end.
use lab_core::config::{initial_state, parse};
use lab_core::{check_conservation, decode, encode, state_hash, Engine, State};

fn gene(kind: &str, fields: &str, level: u16) -> String {
    format!("{{ kind = \"{kind}\", {fields}, level = {level}, sense = \"always\", threshold = 0 }}")
}
fn bind(tag: &str) -> String {
    gene("bind", &format!("resource = \"{tag}\""), 1)
}
type Rules<'a> = &'a [(&'static str, u32, String)];
/// Resources E, A. `founders` are (count, stock, genes). Rule `i` has stream `i + 1`.
fn world(seed: u64, size: (u32, u32), founders: &[(u64, [u64; 2], String)], rules: Rules) -> String {
    let founders: Vec<String> = founders.iter().map(|(n, s, g)| format!("{{ count = {n}, stock = {s:?}, genome = [{g}] }}")).collect();
    let mut text = format!(
        "schema_version = 2\nseed = {seed}\n[world]\nwidth = {}\nheight = {}\nwrap = {}\nresources = [\"E\", \"A\"]\n[init]\nsite_stock = [0, 0]\npatches = []\nfounders = [{}]\n",
        size.0, size.1, size.0 >= 3 && size.1 >= 3, founders.join(", ")
    );
    for (i, (id, version, params)) in rules.iter().enumerate() {
        text += &format!("[[rules]]\nid = \"{id}\"\nversion = {version}\nstream = {}\nparams = {{ {params} }}\n", i + 1);
    }
    text
}
struct P {
    matching: &'static str,
    form: u32,
    end: u32,
    resources: &'static str,
    share: u32,
    comove: bool,
    upkeep: (&'static str, u64, &'static str),
}
/// Bonds at once, never breaks, shares nothing, costs nothing.
const PLAIN: P = P { matching: "tag", form: 1_000_000, end: 0, resources: "\"E\", \"A\"", share: 0, comove: false, upkeep: ("E", 0, "sink") };
fn pair(p: P) -> (&'static str, u32, String) {
    let (r, n, to) = p.upkeep;
    ("bond.pair", 1, format!(
        "match = \"{}\", form_ppm = {}, break_ppm = {}, resources = [{}], share_ppm = {}, comove = {}, upkeep = {{ resource = \"{r}\", amount = {n}, to = \"{to}\" }}",
        p.matching, p.form, p.end, p.resources, p.share, p.comove
    ))
}
fn run(text: &str, ticks: u32, threads: usize) -> State {
    let (cfg, _) = parse(text).unwrap_or_else(|e| panic!("{e}\n{text}"));
    let engine = Engine::new(lab_rules::build(&cfg).unwrap(), cfg.seed, threads).unwrap();
    let mut s = initial_state(&cfg).unwrap();
    for _ in 0..ticks {
        engine.step(&mut s).unwrap();
        well_formed(&s);
    }
    s
}
/// Every bond is mutual and between living, free entities without guests; matter is conserved.
fn well_formed(s: &State) {
    check_conservation(s).unwrap();
    for (&id, bond) in &s.bonds {
        assert_eq!(s.bonds[&bond.partner].partner, id);
        assert!(s.entities[s.index_of(id).expect("partners are alive")].parent.is_none());
        assert!(s.entities.iter().all(|e| e.parent != Some(id)));
    }
}
fn one_site(founders: &[(u64, [u64; 2], String)], p: P, ticks: u32) -> State {
    run(&world(3, (1, 1), founders, &[pair(p)]), ticks, 1)
}

#[test]
fn bonding_needs_a_shared_tag_unless_the_match_is_any() {
    let n = |a: String, b: String, matching| one_site(&[(1, [0, 0], a), (1, [0, 0], b)], P { matching, ..PLAIN }, 1).bonds.len();
    let both = format!("{}, {}", bind("E"), bind("A"));
    assert_eq!(n(bind("A"), bind("A"), "tag"), 2);
    assert_eq!(n(bind("A"), both, "tag"), 2, "one tag in common is enough");
    assert_eq!(n(bind("A"), bind("E"), "tag"), 0);
    assert_eq!(n(bind("A"), String::new(), "tag"), 0);
    assert_eq!(n(bind("A"), bind("E"), "any"), 2);
    assert_eq!(n(String::new(), String::new(), "any"), 2, "the null ignores genes altogether");
    // Entities on different sites never bond.
    let s = run(&world(1, (40, 40), &[(200, [0, 0], bind("A"))], &[pair(PLAIN)]), 1, 1);
    assert!(s.bonds.len() > 4);
    for (&id, b) in &s.bonds {
        assert_eq!(s.entities[s.index_of(id).unwrap()].site, s.entities[s.index_of(b.partner).unwrap()].site);
    }
}

#[test]
fn complement_bonds_lock_to_key_and_never_like_to_like() {
    let n = |a: String, b: String| one_site(&[(1, [0, 0], a), (1, [0, 0], b)], P { matching: "complement", ..PLAIN }, 1).bonds.len();
    let both = || format!("{}, {}", bind("E"), bind("A"));
    assert_eq!(n(bind("E"), bind("A")), 2);
    assert_eq!(n(bind("A"), bind("E")), 2);
    for (a, b, why) in [
        (bind("A"), bind("A"), "the same type"),
        (bind("A"), String::new(), "one has no bind gene"),
        (String::new(), String::new(), "neither has a bind gene"),
        (bind("A"), both(), "one tag in common rules it out"),
        (both(), both(), "so carrying every tag fits nobody, its own type least of all"),
    ] {
        assert_eq!(n(a, b), 0, "{why}");
    }
    // In a crowd of two types every bond joins one of each.
    let s = one_site(&[(5, [0, 0], bind("E")), (3, [0, 0], bind("A"))], P { matching: "complement", ..PLAIN }, 1);
    assert_eq!(s.bonds.len(), 6, "all three of the rarer type find a partner");
    assert!(s.bonds.iter().all(|(&id, b)| (id < 5) != (b.partner < 5)), "{:?}", s.bonds);
}

#[test]
fn everyone_has_at_most_one_partner_and_keeps_it() {
    let crowd = [(7, [0, 0], bind("A"))];
    let first = one_site(&crowd, PLAIN, 1);
    assert_eq!(first.bonds.len(), 6, "seven entities make three pairs at once");
    assert_eq!(one_site(&crowd, PLAIN, 20).bonds, first.bonds);
}

#[test]
fn a_proposed_pair_bonds_with_the_stated_probability_under_either_match() {
    for matching in ["tag", "any"] {
        let bonded = (0..2000).filter(|&seed| !run(&world(seed, (1, 1), &[(2, [0, 0], bind("A"))], &[pair(P { matching, form: 250_000, ..PLAIN })]), 1, 1).bonds.is_empty()).count();
        assert!((430..=570).contains(&bonded), "{matching}: {bonded} of 2000, expected about 500 (sd 19)");
    }
}

#[test]
fn partners_lose_the_stated_fraction_of_their_difference() {
    let founders = [(1, [100, 7], bind("A")), (1, [0, 0], bind("A"))];
    // Bonds in tick 1, shares from tick 2 on. share_ppm of the difference is removed, rounded down.
    let after = |share, resources, ticks| one_site(&founders, P { share, resources, ..PLAIN }, ticks).ent_stock;
    assert_eq!(after(500_000, "\"E\", \"A\"", 1), [100, 7, 0, 0]);
    assert_eq!(after(500_000, "\"E\", \"A\"", 2), [75, 6, 25, 1]);
    assert_eq!(after(1_000_000, "\"E\", \"A\"", 2), [50, 4, 50, 3], "an odd unit stays where it was");
    assert_eq!(after(1_000_000, "\"E\"", 2), [50, 7, 50, 0], "unlisted resources stay put");
    assert_eq!(after(0, "\"E\", \"A\"", 9), [100, 7, 0, 0]);
    let mirrored = [(1, [0, 0], bind("A")), (1, [100, 7], bind("A"))];
    assert_eq!(one_site(&mirrored, P { share: 500_000, ..PLAIN }, 2).ent_stock, [25, 1, 75, 6], "richer gives, whoever is older");
}

#[test]
fn sharing_does_not_overflow_on_huge_stocks() {
    let huge = i64::MAX as u64;
    let s = one_site(&[(1, [huge, 0], bind("A")), (1, [0, 0], bind("A"))], P { share: 1_000_000, ..PLAIN }, 2);
    assert_eq!([s.ent_stock[0], s.ent_stock[2]], [huge - huge / 2, huge / 2]);
}

#[test]
fn only_partners_pay_upkeep_and_only_what_they_have() {
    // Entities 0 and 1 bond; entity 2 has no matching tag.
    let founders = [(1, [10, 0], bind("A")), (1, [3, 0], bind("A")), (1, [10, 0], bind("E"))];
    for (to, site, sunk) in [("site", 7, 0), ("sink", 0, 7)] {
        let s = one_site(&founders, P { upkeep: ("E", 4, to), ..PLAIN }, 2);
        assert_eq!([s.ent_stock[0], s.ent_stock[2], s.ent_stock[4]], [6, 0, 10]);
        assert_eq!((s.site_stock[0], s.ledger.dissipated[0]), (site, sunk));
    }
}

#[test]
fn bonds_break_with_the_stated_probability_and_partners_may_bond_again_later() {
    let two = [(2, [0, 0], bind("A"))];
    let ends = |end, ticks| one_site(&two, P { end, ..PLAIN }, ticks).bonds.len();
    assert_eq!((ends(1_000_000, 1), ends(1_000_000, 2), ends(1_000_000, 3)), (2, 0, 2), "forms, breaks, forms again");
    let broken = (0..2000).filter(|&seed| run(&world(seed, (1, 1), &two, &[pair(P { end: 250_000, ..PLAIN })]), 2, 1).bonds.is_empty()).count();
    assert!((430..=570).contains(&broken), "{broken} of 2000, expected about 500 (sd 19)");
}

#[test]
fn a_bond_holds_or_breaks_for_both_partners_alike() {
    let (mut held, mut broke) = (0, 0);
    for seed in 0..60 {
        let s = run(&world(seed, (1, 1), &[(2, [10, 0], bind("A"))], &[pair(P { end: 500_000, upkeep: ("E", 4, "sink"), ..PLAIN })]), 2, 1);
        let paid = if s.bonds.is_empty() { 10 } else { 6 };
        assert_eq!([s.ent_stock[0], s.ent_stock[2]], [paid, paid], "seed {seed}: both pay while the bond holds, neither when it breaks");
        *(if s.bonds.is_empty() { &mut broke } else { &mut held }) += 1;
    }
    assert!(held > 10 && broke > 10);
}

#[test]
fn who_pairs_with_whom_is_random_and_not_a_matter_of_age() {
    let mut left_out = [0; 3];
    for seed in 0..900 {
        let s = run(&world(seed, (1, 1), &[(3, [0, 0], bind("A"))], &[pair(PLAIN)]), 1, 1);
        left_out[(0..3).find(|id| !s.bonds.contains_key(id)).unwrap() as usize] += 1;
    }
    assert!(left_out.iter().all(|n| (240..=360).contains(n)), "{left_out:?}, expected about 300 each (sd 14)");
}

#[test]
fn partners_move_together_only_if_comove() {
    let walk = ("move.random", 1, "probability_ppm = 300000".to_string());
    for (comove, mover) in [(true, walk.clone()), (false, walk), (true, ("mix.relocate", 1, "probability_ppm = 300000".to_string()))] {
        let text = world(5, (12, 12), &[(150, [0, 0], bind("A"))], &[pair(P { form: 100_000, ..PLAIN }), mover, pair(P { form: 0, comove, ..PLAIN })]);
        let (s, start) = (run(&text, 30, 3), run(&text, 0, 1));
        let apart = (0..s.entities.len()).filter(|&i| s.partner_of(i).is_some_and(|p| s.entities[p].site != s.entities[i].site)).count();
        assert!(s.bonds.len() > 50, "{}", s.bonds.len());
        assert!(s.bonds.keys().any(|&id| s.entities[id as usize].site != start.entities[id as usize].site), "pairs do move");
        assert_eq!(apart == 0, comove, "{apart} partners are apart");
    }
}

#[test]
fn partners_apart_share_if_they_are_being_reunited_and_not_otherwise() {
    let rules = |comove| [pair(PLAIN), ("mix.relocate", 1, "probability_ppm = 1000000".to_string()), pair(P { form: 0, share: 1_000_000, comove, ..PLAIN })];
    let (mut reunited, mut apart) = (0, 0);
    for seed in 0..60 {
        let text = |comove| world(seed, (2, 1), &[(1, [40, 0], bind("A")), (1, [0, 0], bind("A"))], &rules(comove));
        let (with, without) = (run(&text(true), 1, 1), run(&text(false), 1, 1));
        if without.bonds.is_empty() {
            continue; // they started on different sites
        }
        assert_eq!([with.ent_stock[0], with.ent_stock[2]], [20, 20], "seed {seed}");
        let together = without.entities[0].site == without.entities[1].site;
        assert_eq!([without.ent_stock[0], without.ent_stock[2]], if together { [20, 20] } else { [40, 0] }, "seed {seed}");
        reunited += u32::from(!together);
        apart += u32::from(with.entities[0].site != with.entities[1].site);
    }
    assert!(reunited > 5 && apart == 0, "{reunited} {apart}");
}

#[test]
fn a_dead_partner_frees_the_other_which_gets_nothing() {
    let starve = ("death.starvation", 1, "resource = \"E\", recycle = true".to_string());
    let founders = [(1, [0, 6], bind("A")), (1, [9, 0], bind("A"))];
    assert_eq!(one_site(&founders, PLAIN, 1).bonds.len(), 2, "control: without the death they are partners");
    let s = run(&world(3, (1, 1), &founders, &[pair(PLAIN), starve]), 1, 1);
    assert_eq!((s.entities.len(), s.bonds.len()), (1, 0));
    assert_eq!((s.site_stock[1], s.ent_stock[1]), (6, 0), "the remains go to the site, not to the partner");
}

#[test]
fn bonding_and_containment_exclude_each_other() {
    let contain = ("containment.bind", 1, "probability_ppm = 500000, max_guests = 2".to_string());
    let partition = ("containment.partition", 1, "probability_ppm = 1000000, mode = \"random\", max_guests = 3".to_string());
    let divide = ("reproduction.random", 1, "probability_ppm = 50000, site_capacity = 6, mutation = { point_ppm = 0, point_magnitude = 0, retarget_ppm = 0, duplicate_ppm = 0, delete_ppm = 0, max_genes = 16, kinds = [\"uptake\"] }".to_string());
    for rules in [[pair(P { form: 300_000, end: 50_000, ..PLAIN }), contain.clone(), divide.clone(), partition.clone()], [contain, pair(P { form: 300_000, end: 50_000, ..PLAIN }), divide, partition]] {
        let s = run(&world(3, (6, 6), &[(150, [9, 9], bind("A"))], &rules), 40, 2); // `run` checks exclusion every tick
        assert!(s.bonds.len() > 10 && s.entities.iter().filter(|e| e.parent.is_some()).count() > 10);
    }
}

#[test]
fn a_daughter_who_bonds_at_birth_is_not_given_guests() {
    // bond.pair between division and partition: a newborn may have a partner by the time guests are handed on.
    let rules = |mode: &str| [
        ("containment.bind", 1, "probability_ppm = 500000, max_guests = 2".to_string()),
        ("reproduction.random", 1, "probability_ppm = 200000, site_capacity = 8, mutation = { point_ppm = 0, point_magnitude = 0, retarget_ppm = 0, duplicate_ppm = 0, delete_ppm = 0, max_genes = 16, kinds = [\"uptake\"] }".to_string()),
        pair(P { end: 50_000, ..PLAIN }),
        ("containment.partition", 1, format!("probability_ppm = 1000000, mode = \"{mode}\", max_guests = 3")),
        ("death.random", 1, "probability_ppm = 100000, recycle = true".to_string()),
    ];
    for mode in ["lineage", "random"] {
        let s = run(&world(3, (6, 6), &[(150, [9, 9], bind("A"))], &rules(mode)), 40, 2);
        assert!(s.bonds.len() > 10 && s.births > 50, "{mode}: {} {}", s.bonds.len(), s.births);
    }
}

/// A busy ecology without containment; `extra` goes at position `at` with a stream nobody else uses.
fn ecology(seed: u64, at: usize, extra: Option<(&'static str, u32, String)>) -> String {
    let genes = [bind("A"), gene("uptake", "resource = \"A\"", 20), gene("convert", "from = \"A\", to = \"E\"", 20)].join(", ");
    let rules = [
        ("influx.constant", 1, "resource = \"A\", amount = 12, every = 1".to_string()),
        ("metabolism.genes", 3, "energy = \"E\", base_cost = 1, gene_cost = 1, yield_num = 3, yield_den = 4, reactions = [{ from = \"A\", to = \"E\", leak_ppm = 100000 }], release_to = \"site\", guests_trade_with = \"site\"".to_string()),
        ("death.starvation", 1, "resource = \"E\", recycle = true".to_string()),
        ("death.random", 1, "probability_ppm = 20000, recycle = true".to_string()),
        ("reproduction.division", 3, "requires = [{ resource = \"E\", threshold = 40, consume = 20 }], site_capacity = 4, mutation = { point_ppm = 30000, point_magnitude = 4, retarget_ppm = 20000, duplicate_ppm = 10000, delete_ppm = 10000, max_genes = 12, kinds = [\"uptake\", \"convert\", \"secrete\", \"bind\"] }".to_string()),
        ("move.random", 1, "probability_ppm = 100000".to_string()),
    ];
    let mut text = world(seed, (40, 40), &[(1500, [30, 0], genes)], &rules);
    if let Some((id, version, params)) = extra {
        let rule = format!("[[rules]]\nid = \"{id}\"\nversion = {version}\nstream = 77\nparams = {{ {params} }}\n");
        let positions: Vec<usize> = text.match_indices("[[rules]]").map(|(i, _)| i).chain([text.len()]).collect();
        text.insert_str(positions[at], &rule);
    }
    text
}

#[test]
fn bonds_that_do_nothing_leave_every_other_rule_undisturbed() {
    for at in 0..=6 {
        let alone = run(&ecology(9, at, None), 60, 2);
        let mut with = run(&ecology(9, at, Some(pair(P { form: 200_000, end: 10_000, ..PLAIN }))), 60, 2);
        assert!(with.bonds.len() > 200, "{}", with.bonds.len());
        with.bonds.clear();
        assert!(with == alone, "position {at}: the trajectory differs although bonds share nothing");
    }
}

#[test]
fn bond_worlds_replay_resume_and_conserve() {
    let active = P { form: 100_000, end: 10_000, share: 300_000, comove: true, upkeep: ("E", 1, "site"), ..PLAIN };
    let text = ecology(4, 6, Some(pair(active)));
    let (cfg, hash) = parse(&text).unwrap();
    let a = run(&text, 120, 1); // conservation is checked every tick
    assert!(a.bonds.len() > 200 && a.births > 100 && a.deaths > 100, "{} {} {}", a.bonds.len(), a.births, a.deaths);
    // Entities turn over fast here (median age about 12), so the checkpoint is late enough for living bonds to span it.
    assert!(a.bonds.values().filter(|b| b.since < 110).count() > 50, "bonds span the checkpoint");
    for threads in [4, 7] {
        assert_eq!(state_hash(&a, &hash), state_hash(&run(&text, 120, threads), &hash));
    }
    let (mut resumed, _) = decode(&encode(&run(&text, 110, 2), &hash)).unwrap();
    let engine = Engine::new(lab_rules::build(&cfg).unwrap(), cfg.seed, 3).unwrap();
    for _ in 0..10 {
        engine.step(&mut resumed).unwrap();
    }
    assert_eq!(state_hash(&resumed, &hash), state_hash(&a, &hash));
}

const STILL: &str = "mutation = { point_ppm = 0, point_magnitude = 0, retarget_ppm = 0, duplicate_ppm = 0, delete_ppm = 0, max_genes = 16, kinds = [\"uptake\"] }";
/// Divides at 20 E, spending 4.
fn divides(id: &'static str, capacity: u32) -> (&'static str, u32, String) {
    let version = if id == "reproduction.division" { 3 } else { 1 };
    (id, version, format!("requires = [{{ resource = \"E\", threshold = 20, consume = 4 }}], site_capacity = {capacity}, {STILL}"))
}
/// Two entities with the given stocks of E on one site, partners from tick 1, run for two ticks.
fn two(stocks: [u64; 2], tags: [&str; 2], rules: Rules) -> State {
    let founders = [(1, [stocks[0], 0], bind(tags[0])), (1, [stocks[1], 0], bind(tags[1]))];
    run(&world(3, (1, 1), &founders, rules), 2, 1)
}
fn family(s: &State) -> Vec<(u64, Option<u64>, Option<u64>, u64)> {
    s.entities.iter().enumerate().map(|(i, e)| (e.id, e.mother, s.bonds.get(&e.id).map(|b| b.partner), s.ent_stock[i * 2])).collect()
}

#[test]
fn partners_divide_together_and_their_daughters_are_partners() {
    let joint = [divides("bond.joint_division", 4), pair(PLAIN)];
    // (20 - 4) / 2 and (30 - 4) / 2 each.
    assert_eq!(family(&two([20, 30], ["A", "A"], &joint)), [(0, None, Some(1), 8), (1, None, Some(0), 13), (2, Some(0), Some(3), 8), (3, Some(1), Some(2), 13)]);
    assert_eq!(two([20, 30], ["A", "A"], &joint).ledger.dissipated[0], 8, "each partner pays its own way");
}

#[test]
fn a_pair_divides_only_when_both_are_ready_and_there_is_room_for_two() {
    let born = |stocks, capacity| two(stocks, ["A", "A"], &[divides("bond.joint_division", capacity), pair(PLAIN)]);
    for (stocks, capacity) in [([20, 19], 4), ([19, 20], 4), ([20, 20], 3), ([20, 20], 0)] {
        let s = born(stocks, capacity);
        assert_eq!((s.births, s.ledger.dissipated[0]), (0, 0), "{stocks:?} capacity {capacity}: nobody divides and nothing is spent");
    }
    assert_eq!(born([20, 20], 4).births, 2);
}

#[test]
fn joint_division_is_only_for_partners_and_then_the_only_way_for_them() {
    for rule in [divides("reproduction.division", 9), ("reproduction.random", 1, format!("probability_ppm = 1000000, site_capacity = 9, {STILL}"))] {
        let orders = [[divides("bond.joint_division", 9), rule.clone(), pair(PLAIN)], [rule.clone(), divides("bond.joint_division", 9), pair(PLAIN)]];
        for rules in orders {
            // Tick 1, before any bond: both divide alone. Tick 2: everyone is bonded, nobody has 20 E.
            let s = two([20, 20], ["A", "A"], &rules);
            assert_eq!((s.births, s.entities.iter().filter(|e| e.born == 1).count()), (2, 0), "{}: partners who are not ready do not divide alone", rule.0);
            // Where nobody bonds, the other rule goes on as if joint division did not exist.
            let unbonded = rules.clone().map(|r| if r.0 == "bond.pair" { pair(P { form: 0, ..PLAIN }) } else { r });
            let s = two([90, 90], ["A", "A"], &unbonded);
            assert_eq!((s.births, &s), (6, &two([90, 90], ["A", "A"], std::slice::from_ref(&rule))));
            // Ready partners divide once each, not once per rule.
            let s = two([200, 200], ["A", "A"], &rules);
            assert_eq!(s.entities.iter().filter(|e| e.born == 1).count(), 4, "{}: 2 founders and 2 offspring, one daughter each", rule.0);
        }
        // Control: without the joint rule partners divide alone, as they always did.
        let s = two([200, 60], ["A", "A"], &[rule, pair(PLAIN)]);
        assert!(s.entities.iter().filter(|e| e.born == 1).count() >= 2);
    }
}

#[test]
fn partners_on_different_sites_do_not_divide() {
    let rules = [divides("bond.joint_division", 4), pair(PLAIN), ("mix.relocate", 1, "probability_ppm = 1000000".to_string())];
    let (mut apart, mut together) = (0, 0);
    for seed in 0..80 {
        let text = world(seed, (2, 1), &[(2, [40, 0], bind("A"))], &rules);
        let before = run(&text, 1, 1);
        if before.bonds.is_empty() {
            continue;
        }
        let same = before.entities[0].site == before.entities[1].site;
        assert_eq!(run(&text, 2, 2).births, if same { 2 } else { 0 }, "seed {seed}");
        *(if same { &mut together } else { &mut apart }) += 1;
    }
    assert!(apart > 5 && together > 5, "{apart} {together}");
}

#[test]
fn older_pairs_come_first_when_room_is_short() {
    // Two pairs, places for two offspring, or for three, which is still one pair.
    for capacity in [6, 7] {
        let s = run(&world(3, (1, 1), &[(4, [40, 0], bind("A"))], &[divides("bond.joint_division", capacity), pair(PLAIN)]), 2, 1);
        let mothers: Vec<u64> = s.entities.iter().filter_map(|e| e.mother).collect();
        assert_eq!(mothers, [0, s.bonds[&0].partner], "capacity {capacity}: the pair with the oldest member");
    }
}

#[test]
fn joint_daughters_mutate_like_any_other() {
    let rule = ("bond.joint_division", 1, "requires = [{ resource = \"E\", threshold = 20, consume = 4 }], site_capacity = 4, mutation = { point_ppm = 0, point_magnitude = 0, retarget_ppm = 0, duplicate_ppm = 0, delete_ppm = 1000000, max_genes = 16, kinds = [\"uptake\"] }".to_string());
    let s = two([20, 20], ["A", "A"], &[rule, pair(PLAIN)]);
    assert_eq!(s.genomes.iter().map(Vec::len).collect::<Vec<_>>(), [1, 1, 0, 0]);
    assert_eq!(s.bonds[&2].partner, 3, "daughters are partners whatever genes they got");
}

#[test]
fn joint_division_needs_a_bond_rule_and_valid_settings() {
    let build = |rules: Rules| lab_rules::build(&parse(&world(1, (1, 1), &[], rules)).unwrap().0).map(|_| ()).map_err(|e| e.to_string());
    build(&[divides("bond.joint_division", 4), pair(PLAIN)]).unwrap();
    assert!(build(&[divides("bond.joint_division", 4)]).unwrap_err().contains("bond.pair"), "without bonds it would silently do nothing");
    assert!(build(&[divides("bond.joint_division", 4), divides("bond.joint_division", 4), pair(PLAIN)]).unwrap_err().contains("once"));
    let (id, version, good) = divides("bond.joint_division", 4);
    for (from, to, message) in [("threshold = 20", "threshold = 0", "threshold"), ("consume = 4", "consume = 21", "consume"), ("\"E\"", "\"Z\"", "unknown resource"), ("site_capacity = 4, ", "", "site_capacity")] {
        let text = good.replacen(from, to, 1);
        assert_ne!(text, good);
        let e = build(&[(id, version, text), pair(PLAIN)]).unwrap_err();
        assert!(e.contains(message), "{e}");
    }
}

#[test]
fn joint_worlds_replay_resume_and_conserve() {
    let joint = ("bond.joint_division", 1, "requires = [{ resource = \"E\", threshold = 40, consume = 20 }], site_capacity = 6, mutation = { point_ppm = 30000, point_magnitude = 4, retarget_ppm = 20000, duplicate_ppm = 10000, delete_ppm = 10000, max_genes = 12, kinds = [\"uptake\", \"convert\", \"secrete\", \"bind\"] }".to_string());
    let base = ecology(4, 6, Some(pair(P { form: 100_000, end: 10_000, share: 300_000, comove: true, upkeep: ("E", 1, "site"), ..PLAIN })));
    let text = base + &format!("[[rules]]\nid = \"{}\"\nversion = 1\nstream = 78\nparams = {{ {} }}\n", joint.0, joint.2);
    let (cfg, hash) = parse(&text).unwrap();
    let a = run(&text, 120, 1); // conservation and the form of every bond are checked every tick
    let twins = a.bonds.iter().filter(|(&id, b)| id < b.partner && [id, b.partner].iter().all(|&x| a.entities[a.index_of(x).unwrap()].born == b.since && b.since > 0)).count();
    assert!(twins > 20, "{twins} living pairs were born as pairs");
    for threads in [4, 7] {
        assert_eq!(state_hash(&a, &hash), state_hash(&run(&text, 120, threads), &hash));
    }
    let (mut resumed, _) = decode(&encode(&run(&text, 70, 2), &hash)).unwrap();
    let engine = Engine::new(lab_rules::build(&cfg).unwrap(), cfg.seed, 3).unwrap();
    for _ in 0..50 {
        engine.step(&mut resumed).unwrap();
    }
    assert_eq!(state_hash(&resumed, &hash), state_hash(&a, &hash));
}

#[test]
fn settings_are_explicit_and_checked() {
    let build = |params: &str| {
        let (cfg, _) = parse(&world(1, (1, 1), &[], &[("bond.pair", 1, params.to_string())])).unwrap();
        lab_rules::build(&cfg).map(|_| ()).map_err(|e| e.to_string())
    };
    let good = pair(PLAIN).2;
    build(&good).unwrap();
    for (from, to, message) in [
        ("match = \"tag\", ", "", "match"),
        ("\"tag\"", "\"kin\"", "match"),
        ("form_ppm = 1000000", "form_ppm = 1000001", "form_ppm"),
        ("share_ppm = 0", "share_ppm = 1000001", "share_ppm"),
        (", comove = false", "", "comove"),
        ("\"E\", \"A\"", "\"E\", \"E\"", "twice"),
        ("\"E\", \"A\"", "\"E\", \"Z\"", "unknown resource"),
        ("to = \"sink\"", "to = \"moon\"", "upkeep.to"),
        (", upkeep = { resource = \"E\", amount = 0, to = \"sink\" }", "", "upkeep"),
    ] {
        let text = good.replacen(from, to, 1);
        assert_ne!(text, good, "{from}");
        let e = build(&text).unwrap_err();
        assert!(e.contains(message), "{text}: {e}");
    }
}
