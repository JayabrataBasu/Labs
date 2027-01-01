//! `storage.cap`: an entity cannot hold more than `cap` of one resource. The excess goes back to the entity's site or
//! leaves the world (dissipation). Without a rule like this, entities can store without limit, and stored material
//! can stand in for supply for many generations.
use crate::{params, resource_index};
use lab_core::config::RuleCfg;
use lab_core::{Delta, Holder, LabError, Rule, SiteIndex, State};
use lab_rng::RuleRng;
use serde::Deserialize;
use std::ops::Range;

pub const ID: &str = "storage.cap";

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Params {
    resource: String,
    cap: u64,
    excess_to: String,
}

pub struct StorageCap {
    stream: u16,
    resource: u16,
    cap: u64,
    to_site: bool,
}

impl StorageCap {
    pub fn new(cfg: &RuleCfg, resources: &[String]) -> Result<Self, LabError> {
        let p: Params = params(cfg)?;
        let to_site = match p.excess_to.as_str() {
            "site" => true,
            "sink" => false,
            _ => return Err(LabError::Config(format!("rule {} (stream {}): excess_to must be \"site\" or \"sink\"", cfg.id, cfg.stream))),
        };
        Ok(StorageCap { stream: cfg.stream, resource: resource_index(cfg, &p.resource, resources)?, cap: p.cap, to_site })
    }
}

impl Rule for StorageCap {
    fn id(&self) -> &'static str {
        ID
    }
    fn version(&self) -> u32 {
        1
    }
    fn stream(&self) -> u16 {
        self.stream
    }
    fn propose(&self, state: &State, index: &SiteIndex, _: RuleRng, sites: Range<u32>, out: &mut Vec<Delta>) {
        for site in sites {
            for &entity in index.at(site) {
                let held = state.ent_stock[entity as usize * state.k + self.resource as usize];
                if held > self.cap {
                    let to = if self.to_site { Holder::Site(site) } else { Holder::Sink };
                    out.push(Delta::Transfer { from: Holder::Entity(entity), to, resource: self.resource, amount: held - self.cap });
                }
            }
        }
    }
}
