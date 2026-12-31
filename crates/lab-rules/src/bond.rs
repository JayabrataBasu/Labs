//! Partnerships between two free entities (DR-027). No benefit is built in: a bond ties two entities
//! together and lets stocks flow between them; whether that pays depends on the other rules and on genes.
//!
//! `bond.pair`, per tick, from the state at the start of the step:
//! 1. Each bond breaks with probability `break_ppm`. A bond that breaks does nothing else this tick.
//! 2. Partners share: for each of `resources`, `floor(difference * share_ppm / 2000000)` goes from the richer
//!    to the poorer, which removes that fraction of the difference (1000000 makes them equal, up to one unit).
//!    Partners on different sites share only if `comove`, which reunites them in this same step.
//! 3. Each partner pays `upkeep.amount` of `upkeep.resource` (or what it has) to the sink or its site.
//! 4. With `comove`, a partner that is on another site than the older one (lower id) is brought to it, so a
//!    pair moves when its older member moves.
//! 5. Unbonded entities that neither have nor are guests are paired off per site in an order drawn afresh, each with
//!    the first compatible one still unpaired, and a proposed pair bonds with probability `form_ppm`. With
//!    `match = "tag"` two are compatible if they express `bind` genes with a tag in common (as in
//!    `containment.bind`); with `"complement"` if both express tags and have none in common (lock and key: like
//!    never bonds with like, and an entity carrying every tag bonds with nobody); with `"any"` genes are ignored
//!    (the random-bonding null).
//!
//! The kernel ends a bond when a partner dies. The relation itself lives in `State::bonds` and knows nothing of
//! this rule, so another rule can use it without changing this one.
//!
//! `bond.joint_division` (DR-029) is such a rule. Partners at the same site divide if both hold what `requires` lists
//! and the site has room for two more; otherwise neither does. Each pays and passes on half its stocks as in
//! `reproduction.division`, and the two daughters are partners from birth. In a world with this rule the
//! `reproduction.*` rules pass partners over, so partners divide together or not at all.
use crate::containment::tags;
use crate::lifecycle::Division;
use crate::{invalid, params, resource_index};
use lab_core::config::RuleCfg;
use lab_core::{Delta, Holder, LabError, Rule, SiteIndex, State};
use lab_rng::{below, RuleRng};
use serde::Deserialize;
use std::ops::Range;

pub const PAIR_ID: &str = "bond.pair";
const PPM: u32 = 1_000_000;
/// Draw indices. Order and formation are keyed by the entity, breaking by the older partner.
const ORDER: u16 = 0;
const FORM: u16 = 1;
const BREAK: u16 = 2;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Upkeep {
    resource: String,
    amount: u64,
    to: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct PairParams {
    #[serde(rename = "match")]
    matching: String,
    form_ppm: u32,
    break_ppm: u32,
    resources: Vec<String>,
    share_ppm: u32,
    comove: bool,
    upkeep: Upkeep,
}

/// Who may bond with whom, given the sets of tags two entities express.
#[derive(Clone, Copy, PartialEq)]
enum Match {
    Tag,
    Complement,
    Any,
}

impl Match {
    /// `a` and `b` are not empty, except under `Any`, which ignores them.
    fn fits(self, a: u32, b: u32) -> bool {
        match self {
            Match::Tag => a & b != 0,
            Match::Complement => a & b == 0,
            Match::Any => true,
        }
    }
}

pub struct Pair {
    stream: u16,
    matching: Match,
    form_ppm: u32,
    break_ppm: u32,
    resources: Vec<u16>,
    share_ppm: u32,
    comove: bool,
    upkeep: (u16, u64),
    upkeep_to_site: bool,
}

impl Pair {
    pub fn new(cfg: &RuleCfg, resources: &[String]) -> Result<Self, LabError> {
        let p: PairParams = params(cfg)?;
        if [p.form_ppm, p.break_ppm, p.share_ppm].iter().any(|&x| x > PPM) {
            return Err(invalid(cfg, "form_ppm, break_ppm and share_ppm must be between 0 and 1000000"));
        }
        let matching = match p.matching.as_str() {
            "tag" => Match::Tag,
            "complement" => Match::Complement,
            "any" => Match::Any,
            _ => return Err(invalid(cfg, "match must be \"tag\", \"complement\" or \"any\"")),
        };
        let upkeep_to_site = match p.upkeep.to.as_str() {
            "site" => true,
            "sink" => false,
            _ => return Err(invalid(cfg, "upkeep.to must be \"site\" or \"sink\"")),
        };
        let listed: Vec<u16> = p.resources.iter().map(|r| resource_index(cfg, r, resources)).collect::<Result<_, _>>()?;
        if (1..listed.len()).any(|i| listed[..i].contains(&listed[i])) {
            return Err(invalid(cfg, "resources lists a resource twice"));
        }
        Ok(Pair {
            stream: cfg.stream,
            matching,
            form_ppm: p.form_ppm,
            break_ppm: p.break_ppm,
            resources: listed,
            share_ppm: p.share_ppm,
            comove: p.comove,
            upkeep: (resource_index(cfg, &p.upkeep.resource, resources)?, p.upkeep.amount),
            upkeep_to_site,
        })
    }
}

impl Rule for Pair {
    fn id(&self) -> &'static str {
        PAIR_ID
    }
    fn version(&self) -> u32 {
        1
    }
    fn stream(&self) -> u16 {
        self.stream
    }
    fn propose(&self, state: &State, index: &SiteIndex, rng: RuleRng, sites: Range<u32>, out: &mut Vec<Delta>) {
        for site in sites {
            let residents = index.at(site);
            if !state.bonds.is_empty() {
                self.maintain(state, residents, rng, site, out);
            }
            if residents.len() > 1 {
                self.form(state, residents, rng, site, out);
            }
        }
    }
}

impl Pair {
    /// What existing bonds do. Each proposal comes from the site of the entity that gives, pays or moves.
    fn maintain(&self, state: &State, residents: &[u32], rng: RuleRng, site: u32, out: &mut Vec<Delta>) {
        let tick = state.tick as u32;
        // (entity, its partner) for bonds that hold this tick.
        let mut held: Vec<(u32, u32)> = Vec::new();
        for &entity in residents {
            let Some(partner) = state.partner_of(entity as usize) else { continue };
            let (id, other) = (state.entities[entity as usize].id, state.entities[partner].id);
            if below(rng.draw(tick, id.min(other), BREAK)[0], PPM) >= self.break_ppm {
                held.push((entity, partner as u32));
            } else if id < other {
                out.push(Delta::Unbond { entity });
            }
        }
        // The richer partner gives, so that the two sides of a pair never both propose the same transfer.
        for &(entity, partner) in &held {
            if !self.comove && state.entities[partner as usize].site != site {
                continue;
            }
            for &resource in &self.resources {
                let stock = |e: u32| state.ent_stock[e as usize * state.k + resource as usize];
                let surplus = stock(entity).saturating_sub(stock(partner));
                let amount = (u128::from(surplus) * u128::from(self.share_ppm) / (2 * u128::from(PPM))) as u64;
                if amount > 0 {
                    out.push(Delta::Transfer { from: Holder::Entity(entity), to: Holder::Entity(partner), resource, amount });
                }
            }
        }
        for &(entity, partner) in &held {
            let (resource, amount) = self.upkeep;
            if amount > 0 {
                let to = if self.upkeep_to_site { Holder::Site(site) } else { Holder::Sink };
                out.push(Delta::Transfer { from: Holder::Entity(entity), to, resource, amount });
            }
            // Entities are stored in id order, so the smaller index is the older partner.
            let home = state.entities[partner as usize].site;
            if self.comove && partner < entity && home != site {
                out.push(Delta::Relocate { entity, to: home });
            }
        }
    }

    fn form(&self, state: &State, residents: &[u32], rng: RuleRng, site: u32, out: &mut Vec<Delta>) {
        let tick = state.tick as u32;
        let id = |e: u32| state.entities[e as usize].id;
        let hosts: Vec<u64> = residents.iter().filter_map(|&e| state.entities[e as usize].parent).collect();
        // (random key, entity, tags) of those who can take a partner.
        let mut single: Vec<(u32, u32, u32)> = residents
            .iter()
            .filter(|&&e| state.entities[e as usize].parent.is_none() && !hosts.contains(&id(e)) && !state.bonds.contains_key(&id(e)))
            .map(|&e| (e, if self.matching == Match::Any { 0 } else { tags(state, e as usize, site) }))
            .filter(|&(_, bits)| bits != 0 || self.matching == Match::Any)
            .map(|(e, bits)| (rng.draw(tick, id(e), ORDER)[0], e, bits))
            .collect();
        single.sort_unstable();
        let mut paired = vec![false; single.len()];
        for i in 0..single.len() {
            let (_, a, bits) = single[i];
            let Some(j) = (i + 1..single.len()).find(|&j| !paired[i] && !paired[j] && self.matching.fits(bits, single[j].2)) else { continue };
            (paired[i], paired[j]) = (true, true);
            if below(rng.draw(tick, id(a), FORM)[0], PPM) < self.form_ppm {
                out.push(Delta::Bond { a, b: single[j].1 });
            }
        }
    }
}

// ---- bond.joint_division ------------------------------------------------------------------

pub const JOINT_ID: &str = "bond.joint_division";

pub struct JointDivision(Division);

impl JointDivision {
    pub fn new(cfg: &RuleCfg, resources: &[String]) -> Result<Self, LabError> {
        Ok(JointDivision(Division::new(cfg, resources, false)?))
    }
}

impl Rule for JointDivision {
    fn id(&self) -> &'static str {
        JOINT_ID
    }
    fn version(&self) -> u32 {
        1
    }
    fn stream(&self) -> u16 {
        self.0.stream
    }
    fn propose(&self, state: &State, index: &SiteIndex, rng: RuleRng, sites: Range<u32>, out: &mut Vec<Delta>) {
        if state.bonds.is_empty() {
            return;
        }
        for site in sites {
            self.0.divide_pairs(state, index.at(site), rng, out);
        }
    }
}
