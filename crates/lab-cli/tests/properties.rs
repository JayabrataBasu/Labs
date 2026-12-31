//! Property tests for the core invariants: thread-count invariance, exact conservation,
//! RNG stream isolation, and checkpoint/resume equivalence, over randomly generated worlds.
use lab_core::config::{initial_state, parse, Config};
use lab_core::{check_conservation, decode, encode, state_hash, Delta, Engine, Observation, Rule, SiteIndex, State};
use lab_rng::RuleRng;
use proptest::prelude::*;
use std::ops::Range;

#[derive(Clone, Debug)]
struct World {
    text: String,
    ticks: u32,
    /// Position at which the isolation test inserts its extra rule.
    insert_at: usize,
    midpoint: u32,
}

fn rule_text(kind: usize, stream: usize, resource: usize, a: u64, b: u64, k: usize) -> String {
    let r = format!("R{resource}");
    let (id, params) = match kind {
        0 => ("influx.constant", format!("resource = \"{r}\", amount = {}, every = {}", a % 6, 1 + b % 3)),
        1 => ("diffusion.integer", format!("resource = \"{r}\", divisor = {}", 5 + a % 8)),
        2 => ("uptake.fixed", format!("resource = \"{r}\", amount = {}", a % 6)),
        3 => ("maintenance.fixed", format!("resource = \"{r}\", amount = {}", a % 4)),
        4 => ("move.random", format!("probability_ppm = {}", a % 1_000_001)),
        5 => (
            "metabolism.genes",
            format!(
                "energy = \"{r}\", base_cost = {}, gene_cost = {}, yield_num = {}, yield_den = 4, reactions = [{}], release_to = \"{}\", guests_trade_with = \"{}\"",
                a % 3,
                b % 2,
                a % 5,
                if k > 1 { format!("{{ from = \"R0\", to = \"R1\", leak_ppm = {} }}", b % 1_000_001) } else { String::new() },
                if b.is_multiple_of(5) { "sink" } else { "site" },
                if a.is_multiple_of(3) { "site" } else { "host" }
            ),
        ),
        6 => (
            "reproduction.division",
            format!(
                "requires = [{{ resource = \"{r}\", threshold = {}, consume = {} }}], site_capacity = {}, mutation = {{ point_ppm = {}, point_magnitude = 3, retarget_ppm = {}, duplicate_ppm = {}, delete_ppm = {}, max_genes = 12, kinds = [\"uptake\", \"convert\", \"secrete\", \"bind\"] }}",
                1 + a % 12, b % (2 + a % 12), 1 + b % 6, a % 400_000, b % 300_000, a % 200_000, b % 200_000
            ),
        ),
        7 => ("death.starvation", format!("resource = \"{r}\", recycle = {}", !a.is_multiple_of(3))),
        8 => ("mix.relocate", format!("probability_ppm = {}", a % 1_000_001)),
        9 => ("decay.fraction", format!("resource = \"{r}\", divisor = {}", 1 + a % 9)),
        10 => ("containment.bind", format!("probability_ppm = {}, max_guests = {}", a % 1_000_001, b % 5)),
        11 => ("containment.share", format!("resources = [\"{r}\"], divisor = {}", 1 + a % 5)),
        12 => ("containment.release", format!("probability_ppm = {}", a % 300_000)),
        13 => (
            "bond.pair",
            format!(
                "match = \"{}\", form_ppm = {}, break_ppm = {}, resources = [\"{r}\"], share_ppm = {}, comove = {}, upkeep = {{ resource = \"R0\", amount = {}, to = \"{}\" }}",
                ["tag", "any", "complement"][(a % 3) as usize], a % 1_000_001, b % 300_000, b % 1_000_001, b.is_multiple_of(2), a % 3, if a.is_multiple_of(5) { "site" } else { "sink" }
            ),
        ),
        14 => (
            "containment.partition",
            format!("probability_ppm = {}, mode = \"{}\", max_guests = {}", a % 1_000_001, if b.is_multiple_of(2) { "random" } else { "lineage" }, b % 5),
        ),
        _ => (
            "bond.joint_division",
            format!(
                "requires = [{{ resource = \"{r}\", threshold = {}, consume = {} }}], site_capacity = {}, mutation = {{ point_ppm = {}, point_magnitude = 3, retarget_ppm = {}, duplicate_ppm = {}, delete_ppm = {}, max_genes = 12, kinds = [\"uptake\", \"convert\", \"secrete\", \"bind\"] }}",
                1 + a % 6, b % (2 + a % 6), 2 + b % 7, a % 400_000, b % 300_000, a % 200_000, b % 200_000
            ),
        ),
    };
    let version = match id {
        "metabolism.genes" => 3,
        "reproduction.division" => 3,
        _ => 1,
    };
    format!("[[rules]]\nid = \"{id}\"\nversion = {version}\nstream = {stream}\nparams = {{ {params} }}\n")
}

fn world() -> impl Strategy<Value = World> {
    let kinds = proptest::sample::subsequence((0usize..16).collect::<Vec<_>>(), 1..=16).prop_shuffle();
    (
        (3u32..=40, 3u32..=40, any::<bool>(), 1usize..=3, 0u64..=300),
        (kinds, proptest::collection::vec((0usize..3, any::<u64>(), any::<u64>()), 16)),
        (0u64..=i64::MAX as u64, 1u32..=40, any::<usize>(), any::<u32>()),
        (proptest::collection::vec(0u64..=20, 3), proptest::collection::vec(0u64..=5, 3)),
    )
        .prop_map(|((w, h, wrap, k, entities), (kinds, params), (seed, ticks, insert, mid), (site, ent))| {
            // Joint division without bonds is refused when the world is built, so bonds stand in for it there.
            let kinds: Vec<usize> = if kinds.contains(&13) { kinds } else { kinds.into_iter().map(|kind| if kind == 15 { 13 } else { kind }).collect() };
            let resources: Vec<String> = (0..k).map(|i| format!("\"R{i}\"")).collect();
            let list = |v: &[u64]| v[..k].iter().map(u64::to_string).collect::<Vec<_>>().join(", ");
            // Founders can bind, take up, convert (when there are two resources) and secrete.
            let mut genome = String::from(
                "{ kind = \"bind\", resource = \"R0\", level = 1, sense = \"always\", threshold = 0 }, { kind = \"uptake\", resource = \"R0\", level = 3, sense = \"always\", threshold = 0 }",
            );
            if k > 1 {
                genome += ", { kind = \"convert\", from = \"R0\", to = \"R1\", level = 2, sense = \"always\", threshold = 0 }";
                genome += ", { kind = \"secrete\", resource = \"R1\", level = 1, sense = \"R0\", threshold = 2 }";
            }
            // The second type carries another tag where there is one, so that lock-and-key bonds can form.
            let other = if k > 1 { "{ kind = \"bind\", resource = \"R1\", level = 1, sense = \"always\", threshold = 0 }" } else { "" };
            let mut text = format!(
                "schema_version = 2\nseed = {seed}\n[world]\nwidth = {w}\nheight = {h}\nwrap = {wrap}\nresources = [{}]\n\
                 [init]\nsite_stock = [{}]\npatches = []\nfounders = [{{ count = {entities}, stock = [{}], genome = [{genome}] }}, {{ count = {}, stock = [{}], genome = [{other}] }}]\n",
                resources.join(", "),
                list(&site),
                list(&ent),
                entities / 3,
                list(&site)
            );
            for (i, &kind) in kinds.iter().enumerate() {
                let (resource, a, b) = params[i];
                text += &rule_text(kind, i + 1, resource % k, a, b, k);
            }
            World { text, ticks, insert_at: insert % (kinds.len() + 1), midpoint: mid % (ticks + 1) }
        })
}

/// Draws random numbers for every site and entity but changes nothing.
struct DrawOnly;
impl Rule for DrawOnly {
    fn id(&self) -> &'static str {
        "test.draw_only"
    }
    fn version(&self) -> u32 {
        1
    }
    fn stream(&self) -> u16 {
        999
    }
    fn propose(&self, state: &State, index: &SiteIndex, rng: RuleRng, sites: Range<u32>, _: &mut Vec<Delta>) {
        for site in sites {
            std::hint::black_box(rng.draw(state.tick as u32, u64::from(site), 0));
            for &e in index.at(site) {
                std::hint::black_box(rng.draw(state.tick as u32, state.entities[e as usize].id, 1));
            }
        }
    }
}

fn config(w: &World) -> (Config, [u8; 32]) {
    parse(&w.text).unwrap_or_else(|e| panic!("generated config is invalid: {e}\n{}", w.text))
}
fn engine(cfg: &Config, threads: usize) -> Engine {
    Engine::new(lab_rules::build(cfg).unwrap(), cfg.seed, threads).unwrap()
}
fn run(w: &World, threads: usize) -> [u8; 32] {
    let (cfg, hash) = config(w);
    let e = engine(&cfg, threads);
    let mut s = initial_state(&cfg).unwrap();
    for _ in 0..w.ticks {
        e.step(&mut s).unwrap();
    }
    state_hash(&s, &hash)
}

proptest! {
    #![proptest_config(ProptestConfig { cases: 64, ..ProptestConfig::default() })]

    #[test]
    fn prop_thread_invariance(w in world()) {
        let reference = run(&w, 1);
        prop_assert_eq!(run(&w, 3), reference);
        prop_assert_eq!(run(&w, 8), reference);
    }

    #[test]
    fn prop_conservation(w in world()) {
        let (cfg, _) = config(&w);
        let e = engine(&cfg, 2);
        let mut s = initial_state(&cfg).unwrap();
        for _ in 0..w.ticks {
            e.step(&mut s).unwrap();
            prop_assert!(check_conservation(&s).is_ok());
            for r in 0..s.k {
                prop_assert_eq!(
                    s.total(r).unwrap() + s.ledger.dissipated[r] + s.ledger.converted_out[r],
                    s.initial_total[r] + s.ledger.influx[r] + s.ledger.converted_in[r]
                );
            }
        }
    }

    #[test]
    fn prop_stream_isolation(w in world()) {
        let (cfg, hash) = config(&w);
        let mut rules = lab_rules::build(&cfg).unwrap();
        rules.insert(w.insert_at, Box::new(DrawOnly));
        let e = Engine::new(rules, cfg.seed, 2).unwrap();
        let mut s = initial_state(&cfg).unwrap();
        for _ in 0..w.ticks {
            e.step(&mut s).unwrap();
        }
        prop_assert_eq!(state_hash(&s, &hash), run(&w, 2));
    }

    #[test]
    fn prop_observation_changes_nothing_and_reconciles(w in world()) {
        let (cfg, hash) = config(&w);
        let observe = |threads: usize| {
            let e = engine(&cfg, threads);
            let mut s = initial_state(&cfg).unwrap();
            let mut seen = Observation::default();
            for _ in 0..w.ticks {
                e.step_observed(&mut s, &mut seen).unwrap();
            }
            (s, (seen.flows().to_vec(), seen.handovers), seen.births.len() as u64, seen.deaths.len() as u64)
        };
        let (s, (flows, handovers), births, deaths) = observe(1);
        prop_assert_eq!(state_hash(&s, &hash), run(&w, 2));
        prop_assert_eq!((births, deaths), (s.births, s.deaths));
        for r in 0..s.k {
            let produced: u64 = flows.iter().filter(|f| f.resource as usize == r).map(|f| f.produced).sum();
            prop_assert_eq!(produced, s.ledger.converted_in[r]);
        }
        prop_assert_eq!(observe(5).1, (flows, handovers));
    }

    #[test]
    fn prop_resume_equivalence(w in world()) {
        let (cfg, hash) = config(&w);
        let e = engine(&cfg, 2);
        let mut s = initial_state(&cfg).unwrap();
        for _ in 0..w.midpoint {
            e.step(&mut s).unwrap();
        }
        let (mut resumed, stored) = decode(&encode(&s, &hash)).unwrap();
        prop_assert_eq!(stored, hash);
        prop_assert_eq!(&resumed, &s);
        let e2 = engine(&cfg, 3);
        for _ in w.midpoint..w.ticks {
            e2.step(&mut resumed).unwrap();
        }
        prop_assert_eq!(state_hash(&resumed, &hash), run(&w, 2));
    }

    #[test]
    fn prop_entities_sorted_containment_one_level_and_bonds_mutual(w in world()) {
        let (cfg, _) = config(&w);
        let e = engine(&cfg, 2);
        let mut s = initial_state(&cfg).unwrap();
        for _ in 0..w.ticks {
            e.step(&mut s).unwrap();
            prop_assert!(s.entities.windows(2).all(|p| p[0].id < p[1].id));
            prop_assert!(s.entities.iter().all(|x| x.site < s.topo.n_sites()));
            for (i, x) in s.entities.iter().enumerate().filter(|(_, x)| x.parent.is_some()) {
                // The host is alive, free and at the same site.
                let host = s.host_of(i).map(|h| &s.entities[h]);
                prop_assert!(host.is_some_and(|h| h.parent.is_none() && h.site == x.site), "entity {} in {:?}", x.id, x.parent);
            }
            for (&id, bond) in &s.bonds {
                // Bonds are mutual, between living entities that neither are nor have guests.
                prop_assert_eq!(s.bonds.get(&bond.partner).map(|b| b.partner), Some(id));
                prop_assert!(s.index_of(id).is_some_and(|i| s.entities[i].parent.is_none()));
                prop_assert!(s.entities.iter().all(|x| x.parent != Some(id)));
            }
            prop_assert_eq!(s.genomes.len(), s.entities.len());
            prop_assert_eq!(s.entities.len() as u64, cfg.init.founders.iter().map(|f| f.count).sum::<u64>() + s.births - s.deaths);
        }
    }
}

/// The properties above would say nothing about joint division if random worlds never showed one.
#[test]
fn random_worlds_do_contain_joint_divisions() {
    use proptest::strategy::ValueTree;
    let mut runner = proptest::test_runner::TestRunner::deterministic();
    let mut showing = 0;
    for _ in 0..200 {
        let w = world().new_tree(&mut runner).unwrap().current();
        let (cfg, _) = config(&w);
        let e = engine(&cfg, 1);
        let mut s = initial_state(&cfg).unwrap();
        // Partners with consecutive ids whose mothers are partners too.
        let mut seen = false;
        for _ in 0..w.ticks {
            e.step(&mut s).unwrap();
            seen |= s.bonds.iter().any(|(&id, b)| {
                let mother = |id| s.index_of(id).and_then(|i| s.entities[i].mother);
                b.partner == id + 1 && mother(id).zip(mother(b.partner)).is_some_and(|(x, y)| s.bonds.get(&x).is_some_and(|m| m.partner == y))
            });
        }
        showing += u32::from(seen);
    }
    assert!(showing >= 10, "{showing} of 200 random worlds had a joint division");
}
