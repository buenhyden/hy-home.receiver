mod common;

use common::{Credentials, Folder};
use hy_home_receiver::domain::import::import;
use hy_home_receiver::domain::settings::{
    Bundle, Settings, SettingsStore, Tokens, leaves_records, problems, with_config,
};
use hy_home_receiver::domain::tokens::Kind;
use std::cell::Cell;
use std::fs;
use std::path::Path;

const TOKEN: &str = "synthetic-marker-token";

fn bundle(folder: &str) -> Bundle {
    Bundle {
        folder: folder.into(),
        research_id: "synthetic-research".into(),
        title: "Synthetic".into(),
    }
}

/// Settings that the module accepts, in folders that exist.
fn good(folder: &Folder) -> Settings {
    fs::create_dir_all(folder.0.join("vault/30_PARA/33_Resources")).unwrap();
    Settings {
        receiver: true,
        queue: true,
        gateway: "https://gateway.invalid".into(),
        vault: folder.text("vault"),
        staging: folder.text("staging"),
        state: folder.text("state"),
        bundles: vec![bundle("synthetic")],
        ..Settings::default()
    }
}

fn found(settings: &Settings, store: &Credentials) -> Vec<(&'static str, &'static str)> {
    let tokens = Tokens::load(&store.0);
    let list = problems(settings, &tokens);
    list.iter().map(|p| (p.setting, p.code)).collect()
}

#[test]
fn settings_are_saved_and_read_again() {
    let folder = Folder::new();
    let store = SettingsStore::new(folder.0.join("app"));
    assert_eq!(store.load(), Ok(None));
    let mut settings = good(&folder);
    store.save(&settings).unwrap();
    assert_eq!(store.load(), Ok(Some(settings.clone())));
    // Half of the settings can be saved as well.
    settings.gateway.clear();
    settings.bundles.push(Bundle::default());
    store.save(&settings).unwrap();
    assert_eq!(store.load(), Ok(Some(settings)));
    let names = Folder::names(&Folder(folder.0.join("app")));
    assert_eq!(names, ["settings.json"]);
}

#[test]
fn the_defaults_switch_everything_off() {
    let settings = Settings::default();
    assert!(!settings.receiver && !settings.queue && !settings.signals);
    assert_eq!(settings.timeout_seconds, 30);
}

#[test]
fn a_damaged_file_stays_until_a_person_saves() {
    for damaged in [
        "{\"receiver\": tr",
        "{\"unknown\": 1}",
        "{\"receiver\": \"yes\"}",
        "",
    ] {
        let folder = Folder::new();
        let file = folder.0.join("settings.json");
        fs::write(&file, damaged).unwrap();
        let store = SettingsStore::new(folder.0.clone());
        let registered = Cell::new(false);
        let opened = store.open(Some(&|| registered.set(true)));
        assert_eq!(opened, Err("SETTINGS_DAMAGED"));
        assert!(!registered.get());
        assert_eq!(fs::read_to_string(&file).unwrap(), damaged);

        store.save(&Settings::default()).unwrap();
        assert_eq!(store.load(), Ok(Some(Settings::default())));
        let names = folder.names();
        assert_eq!(names.len(), 2, "{names:?}");
        let kept = names.iter().find(|name| name.contains("damaged")).unwrap();
        assert_eq!(fs::read_to_string(folder.0.join(kept)).unwrap(), damaged);
    }
}

#[test]
fn a_file_that_cannot_be_read_or_replaced_gives_a_code() {
    let folder = Folder::new();
    fs::create_dir(folder.0.join("settings.json")).unwrap();
    let store = SettingsStore::new(folder.0.clone());
    assert_eq!(store.load(), Err("SETTINGS_FILE"));
    assert_eq!(store.save(&Settings::default()), Err("SETTINGS_FILE"));

    let folder = Folder::new();
    let store = SettingsStore::new(folder.0.clone());
    store.save(&Settings::default()).unwrap();
    // A folder in the place of the temporary file.
    fs::create_dir(folder.0.join("settings.json.part")).unwrap();
    let changed = good(&folder);
    assert_eq!(store.save(&changed), Err("SETTINGS_FILE"));
    assert_eq!(store.load(), Ok(Some(Settings::default())));
}

#[test]
fn two_saves_at_once_leave_one_whole_file() {
    let folder = Folder::new();
    let store = SettingsStore::new(folder.0.clone());
    let one = good(&folder);
    let mut two = one.clone();
    two.bundles = vec![bundle(&"long".repeat(2000)); 9];
    std::thread::scope(|scope| {
        for settings in [&one, &two] {
            let store = &store;
            scope.spawn(move || {
                for _ in 0..50 {
                    assert_eq!(store.save(settings), Ok(()));
                }
            });
        }
    });
    let last = store.load().unwrap().unwrap();
    assert!(last == one || last == two);
}

#[test]
fn only_the_first_run_registers_the_start_at_sign_in() {
    let folder = Folder::new();
    let count = Cell::new(0);
    let register = || count.set(count.get() + 1);
    let development = SettingsStore::new(folder.0.join("development"));
    assert_eq!(development.open(None), Ok(Settings::default()));

    let store = SettingsStore::new(folder.0.join("app"));
    assert_eq!(store.open(Some(&register)), Ok(Settings::default()));
    assert_eq!(count.get(), 1);
    // A person may have switched it off since then.
    assert_eq!(store.open(Some(&register)), Ok(Settings::default()));
    assert_eq!(count.get(), 1);

    // Without a file it would look like a first run each time.
    fs::write(folder.0.join("blocked"), "").unwrap();
    let blocked = SettingsStore::new(folder.0.join("blocked"));
    assert!(blocked.open(Some(&register)).is_err());
    assert_eq!(count.get(), 1);
}

#[test]
fn a_change_of_a_used_folder_is_noticed() {
    let folder = Folder::new();
    let old = good(&folder);
    let mut vault = old.clone();
    vault.vault = folder.text("other");
    let mut state = old.clone();
    state.state = folder.text("other");
    assert!(!leaves_records(&old, &vault) && !leaves_records(&old, &state));
    fs::create_dir_all(folder.0.join("state/rounds")).unwrap();
    assert!(leaves_records(&old, &vault) && leaves_records(&old, &state));
    let mut other = old.clone();
    other.staging = folder.text("other");
    assert!(!leaves_records(&old, &other));
    assert!(!leaves_records(&Settings::default(), &old));
}

#[test]
fn problems_name_the_setting_and_tell_a_missing_token() {
    let folder = Folder::new();
    let store = Credentials::new();
    let mut settings = good(&folder);
    let missing = [
        ("read_token", "TOKEN_MISSING"),
        ("ack_token", "TOKEN_MISSING"),
    ];
    assert_eq!(found(&settings, &store), missing);
    store.0.save(Kind::Read, "too short").unwrap();
    store.0.save(Kind::Ack, TOKEN).unwrap();
    assert_eq!(found(&settings, &store), [("read_token", "CONFIG_TOKEN")]);
    store.0.save(Kind::Read, TOKEN).unwrap();
    assert_eq!(found(&settings, &store), []);

    // The signals count only when they are on.
    settings.backup_file = "relative".into();
    assert_eq!(found(&settings, &store), []);
    settings.signals = true;
    let expected = [
        ("backup_file", "CONFIG_PATH"),
        ("signal_address", "CONFIG_URL"),
        ("signal_token", "TOKEN_MISSING"),
        ("signal_service", "CONFIG_INVALID"),
    ];
    assert_eq!(found(&settings, &store), expected);

    let nothing = found(&Settings::default(), &store);
    for setting in ["gateway", "vault", "staging", "state", "bundles"] {
        assert!(
            nothing.iter().any(|(name, _)| *name == setting),
            "{setting}"
        );
    }
}

/// A credential that another program changed must not hide which one is bad.
#[test]
fn a_token_that_cannot_be_read_is_a_problem_of_its_own() {
    let folder = Folder::new();
    let store = Credentials::new();
    for kind in [Kind::Read, Kind::Ack] {
        store.0.save(kind, TOKEN).unwrap();
    }
    store.break_token(Kind::Signal);
    let mut settings = good(&folder);
    assert_eq!(found(&settings, &store), []);
    settings.signals = true;
    settings.signal_address = "https://collector.invalid".into();
    settings.signal_service = "synthetic-service".into();
    assert_eq!(found(&settings, &store), [("signal_token", "TOKEN_STORE")]);
}

#[test]
fn the_module_gets_what_the_settings_say() {
    let folder = Folder::new();
    let store = Credentials::new();
    for kind in [Kind::Read, Kind::Ack, Kind::Signal] {
        store.0.save(kind, &format!("{TOKEN}-{kind:?}")).unwrap();
    }
    let tokens = Tokens::load(&store.0);
    let mut settings = good(&folder);
    settings.ca_file = folder.text("ca.crt");
    settings.timeout_seconds = 7;
    settings.signal_address = "https://collector.invalid/v1/metrics".into();
    settings.signal_service = "synthetic-service".into();
    settings.backup_file = folder.text("backup.json");
    with_config(&settings, &tokens, |config| {
        assert_eq!(config.gateway, "https://gateway.invalid");
        assert_eq!(config.read_token, format!("{TOKEN}-Read"));
        assert_eq!(config.ack_token, format!("{TOKEN}-Ack"));
        assert_eq!(config.vault, folder.0.join("vault"));
        assert_eq!(config.staging, folder.0.join("staging"));
        assert_eq!(config.state, folder.0.join("state"));
        assert_eq!(config.bundles.len(), 1);
        assert_eq!(config.bundles[0].folder, "synthetic");
        assert_eq!(config.bundles[0].research_id, "synthetic-research");
        assert_eq!(config.bundles[0].title, "Synthetic");
        assert_eq!(config.ca_file, Some(folder.0.join("ca.crt").as_path()));
        assert_eq!(config.timeout_seconds, 7);
        assert!(config.signal.is_none() && config.backup_file.is_none());
    });
    settings.signals = true;
    with_config(&settings, &tokens, |config| {
        let signal = config.signal.unwrap();
        assert_eq!(signal.address, "https://collector.invalid/v1/metrics");
        assert_eq!(signal.token, format!("{TOKEN}-Signal"));
        assert_eq!(signal.service, "synthetic-service");
        let backup = folder.0.join("backup.json");
        assert_eq!(config.backup_file, Some(backup.as_path()));
    });
}

#[test]
fn no_token_is_in_the_settings_file() {
    let folder = Folder::new();
    let store = Credentials::new();
    store.0.save(Kind::Read, TOKEN).unwrap();
    let settings = good(&folder);
    assert_eq!(found(&settings, &store), [("ack_token", "TOKEN_MISSING")]);
    let app = folder.0.join("app");
    SettingsStore::new(app.clone()).save(&settings).unwrap();
    let text = fs::read_to_string(app.join("settings.json")).unwrap();
    assert!(!text.contains(TOKEN) && !text.contains("token"));
}

const EARLIER: &str = r#"{
  "schema": "drive-receiver-config/1",
  "base_url": "https://earlier.invalid",
  "vault_root": "C:\\synthetic\\vault",
  "staging_dir": "C:\\synthetic\\staging",
  "state_dir": "C:\\synthetic\\state",
  "read_token_file": "C:\\synthetic\\marker-read",
  "ack_token_file": "C:\\synthetic\\marker-ack",
  "destinations": ["Known", "new"]"#;

fn earlier(folder: &Folder, more: &str) -> std::path::PathBuf {
    let file = folder.0.join("earlier.json");
    fs::write(&file, format!("{EARLIER}{more}}}")).unwrap();
    file
}

#[test]
fn the_earlier_file_fills_only_its_own_settings() {
    let folder = Folder::new();
    let mut screen = good(&folder);
    screen.bundles = vec![bundle("known"), bundle("kept")];
    screen.ca_file = "C:\\kept\\ca.crt".into();
    screen.signal_address = "https://kept.invalid".into();
    screen.signal_service = "kept".into();
    screen.timeout_seconds = 9;
    let before = screen.clone();

    let file = earlier(&folder, "");
    let text = fs::read(&file).unwrap();
    let imported = import(&file, &screen).unwrap();
    let mut expected = Settings {
        gateway: "https://earlier.invalid".into(),
        vault: "C:\\synthetic\\vault".into(),
        staging: "C:\\synthetic\\staging".into(),
        state: "C:\\synthetic\\state".into(),
        ..before.clone()
    };
    expected.bundles.push(Bundle {
        folder: "new".into(),
        ..Bundle::default()
    });
    assert_eq!(imported.settings, expected);
    assert!(!imported.study_notes);
    assert_eq!(screen, before);
    assert_eq!(fs::read(&file).unwrap(), text);

    let more = r#", "ca_file": "C:\\synthetic\\ca.crt", "timeout_seconds": 45,
        "signal_url": "https://signal.invalid/v1/metrics", "study_areas": ["synthetic"]"#;
    let imported = import(&earlier(&folder, more), &screen).unwrap();
    expected.ca_file = "C:\\synthetic\\ca.crt".into();
    expected.timeout_seconds = 45;
    expected.signal_address = "https://signal.invalid/v1/metrics".into();
    assert_eq!(imported.settings, expected);
    assert!(imported.study_notes);
}

#[test]
fn another_file_is_refused() {
    let folder = Folder::new();
    let file = folder.0.join("earlier.json");
    let screen = Settings::default();
    let refused = |file: &Path| import(file, &screen).err();
    assert_eq!(refused(&file), Some("IMPORT_FILE"));
    let whole = format!("{EARLIER}}}");
    for text in [
        EARLIER.to_string(),
        whole.replace("config/1", "config/2"),
        whole.replace("base_url", "other"),
        whole.replace("[\"Known\", \"new\"]", "\"Known\""),
        whole.replace("}", ", \"timeout_seconds\": \"30\"}"),
        format!("{whole}{}", " ".repeat(1024 * 1024)),
    ] {
        fs::write(&file, text).unwrap();
        assert_eq!(refused(&file), Some("IMPORT_INVALID"));
    }
}
