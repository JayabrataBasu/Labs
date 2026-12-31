//! Deterministic simulation kernel: state, topology, deltas, rules, scheduler.
#![forbid(unsafe_code)]
#![deny(clippy::float_arithmetic)]

mod apply;
mod codec;
pub mod config;
mod delta;
mod error;
mod observe;
mod rule;
mod sched;
mod state;
mod topology;

pub use codec::{decode, encode, format_version, state_hash, BONDS_FORMAT_VERSION, FORMAT_VERSION};
pub use apply::apply;
pub use delta::{check_conservation, leaked_amount, Delta, Holder};
pub use error::LabError;
pub use observe::{Birth, BondEnd, Death, Flow, Observation};
pub use rule::Rule;
pub use sched::{Engine, CHUNK_SITES};
pub use state::{Bond, EntityMeta, Gene, GeneKind, Ledger, SiteIndex, State, SENSE_ALWAYS};
pub use topology::Topology;
