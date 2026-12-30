//! Each rule of the settings, with a value that breaks it.

mod common;

use common::Folder;
use std::fs;
use std::path::{Path, PathBuf};
use vault_receiver::config::{Config, Signal, check_config};
use vault_receiver::note::Bundle;

const TOKEN: &str = "a-token-of-a-test";
const BUNDLE: Bundle = bundle("R-Synthetic");

const fn bundle(folder: &str) -> Bundle<'_> {
    Bundle {
        folder,
        research_id: "synthetic",
        title: "합성 묶음",
    }
}

struct Place {
    folder: Folder,
    vault: PathBuf,
    staging: PathBuf,
    state: PathBuf,
}

impl Place {
    fn new() -> Self {
        let folder = Folder::new();
        fs::create_dir_all(folder.file("vault/30_PARA/33_Resources")).unwrap();
        fs::create_dir_all(folder.file("vault/.git")).unwrap();
        fs::create_dir_all(folder.file("checkout/.git")).unwrap();
        Self {
            vault: folder.file("vault"),
            staging: folder.file("staging"),
            state: folder.file("state"),
            folder,
        }
    }

    fn config(&self) -> Config<'_> {
        Config {
            gateway: "https://gateway.example",
            read_token: TOKEN,
            ack_token: TOKEN,
            vault: &self.vault,
            staging: &self.staging,
            state: &self.state,
            bundles: &[BUNDLE],
            ca_file: None,
            timeout_seconds: 30,
            signal: Some(SIGNAL),
            backup_file: None,
        }
    }
}

const SIGNAL: Signal = Signal {
    address: "https://collector.example/v1/metrics",
    token: TOKEN,
    service: "receiver",
};

#[track_caller]
fn refused(config: Config, problems: &[(&str, &str)]) {
    let found = check_config(&config).err().unwrap_or_default();
    let found: Vec<_> = found.iter().map(|p| (p.setting, p.code)).collect();
    assert_eq!(found, problems);
}

#[test]
fn good_settings_pass() {
    let place = Place::new();
    let config = place.config();
    for folder in ["R-Synthetic", "R.1", "한글 묶음", "Console", "COM", "COM10"] {
        let bundles = &[bundle(folder)];
        refused(Config { bundles, ..config }, &[]);
    }
    refused(config, &[]);
    refused(
        Config {
            signal: None,
            ..config
        },
        &[],
    );
    for gateway in [
        "https://gateway.example/",
        "https://10.0.0.1:8443",
        "https://[::1]:8443",
    ] {
        refused(Config { gateway, ..config }, &[]);
    }
    for timeout_seconds in [1, 120] {
        refused(
            Config {
                timeout_seconds,
                ..config
            },
            &[],
        );
    }
    for length in [16, 512] {
        let read_token = &"!".repeat(length);
        refused(
            Config {
                read_token,
                ..config
            },
            &[],
        );
    }
    let file = place.folder.file("signals/backup.json");
    let backup_file = Some(&*file);
    refused(
        Config {
            backup_file,
            ..config
        },
        &[],
    );
}

#[test]
fn addresses() {
    let place = Place::new();
    let config = place.config();
    let both = [
        "",
        "gateway.example",
        "http://gateway.example",
        "https://",
        "https://user@gateway.example",
        "https://:password@gateway.example",
        "https://gateway.example/?a=b",
        "https://gateway.example/#a",
    ];
    for address in both {
        refused(
            Config {
                gateway: address,
                ..config
            },
            &[("gateway", "CONFIG_URL")],
        );
        let signal = Some(Signal { address, ..SIGNAL });
        refused(
            Config { signal, ..config },
            &[("signal_address", "CONFIG_URL")],
        );
    }
    let gateway = "https://gateway.example/path";
    refused(Config { gateway, ..config }, &[("gateway", "CONFIG_URL")]);
}

#[test]
fn tokens_and_the_name_of_the_service() {
    let place = Place::new();
    let config = place.config();
    let long = "a".repeat(513);
    for token in [
        "",
        "fifteen-letters",
        &long,
        "a token with spaces",
        "a-token-with-\n-in-it",
        "토큰-토큰-토큰-토큰-토큰",
    ] {
        refused(
            Config {
                read_token: token,
                ..config
            },
            &[("read_token", "CONFIG_TOKEN")],
        );
        refused(
            Config {
                ack_token: token,
                ..config
            },
            &[("ack_token", "CONFIG_TOKEN")],
        );
        let signal = Some(Signal { token, ..SIGNAL });
        refused(
            Config { signal, ..config },
            &[("signal_token", "CONFIG_TOKEN")],
        );
    }
    for service in ["", " "] {
        let signal = Some(Signal { service, ..SIGNAL });
        refused(
            Config { signal, ..config },
            &[("signal_service", "CONFIG_INVALID")],
        );
    }
}

#[test]
fn the_vault() {
    let place = Place::new();
    let config = place.config();
    for (name, code) in [
        ("nothing", "VAULT_MISSING"),
        ("checkout", "VAULT_MISSING"),
        ("link", "CONFIG_PATH"),
    ] {
        if name == "link" {
            place.folder.junction("link", "vault");
        }
        let vault = &place.folder.file(name);
        refused(Config { vault, ..config }, &[("vault", code)]);
    }
    for vault in [
        "",
        "vault",
        r"\\server\share\vault",
        r"\\?\C:\vault",
        r"C:vault",
        r"C:\a\..\vault",
        r"C:\vault:stream",
        r"\vault",
    ] {
        let vault = Path::new(vault);
        refused(Config { vault, ..config }, &[("vault", "CONFIG_PATH")]);
    }
}

#[test]
fn files_stay_out_of_the_vault_and_of_git() {
    let place = Place::new();
    place.folder.junction("link", "checkout");
    let config = place.config();
    let inside = |name: &str| place.folder.file(name);
    let text = |path: PathBuf| path.to_str().unwrap().to_owned();
    let bad = [
        PathBuf::from("staging"),
        PathBuf::from(r"\\server\share\staging"),
        inside(r"a\..\staging"),
        inside("staging:stream"),
        inside("link"),
        inside(r"link\staging"),
        inside("vault"),
        inside(r"vault\staging"),
        PathBuf::from(text(inside("vault")).to_uppercase()).join("staging"),
        place.folder.0.clone(),
        inside("checkout"),
        inside(r"checkout\a\b"),
    ];
    for path in &bad {
        refused(
            Config {
                staging: path,
                ..config
            },
            &[("staging", "CONFIG_PATH")],
        );
        refused(
            Config {
                state: path,
                ..config
            },
            &[("state", "CONFIG_PATH")],
        );
        let ca_file = Some(&**path);
        refused(Config { ca_file, ..config }, &[("ca_file", "CONFIG_PATH")]);
        let backup_file = Some(&**path);
        refused(
            Config {
                backup_file,
                ..config
            },
            &[("backup_file", "CONFIG_PATH")],
        );
    }
}

#[test]
fn the_ca_file() {
    let place = Place::new();
    let file = place.folder.file("ca.pem");
    let config = Config {
        ca_file: Some(&file),
        ..place.config()
    };
    refused(config, &[("ca_file", "CONFIG_PATH")]);
    fs::write(&file, "no certificate").unwrap();
    refused(config, &[("ca_file", "CONFIG_INVALID")]);
    let key = rcgen::KeyPair::generate().unwrap();
    let certificate = rcgen::CertificateParams::default()
        .self_signed(&key)
        .unwrap();
    fs::write(&file, certificate.pem()).unwrap();
    refused(config, &[]);
}

#[test]
fn bundles_and_the_time_limit() {
    let place = Place::new();
    let config = place.config();
    let folders = [
        "", ".", "..", "a/b", r"a\b", "a:b", "a*", "a?", "a\"", "a<", "a>", "a|", "a\n", "a.",
        "a ", " a", "NUL", "con", "aux.x", "Com1", "lpt² .x", "CONIN$",
    ];
    for folder in folders {
        let bundles = &[bundle(folder)];
        refused(
            Config { bundles, ..config },
            &[("bundles", "CONFIG_INVALID")],
        );
    }
    let untitled = Bundle {
        title: "",
        ..BUNDLE
    };
    let two_lines = Bundle {
        title: "a\nb",
        ..BUNDLE
    };
    let nameless = Bundle {
        research_id: "",
        ..BUNDLE
    };
    let lists: [&[Bundle]; 6] = [
        &[],
        &[BUNDLE, BUNDLE],
        // One folder for Windows.
        &[BUNDLE, bundle("r-synthetic")],
        &[untitled],
        &[two_lines],
        &[nameless],
    ];
    for bundles in lists {
        refused(
            Config { bundles, ..config },
            &[("bundles", "CONFIG_INVALID")],
        );
    }
    for timeout_seconds in [0, 121, u64::MAX] {
        refused(
            Config {
                timeout_seconds,
                ..config
            },
            &[("timeout_seconds", "CONFIG_INVALID")],
        );
    }
}

#[test]
fn every_problem_is_told_at_once() {
    let place = Place::new();
    let config = Config {
        gateway: "",
        read_token: "",
        bundles: &[],
        ..place.config()
    };
    refused(
        config,
        &[
            ("gateway", "CONFIG_URL"),
            ("read_token", "CONFIG_TOKEN"),
            ("bundles", "CONFIG_INVALID"),
        ],
    );
}
