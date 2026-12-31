//! A Gateway and a wiki on this PC with synthetic texts, to try the development app without the
//! real ones: `cargo run --example gateway`. With `-- fill` it also gives its settings and synthetic
//! tokens to the development app, and so replaces the ones that are there.

#[path = "../tests/common/gateway.rs"]
mod gateway;
#[path = "../../modules/vault-receiver/tests/common/server.rs"]
mod server;
#[path = "../tests/common/wiki.rs"]
mod wiki;

use hy_home_receiver::domain::settings::{Bundle, Settings, SettingsStore};
use hy_home_receiver::domain::tokens::{Kind, TokenStore};
use std::fs;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};

const DEVELOPMENT_APP: &str = "com.buenhyden.hyhomereceiver.dev";

fn main() {
    let folder = std::env::temp_dir().join("hy-home-receiver-gateway");
    let text = |name: &str| folder.join(name).to_str().unwrap().to_owned();
    fs::create_dir_all(folder.join("vault/30_PARA/33_Resources/R-Synthetic")).unwrap();

    let acked = Arc::new(AtomicBool::new(false));
    let server = server::Server::answering(move |request| {
        println!("{}", request.lines().next().unwrap_or_default());
        if let Some(answer) = wiki::answer(request) {
            return answer;
        }
        if request.starts_with("POST") {
            acked.store(true, Ordering::SeqCst);
            return gateway::acked();
        }
        let done = acked.load(Ordering::SeqCst);
        gateway::page(if done { &[] } else { &["it-20261224-0700-am"] })
    });
    fs::write(folder.join("ca.pem"), &server.ca).unwrap();

    let settings = Settings {
        receiver: true,
        queue: true,
        gateway: server.address.clone(),
        ca_file: text("ca.pem"),
        vault: text("vault"),
        staging: text("staging"),
        state: text("state"),
        bundles: vec![Bundle {
            folder: "R-Synthetic".into(),
            research_id: "synthetic".into(),
            title: "합성 묶음".into(),
        }],
        wiki: true,
        wiki_address: server.address.clone(),
        wiki_ca_file: text("ca.pem"),
        ..Settings::default()
    };
    println!("{}", serde_json::to_string_pretty(&settings).unwrap());
    if std::env::args().any(|arg| arg == "fill") {
        let roaming = std::env::var_os("APPDATA").expect("the folder of the settings");
        SettingsStore::new(std::path::Path::new(&roaming).join(DEVELOPMENT_APP))
            .save(&settings)
            .unwrap();
        let tokens = TokenStore::new(DEVELOPMENT_APP);
        tokens.save(Kind::Read, "synthetic-read-token").unwrap();
        tokens.save(Kind::Ack, "synthetic-ack-token").unwrap();
        tokens.save(Kind::Wiki, wiki::TOKEN).unwrap();
        tokens.save(Kind::WikiSend, wiki::SEND_TOKEN).unwrap();
        println!("The development app has these settings now.");
    }
    println!("Ctrl+C ends both.");
    loop {
        std::thread::park();
    }
}
