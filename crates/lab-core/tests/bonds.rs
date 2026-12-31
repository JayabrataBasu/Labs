//! The partnership relation in the kernel (DR-027): symmetric, at most one each, between free entities,
//! ended by death, and absent from the canonical bytes of worlds that have none.
use lab_core::{apply, check_conservation, decode, encode, state_hash, BondEnd, Delta, Engine, EntityMeta, Holder, Observation, Rule, SiteIndex, State, Topology};
use lab_rng::RuleRng;
use std::ops::Range;

/// Entities 0, 1, 2 at site 0 and 3 at site 1, each holding 10.
fn world() -> State {
    let e = |id, site| EntityMeta { id, site, parent: None, mother: None, born: 0 };
    State::new(Topology::lattice(2, 1, false).unwrap(), 1, vec![0, 0], vec![e(0, 0), e(1, 0), e(2, 0), e(3, 1)], vec![10; 4]).unwrap()
}
fn bonded() -> State {
    let mut s = world();
    s.tick = 7;
    apply(&mut s, &[Delta::Bond { a: 1, b: 0 }]).unwrap();
    s
}
fn partners(s: &State) -> Vec<(u64, u64, u64)> {
    s.bonds.iter().map(|(&id, b)| (id, b.partner, b.since)).collect()
}

#[test]
fn a_bond_is_symmetric_and_either_side_can_end_it() {
    assert_eq!(partners(&bonded()), [(0, 1, 7), (1, 0, 7)]);
    for entity in [0, 1] {
        let mut s = bonded();
        apply(&mut s, &[Delta::Unbond { entity }]).unwrap();
        assert_eq!(partners(&s), []);
    }
    let mut s = bonded();
    apply(&mut s, &[Delta::Unbond { entity: 2 }]).unwrap();
    assert_eq!(s, bonded(), "ending a bond that does not exist does nothing");
}

#[test]
fn bonds_join_two_free_unbonded_entities_at_one_site() {
    let refused = |mut s: State, deltas: &[Delta]| apply(&mut s, deltas).unwrap_err().to_string();
    assert!(refused(bonded(), &[Delta::Bond { a: 0, b: 2 }]).contains("already"));
    assert!(refused(world(), &[Delta::Bond { a: 0, b: 1 }, Delta::Bond { a: 1, b: 2 }]).contains("already"));
    assert!(refused(world(), &[Delta::Bond { a: 0, b: 0 }]).contains("same site"));
    assert!(refused(world(), &[Delta::Bond { a: 2, b: 3 }]).contains("same site"));
    assert!(refused(world(), &[Delta::Bond { a: 0, b: 9 }]).contains("does not exist"));
    let hosting = || {
        let mut s = world();
        apply(&mut s, &[Delta::Attach { guest: 0, host: 1 }]).unwrap();
        s
    };
    assert!(refused(hosting(), &[Delta::Bond { a: 0, b: 2 }]).contains("free"), "a guest cannot bond");
    assert!(refused(hosting(), &[Delta::Bond { a: 1, b: 2 }]).contains("free"), "a host cannot bond");
    assert!(refused(bonded(), &[Delta::Attach { guest: 0, host: 2 }]).contains("bond"), "a partner cannot become a guest");
    assert!(refused(bonded(), &[Delta::Attach { guest: 2, host: 0 }]).contains("bond"), "nor a host");
}

#[test]
fn death_frees_the_partner_and_division_leaves_the_bond_with_the_mother() {
    let mut s = bonded();
    apply(&mut s, &[Delta::Remove { entity: 1, recycle: true }]).unwrap();
    assert_eq!((partners(&s), s.entities.len()), (vec![], 3));
    decode(&encode(&s, &[0; 32])).unwrap();
    let mut s = bonded();
    apply(&mut s, &[Delta::Spawn { parent: 0, genome: vec![] }]).unwrap();
    assert_eq!(partners(&s), [(0, 1, 7), (1, 0, 7)]);
    let mut s = bonded();
    s.retain_entities(&[0, 3]);
    assert_eq!(partners(&s), []);
    check_conservation(&s).unwrap();
}

#[test]
fn bonded_states_round_trip_and_unbonded_ones_keep_their_old_bytes() {
    let hash = [3u8; 32];
    let plain = encode(&world(), &hash);
    assert_eq!(plain[4..8], 2u32.to_le_bytes(), "no bonds: format 2, as before bonds existed");
    let s = bonded();
    let bytes = encode(&s, &hash);
    assert_eq!(bytes[4..8], 3u32.to_le_bytes());
    assert_eq!(decode(&bytes).unwrap().0, s);
    let mut freed = s.clone();
    apply(&mut freed, &[Delta::Unbond { entity: 0 }]).unwrap();
    let mut never = world();
    never.tick = 7;
    assert_eq!(encode(&freed, &hash), encode(&never, &hash));
    assert_ne!(state_hash(&s, &hash), state_hash(&freed, &hash));
    let mut later = s.clone();
    later.bonds.values_mut().for_each(|b| b.since = 6);
    assert_ne!(state_hash(&s, &hash), state_hash(&later, &hash), "the age of a bond is part of the state");
}

#[test]
fn malformed_bond_sections_are_refused() {
    let bytes = encode(&bonded(), &[0; 32]);
    // The section is the last thing in the file: count, then (a, b, since) per bond.
    let at = bytes.len() - 32;
    assert_eq!(bytes[at..at + 8], 1u64.to_le_bytes());
    let with = |offset: usize, value: u64| {
        let mut b = bytes.clone();
        b[at + offset..at + offset + 8].copy_from_slice(&value.to_le_bytes());
        decode(&b)
    };
    assert!(with(0, 0).is_err(), "an empty section has a shorter canonical form");
    assert!(with(0, u64::MAX).is_err(), "a count the file cannot back");
    assert!(with(8, 1).is_err(), "bonded to itself");
    assert!(with(8, 2).is_err(), "not in ascending order");
    assert!(with(16, 99).is_err(), "a partner that does not exist");
    assert!(with(24, 5).is_ok());
    let mut headless = bytes.clone();
    headless[4] = 2;
    assert!(decode(&headless).is_err(), "format 2 has no such section");
}

/// Bonds entities 0 and 1 in tick 0; in tick 3 kills entity 0 (`true`) or breaks the bond.
struct Script(u16, bool);
impl Rule for Script {
    fn id(&self) -> &'static str { "test.script" }
    fn version(&self) -> u32 { 1 }
    fn stream(&self) -> u16 { self.0 }
    fn propose(&self, state: &State, _: &SiteIndex, _: RuleRng, _: Range<u32>, out: &mut Vec<Delta>) {
        match (state.tick, self.1) {
            (0, _) => out.push(Delta::Bond { a: 0, b: 1 }),
            (3, true) => out.push(Delta::Remove { entity: 0, recycle: true }),
            (3, false) => out.push(Delta::Unbond { entity: 1 }),
            _ => out.push(Delta::Transfer { from: Holder::Entity(0), to: Holder::Entity(1), resource: 0, amount: 1 }),
        }
    }
}

#[test]
fn the_end_of_a_bond_is_observed_once_whatever_ended_it() {
    for death in [true, false] {
        let engine = Engine::new(vec![Box::new(Script(1, death))], 1, 1).unwrap();
        let (mut s, mut seen) = (world(), Observation::default());
        for _ in 0..4 {
            engine.step_observed(&mut s, &mut seen).unwrap();
        }
        assert_eq!(seen.bond_ends, [BondEnd { tick: 3, a: 0, b: 1, since: 0 }], "death: {death}");
    }
}

#[test]
fn a_pair_divides_as_one_and_its_daughters_are_partners() {
    let pair = |parents| Delta::SpawnPair { parents, genomes: [vec![], vec![]] };
    let mut s = bonded();
    s.tick = 9;
    s.ent_stock[1] = 7;
    s.initial_total[0] = 37;
    apply(&mut s, &[pair([0, 1])]).unwrap();
    assert_eq!(partners(&s), [(0, 1, 7), (1, 0, 7), (4, 5, 9), (5, 4, 9)], "the parents keep their bond");
    assert_eq!(s.entities[4..].iter().map(|e| (e.mother, e.site, e.born, e.parent)).collect::<Vec<_>>(), [(Some(0), 0, 9, None), (Some(1), 0, 9, None)]);
    assert_eq!(s.ent_stock, [5, 4, 10, 10, 5, 3]);
    assert_eq!((s.births, s.next_entity_id), (2, 6));
    check_conservation(&s).unwrap();
    assert_eq!(decode(&encode(&s, &[0; 32])).unwrap().0, s);
    // Half a pair never divides.
    for dead in [0, 1] {
        let mut s = bonded();
        apply(&mut s, &[Delta::Remove { entity: dead, recycle: true }, pair([0, 1])]).unwrap();
        assert_eq!((s.births, s.entities.len(), s.bonds.len()), (0, 3, 0));
    }
    let refused = |mut s: State, parents| apply(&mut s, &[pair(parents)]).unwrap_err().to_string();
    assert!(refused(world(), [2, 3]).contains("same site"));
    assert!(refused(world(), [2, 2]).contains("same site"));
    assert!(refused(world(), [2, 9]).contains("does not exist"));
    let mut hosting = world();
    apply(&mut hosting, &[Delta::Attach { guest: 0, host: 1 }]).unwrap();
    assert!(refused(hosting, [0, 2]).contains("free"), "a guest's daughter would be a guest, which cannot bond");
}

/// Entity 0 offers entity 1 more than it has; entity 1 gives 2 back.
struct Swap;
impl Rule for Swap {
    fn id(&self) -> &'static str { "test.swap" }
    fn version(&self) -> u32 { 1 }
    fn stream(&self) -> u16 { 1 }
    fn propose(&self, _: &State, _: &SiteIndex, _: RuleRng, _: Range<u32>, out: &mut Vec<Delta>) {
        let give = |from, to, amount| Delta::Transfer { from: Holder::Entity(from), to: Holder::Entity(to), resource: 0, amount };
        out.extend([give(0, 1, 99), give(1, 0, 2)]);
    }
}

#[test]
fn what_entities_hand_each_other_is_recorded_as_moved_and_changes_nothing() {
    let engine = Engine::new(vec![Box::new(Swap)], 1, 1).unwrap();
    let (mut watched, mut plain, mut seen) = (bonded(), bonded(), Observation::default());
    for _ in 0..2 {
        engine.step_observed(&mut watched, &mut seen).unwrap();
        engine.step(&mut plain).unwrap();
    }
    // Entity 0 has 10, then the 2 it got back.
    assert_eq!(seen.handovers.into_iter().collect::<Vec<_>>(), [((0, 1, 0), 12), ((1, 0, 0), 4)]);
    assert_eq!(state_hash(&watched, &[0; 32]), state_hash(&plain, &[0; 32]));
}
