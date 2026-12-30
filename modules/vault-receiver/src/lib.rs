//! Receives reports from the queue and writes them as notes into the Vault.

pub mod config;
pub mod gateway;
pub mod item_id;
pub mod lock;
pub mod note;
pub mod place;
mod report;
pub mod run;
pub mod signal;
mod text;
