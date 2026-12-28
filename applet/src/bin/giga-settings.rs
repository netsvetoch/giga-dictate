use cosmic::{
    ApplicationExt, Element, app,
    iced::widget::markdown,
    iced::{Alignment, Length, Size},
    widget::{self, button, column, container, nav_bar, row, settings, text},
};
use serde_json::Value;
use std::{
    io::Write,
    path::PathBuf,
    process::{Command, Stdio},
};

fn main() -> cosmic::iced::Result {
    app::run::<Settings>(app::Settings::default().size(Size::new(860., 710.)), ())
}

const PROVIDERS: &[(&str, &str, &str)] = include!("../providers.in");
const LOGOS: &[&[u8]] = include!("../logos.in");
const API: &[&str] = &["chat", "responses", "anthropic", "gemini", "cohere"];
const LABELS: &[&str] = &[
    "OpenAI Chat Completions",
    "OpenAI Responses",
    "Anthropic Messages",
    "Gemini generateContent",
    "Cohere Chat v2",
];
use cosmic::iced::widget::combo_box;

// Iced menus share the window surface, so compositor blur cannot hide the form below.
fn opaque_menu<'a>(combo: impl Into<Element<'a, Msg>>) -> Element<'a, Msg> {
    let mut theme = cosmic::theme::active();
    theme.transparent = false;
    cosmic::iced::widget::themer(Some(theme), combo).into()
}

#[derive(Clone, Copy)]
struct Provider(usize);

impl std::fmt::Display for Provider {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(PROVIDERS[self.0].0)
    }
}

fn provider(c: &Value) -> usize {
    if c["custom_url"] == true {
        return 0;
    }
    let url = c["url"].as_str().unwrap_or("").trim().trim_end_matches('/');
    PROVIDERS
        .iter()
        .position(|p| p.1 == url && p.2 == c["protocol"].as_str().unwrap_or("chat"))
        .unwrap_or(0)
}

const LANG: &[&str] = &[
    "English",
    "Russian",
    "German",
    "French",
    "Spanish",
    "Italian",
    "Portuguese",
    "Ukrainian",
    "Polish",
    "Chinese",
    "Japanese",
    "Korean",
    "Turkish",
    "Arabic",
    "Custom",
];
#[derive(Clone, Copy, PartialEq)]
enum Page {
    Translation,
    Providers,
    Preferences,
    Server,
    About,
}

fn connected(c: &Value) -> Vec<usize> {
    let current = provider(c);
    PROVIDERS
        .iter()
        .enumerate()
        .filter_map(|(i, &(name, url, protocol))| {
            let p = if current == i {
                c
            } else {
                &c["profiles"][name]
            };
            let endpoint = p["url"].as_str().unwrap_or("").trim().trim_end_matches('/');
            let keyed = !p["key"].as_str().unwrap_or("").trim().is_empty();
            let valid = if i == 0 {
                endpoint.starts_with("https://") || endpoint.starts_with("http://")
            } else {
                endpoint == url
                    && p["protocol"] == protocol
                    && (keyed || url.starts_with("http://"))
            };
            valid.then_some(i)
        })
        .collect()
}

fn active_config(c: &Value, active: usize) -> Value {
    let mut data = c.clone();
    let ids = connected(c);
    let next = if ids.contains(&active) {
        active
    } else {
        ids.first().copied().unwrap_or(active)
    };
    switch_provider(&mut data, next);
    data
}

fn with_account(base: &Value, id: usize, key: &str) -> Value {
    let mut updated = base.clone();
    switch_provider(&mut updated, id);
    updated["key"] = key.into();
    updated["auth_method"] = "account".into();
    let active = provider(base);
    if connected(base).contains(&active) {
        switch_provider(&mut updated, active);
    } else if updated["model"].as_str().unwrap_or("").trim().is_empty() {
        updated["enabled"] = false.into();
    }
    updated
}

#[test]
fn browser_save_preserves_active_provider_and_drafts() {
    let base = serde_json::json!({"url":"","protocol":"chat","key":"","model":"","enabled":false,"language":"English"});
    let poe = PROVIDERS.iter().position(|p| p.0 == "Poe").unwrap();
    let router = PROVIDERS.iter().position(|p| p.0 == "OpenRouter").unwrap();
    let saved = with_account(&base, poe, "first");
    assert_eq!(provider(&saved), poe);
    let mut draft = saved.clone();
    draft["language"] = "French".into();
    let disk = with_account(&saved, router, "second");
    assert_eq!(disk["language"], "English");
    assert_eq!(disk["key"], "first");
    assert_eq!(disk["profiles"]["OpenRouter"]["key"], "second");
    assert_eq!(with_account(&draft, router, "second")["language"], "French");
    assert_eq!(with_account(&disk, poe, "renewed")["key"], "renewed");
}

fn switch_provider(c: &mut Value, next: usize) {
    let current = provider(c);
    if current == next {
        return;
    }
    let mut profiles = c["profiles"].as_object().cloned().unwrap_or_default();
    let mut previous = serde_json::json!({});
    for field in [
        "url",
        "protocol",
        "key",
        "model",
        "poe_client",
        "auth_method",
    ] {
        if let Some(value) = c.as_object_mut().unwrap().remove(field) {
            previous[field] = value;
        }
    }
    if ["key", "model", "poe_client"]
        .iter()
        .any(|k| !previous[*k].as_str().unwrap_or("").trim().is_empty())
        || PROVIDERS[current].1.starts_with("http://")
        || (current == 0 && !previous["url"].as_str().unwrap_or("").is_empty())
    {
        profiles.insert(PROVIDERS[current].0.into(), previous);
    }
    let (name, url, protocol) = PROVIDERS[next];
    let profile = profiles.remove(name).unwrap_or_default();
    c["custom_url"] = (next == 0).into();
    c["url"] = url.into();
    c["protocol"] = protocol.into();
    c["key"] = "".into();
    c["model"] = "".into();
    // Never forward a stored credential if a preset's endpoint changes.
    if next == 0
        || (profile["url"]
            .as_str()
            .unwrap_or("")
            .trim()
            .trim_end_matches('/')
            == url
            && profile["protocol"] == protocol)
    {
        for field in [
            "url",
            "protocol",
            "key",
            "model",
            "poe_client",
            "auth_method",
        ] {
            if let Some(value) = profile[field].as_str() {
                c[field] = value.trim().into();
            }
        }
    }
    c["profiles"] = profiles.into();
}

#[test]
fn connections_round_trip() {
    let poe = PROVIDERS.iter().position(|p| p.0 == "Poe").unwrap();
    let mut c = serde_json::json!({"url":"https://api.poe.com/v1", "protocol":"chat",
        "model":"assistant","key":"oauth","poe_client":"client","language":"English"});
    switch_provider(&mut c, 0);
    assert_eq!(c["key"], "");
    assert!(c["poe_client"].is_null());
    c["url"] = "https://example.org".into();
    c["key"] = "custom".into();
    assert_eq!(connected(&c), vec![0, poe]);
    let snapshot = active_config(&c, poe);
    assert_eq!(provider(&snapshot), poe);
    assert_eq!(snapshot["profiles"]["Custom"]["key"], "custom");
    assert_eq!(provider(&c), 0);
    c = serde_json::from_str(&c.to_string()).unwrap();
    switch_provider(&mut c, poe);
    assert_eq!(c["key"], "oauth");
    assert_eq!(c["model"], "assistant");
    assert_eq!(c["poe_client"], "client");
    switch_provider(&mut c, 0);
    assert_eq!(c["key"], "custom");
    c["profiles"]["Poe"]["url"] = "https://example.org".into();
    switch_provider(&mut c, poe);
    assert_eq!(c["key"], "");
}

fn runtime_dir() -> PathBuf {
    if let Some(dir) = option_env!("GIGA_RUNTIME") {
        return dir.into();
    }
    PathBuf::from(std::env::var_os("HOME").unwrap_or_default()).join(".local/share/giga-dictate")
}

fn bridge(cmd: &str, data: &Value) -> Option<String> {
    let base = runtime_dir();
    let mut p = Command::new(base.join("venv/bin/python"))
        .arg(base.join("settings_bridge.py"))
        .arg(cmd)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .ok()?;
    if cmd != "load" {
        let mut payload = data.clone();
        if cmd != "save" {
            payload.as_object_mut()?.remove("profiles");
        }
        p.stdin
            .take()?
            .write_all(payload.to_string().as_bytes())
            .ok()?;
    }
    let out = p.wait_with_output().ok()?;
    out.status
        .success()
        .then(|| String::from_utf8_lossy(&out.stdout).trim().to_string())
}
#[derive(Clone)]
enum Msg {
    OpenLink(String),
    CheckUpdate,
    InstallUpdate,
    UpdateResult(Value),
    Service(&'static str),
    Snapshot(bool, Value),
    Method(Method),
    OpenEditor(Option<usize>),
    Page(Page),
    Edit(&'static str, String),
    Toggle(bool),
    Lang(usize),
    Provider(usize),
    Forget,
    Protocol(usize),
    Fetch,
    Poe(&'static str),
    PoeDone(u64, String),
    Models(u64, String),
    SelectModel(usize),
    Cancel,
    Save,
    Test,
    Result(String),
    Saved(Value),
    AccountSaved(Value, Value),
}
impl std::fmt::Debug for Msg {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("Settings event")
    }
}
#[derive(Clone, Copy, PartialEq)]
enum Method {
    Account,
    Key,
}

fn saved_method(c: &Value) -> Method {
    if c["auth_method"] == "account" {
        return Method::Account;
    }
    if c["poe_client"].as_str().unwrap_or("").trim().is_empty() {
        Method::Key
    } else {
        Method::Account
    }
}

struct Editor {
    method: Option<Method>,
    before: Value,
    adding: bool,
    chosen: Option<usize>,
    removing: bool,
}

impl Editor {
    fn select_method(&mut self, method: Method) -> Value {
        let mut draft = self.before.clone();
        switch_provider(&mut draft, self.chosen.unwrap());
        if self.adding || saved_method(&draft) != method {
            draft["key"] = "".into();
        }
        if method == Method::Key {
            draft.as_object_mut().unwrap().remove("auth_method");
            draft.as_object_mut().unwrap().remove("poe_client");
        }
        self.method = Some(method);
        draft
    }

    fn changed(&self, draft: &Value) -> bool {
        if self.removing {
            return true;
        }
        let Some(id) = self.chosen else {
            return false;
        };
        if !connected(draft).contains(&id) {
            return false;
        }
        let mut original = self.before.clone();
        switch_provider(&mut original, id);
        self.adding || original != *draft
    }
}

#[test]
fn editing_inactive_provider_is_isolated() {
    let poe = PROVIDERS.iter().position(|p| p.0 == "Poe").unwrap();
    let before = serde_json::json!({"url":"https://example.org","key":"custom","protocol":"chat",
        "profiles":{"Poe":{"url":"https://api.poe.com/v1","protocol":"chat","key":"old"}}});
    let mut draft = before.clone();
    let mut editor = Editor {
        before,
        chosen: Some(poe),
        adding: false,
        removing: false,
        method: None,
    };
    let account = editor.select_method(Method::Account);
    assert_eq!(account["key"], "");
    assert!(!editor.changed(&account));
    assert_eq!(editor.select_method(Method::Key)["key"], "old");
    switch_provider(&mut draft, poe);
    assert!(!editor.changed(&draft));
    draft["key"] = "new".into();
    assert!(editor.changed(&draft));
    assert_eq!(editor.before["profiles"]["Poe"]["key"], "old");
    let saved = active_config(&draft, 0);
    assert_eq!(saved["key"], "custom");
    assert_eq!(saved["profiles"]["Poe"]["key"], "new");
}

struct Settings {
    changelog: Vec<markdown::Item>,
    update_info: Value,
    updating: bool,
    service: Value,
    pending: bool,
    service_error: String,
    sample: Option<(u64, f64, f64)>,
    cpu: String,
    editor: Option<Editor>,
    nav: nav_bar::Model,
    page: Page,
    active: usize,
    core: app::Core,
    c: Value,
    saved: Value,
    lang: usize,
    providers: combo_box::State<Provider>,
    models: Vec<String>,
    custom_model: bool,
    generation: u64,
    fetching: bool,
    poe_status: String,
    poe_pending: bool,
    feedback: String,
    busy: bool,
}
impl cosmic::Application for Settings {
    type Executor = cosmic::executor::Default;
    type Flags = ();
    type Message = Msg;
    const APP_ID: &'static str = "local.GigaAM.Settings";
    fn core(&self) -> &app::Core {
        &self.core
    }
    fn core_mut(&mut self) -> &mut app::Core {
        &mut self.core
    }
    fn init(core: app::Core, _: ()) -> (Self, app::Task<Msg>) {
        let c: Value = bridge("load", &Value::Null)
            .and_then(|s| serde_json::from_str(&s).ok())
            .unwrap_or(Value::Null);
        let lang = LANG
            .iter()
            .position(|s| Some(*s) == c["language"].as_str())
            .unwrap_or(LANG.len() - 1);
        let mut nav = nav_bar::Model::default();
        for (page, label, icon) in [
            (
                Page::Translation,
                "Translation",
                "preferences-desktop-locale-symbolic",
            ),
            (Page::Providers, "Providers", "network-server-symbolic"),
            (
                Page::Preferences,
                "Preferences",
                "preferences-system-symbolic",
            ),
            (Page::Server, "Local Server", "computer-symbolic"),
            (Page::About, "About", "help-about-symbolic"),
        ] {
            nav.insert()
                .text(label)
                .icon(widget::icon::from_name(icon))
                .data(page);
        }
        let missing = PathBuf::from(std::env::var_os("HOME").unwrap_or_default())
            .join(".cache/gigaam/v4_rnnt.ckpt")
            .metadata()
            .map_or(true, |m| m.len() != 486368170);
        let initial = if missing {
            Page::Server
        } else {
            Page::Translation
        };
        nav.activate_position(initial as u16);
        let mut a = Self {
            changelog: markdown::parse(include_str!("../../../CHANGELOG.md")).collect(),
            editor: None,
            nav,
            page: initial,
            service: Value::Null,
            pending: false,
            service_error: String::new(),
            sample: None,
            update_info: Value::Null,
            updating: false,
            cpu: "—".into(),
            active: provider(&c),
            core,
            saved: c.clone(),
            c,
            lang,
            providers: combo_box::State::new((0..PROVIDERS.len()).map(Provider).collect()),
            models: Vec::new(),
            custom_model: false,
            generation: 0,
            fetching: false,
            poe_status: String::new(),
            poe_pending: false,
            feedback: String::new(),
            busy: false,
        };
        a.set_header_title("GigaAM 4".into());
        let task = a.set_window_title(
            "GigaAM 4 · Translation".into(),
            a.core.main_window_id().unwrap(),
        );
        (a, task)
    }
    fn nav_model(&self) -> Option<&nav_bar::Model> {
        Some(&self.nav)
    }
    fn on_nav_select(&mut self, id: nav_bar::Id) -> app::Task<Msg> {
        match self.nav.data::<Page>(id).copied() {
            Some(page) => self.update(Msg::Page(page)),
            None => app::Task::none(),
        }
    }
    fn subscription(&self) -> cosmic::iced::Subscription<Msg> {
        if self.page == Page::Server {
            cosmic::iced::time::every(std::time::Duration::from_secs(1))
                .map(|_| Msg::Service("status"))
        } else {
            cosmic::iced::Subscription::none()
        }
    }
    fn update(&mut self, m: Msg) -> app::Task<Msg> {
        if let Msg::Service(cmd) = &m {
            let cmd = *cmd;
            if cmd == "status" && self.pending {
                return app::Task::none();
            }
            if cmd != "status" {
                self.service_error.clear();
            }
            self.pending = true;
            return app::Task::perform(
                async move {
                    let base = runtime_dir();
                    Command::new(base.join("venv/bin/python"))
                        .arg(base.join("local_server.py"))
                        .arg(cmd)
                        .output()
                        .ok()
                        .and_then(|o| serde_json::from_slice(&o.stdout).ok())
                        .unwrap_or(Value::Null)
                },
                move |v| cosmic::Action::App(Msg::Snapshot(cmd != "status", v)),
            );
        }
        if self.busy && matches!(&m, Msg::Page(_) | Msg::OpenEditor(_) | Msg::Cancel) {
            return app::Task::none();
        }
        if self.editor.is_none() && matches!(&m, Msg::Page(page) if *page == self.page) {
            return app::Task::none();
        }
        if matches!(&m, Msg::Models(id, _) | Msg::PoeDone(id, _) if *id != self.generation) {
            return app::Task::none();
        }
        if !matches!(
            &m,
            Msg::Snapshot(..) | Msg::CheckUpdate | Msg::InstallUpdate | Msg::UpdateResult(_)
        ) {
            self.feedback.clear();
        }
        let reset = match &m {
            Msg::Page(_) if self.page == Page::Providers => true,
            Msg::Cancel
            | Msg::Forget
            | Msg::OpenEditor(_)
            | Msg::Saved(_)
            | Msg::AccountSaved(_, _)
            | Msg::Method(_) => true,
            Msg::Provider(i) => *i != provider(&self.c),
            Msg::Protocol(i) => self.c["protocol"] != API[*i],
            Msg::Edit("url" | "key", _) => true,
            _ => false,
        };
        if reset {
            self.poe_pending = false;
            self.poe_status.clear();
            self.generation += 1;
            self.models.clear();
            self.custom_model = false;
            self.fetching = false;
        }
        match m {
            Msg::OpenLink(url) => {
                if !url.starts_with("https://") {
                    return app::Task::none();
                }
                return app::Task::perform(
                    async move {
                        let _ = Command::new("xdg-open").arg(url).status();
                    },
                    |_| cosmic::Action::None,
                );
            }
            Msg::CheckUpdate | Msg::InstallUpdate => {
                if self.updating {
                    return app::Task::none();
                }
                let install = matches!(m, Msg::InstallUpdate);
                let mut command = Command::new("/usr/bin/python3");
                command.arg("-I").arg(runtime_dir().join("updates.py"));
                if install {
                    let Some(version) = self.update_info["available"].as_str() else {
                        return app::Task::none();
                    };
                    command.arg("install").arg(version);
                } else {
                    command.arg("check");
                }
                self.updating = true;
                let status = if install {
                    "Downloading and installing…"
                } else {
                    "Checking for updates…"
                };
                self.update_info = serde_json::json!({"status": status});
                return app::Task::perform(
                    async move {
                        command
                            .output()
                            .ok()
                            .filter(|o| o.status.success())
                            .and_then(|o| serde_json::from_slice(&o.stdout).ok())
                            .unwrap_or_else(|| {
                                let status = if install {
                                    "Installation cancelled or failed."
                                } else {
                                    "Could not check for updates."
                                };
                                serde_json::json!({"status": status})
                            })
                    },
                    |v| cosmic::Action::App(Msg::UpdateResult(v)),
                );
            }
            Msg::UpdateResult(info) => {
                self.updating = false;
                self.update_info = info;
                return app::Task::none();
            }
            Msg::Service(_) => unreachable!(),
            Msg::Snapshot(action, v) => {
                self.pending = false;
                if action {
                    self.service_error = v["error"].as_str().unwrap_or("").into();
                }
                let pid = v["pid"].as_u64().unwrap_or_default();
                let t = v["time"].as_f64().unwrap_or_default();
                let c = v["cpu"].as_f64().unwrap_or_default();
                self.cpu = match self.sample {
                    Some((p, a, b)) if p == pid && pid > 0 && t > a && c >= b => {
                        format!("{:.1}%", 100. * (c - b) / (t - a))
                    }
                    _ => "—".into(),
                };
                self.sample = Some((pid, t, c));
                self.service = v;
            }
            Msg::OpenEditor(id) => {
                let ids = connected(&self.c);
                self.providers = combo_box::State::new(
                    (0..PROVIDERS.len())
                        .filter(|i| !ids.contains(i))
                        .map(Provider)
                        .collect(),
                );
                self.editor = Some(Editor {
                    before: self.c.clone(),
                    adding: id.is_none(),
                    chosen: id,
                    removing: false,
                    method: None,
                });
                if let Some(i) = id {
                    switch_provider(&mut self.c, i);
                }
                self.page = Page::Providers;
                self.nav.activate_position(Page::Providers as u16);
            }
            Msg::Page(page) => {
                if let Some(editor) = self.editor.take() {
                    self.c = editor.before;
                }
                self.nav.activate_position(page as u16);
                self.page = page;
                if matches!(page, Page::Preferences | Page::About)
                    && option_env!("GIGA_RUNTIME").is_some()
                    && self.update_info.is_null()
                {
                    return self.update(Msg::CheckUpdate);
                }
                if page == Page::Server {
                    return self.update(Msg::Service("status"));
                }
            }
            Msg::Cancel => {
                if let Some(editor) = self.editor.take() {
                    self.c = editor.before;
                    return app::Task::none();
                }
                self.c.clone_from(&self.saved);
                self.active = provider(&self.c);
                self.lang = LANG
                    .iter()
                    .position(|s| Some(*s) == self.c["language"].as_str())
                    .unwrap_or(LANG.len() - 1);
            }
            Msg::AccountSaved(saved, draft) => {
                self.busy = false;
                self.saved = saved;
                self.active = provider(&draft);
                self.c = draft;
                self.editor = None;
                self.page = Page::Providers;
                self.nav.activate_position(Page::Providers as u16);
            }
            Msg::Saved(data) => {
                self.busy = false;
                self.active = provider(&data);
                self.saved = data;
                if self.editor.take().is_some() {
                    self.c.clone_from(&self.saved);
                }
            }
            Msg::SelectModel(0) => self.custom_model = true,
            Msg::SelectModel(i) => {
                if let Some(name) = self.models.get(i - 1) {
                    self.custom_model = false;
                    self.c["model"] = name.clone().into();
                }
            }
            Msg::Poe(cmd) => {
                let endpoint = if cmd == "openrouter-login" {
                    "https://openrouter.ai/api/v1"
                } else {
                    "https://api.poe.com/v1"
                };
                if self.poe_pending || self.c["url"] != endpoint {
                    return app::Task::none();
                }
                self.poe_pending = true;
                self.poe_status = if cmd.ends_with("-login") {
                    "Waiting for browser approval…"
                } else {
                    "Loading…"
                }
                .into();
                let id = self.generation;
                let data = self.c.clone();
                return app::Task::perform(
                    async move { bridge(cmd, &data).unwrap_or_default() },
                    move |s| cosmic::Action::App(Msg::PoeDone(id, s)),
                );
            }
            Msg::PoeDone(_, s) => {
                self.poe_pending = false;
                let result: Value = serde_json::from_str(&s).unwrap_or_default();
                self.poe_status = result["status"]
                    .as_str()
                    .unwrap_or("Could not contact provider.")
                    .into();
                if let Some(key) = result["key"].as_str().filter(|key| !key.trim().is_empty()) {
                    let Some(editor) = &self.editor else {
                        return app::Task::none();
                    };
                    let id = provider(&self.c);
                    if editor.chosen != Some(id) || editor.method != Some(Method::Account) {
                        return app::Task::none();
                    }
                    let saved = with_account(&self.saved, id, key);
                    let draft = with_account(&editor.before, id, key);
                    self.c["key"] = key.into();
                    self.c["auth_method"] = "account".into();
                    self.generation += 1;
                    self.models.clear();
                    self.custom_model = false;
                    self.fetching = false;
                    self.busy = true;
                    self.poe_status.clear();
                    return app::Task::perform(
                        async move {
                            match bridge("save", &saved) {
                                Some(s) if s.is_empty() => Msg::AccountSaved(saved, draft),
                                _ => Msg::Result(
                                    "Signed in, but saving failed. Click Save to retry.".into(),
                                ),
                            }
                        },
                        cosmic::Action::App,
                    );
                }
            }
            Msg::Fetch => {
                if self.fetching || self.busy {
                    return app::Task::none();
                }
                self.fetching = true;
                let id = self.generation;
                let data = self.c.clone();
                return app::Task::perform(
                    async move {
                        bridge("models", &data).unwrap_or_else(|| "Cannot fetch models.".into())
                    },
                    move |s| cosmic::Action::App(Msg::Models(id, s)),
                );
            }
            Msg::Models(_, s) => {
                self.fetching = false;
                match serde_json::from_str::<Vec<String>>(&s) {
                    Ok(names) if !names.is_empty() => {
                        self.feedback = format!(
                            "Models found: {}. Choose Custom to enter a model ID.",
                            names.len()
                        );
                        self.models = names;
                    }
                    _ => self.feedback = s,
                }
            }
            Msg::Toggle(on) => self.c["enabled"] = on.into(),
            Msg::Method(method) => {
                if let Some(editor) = &mut self.editor {
                    if editor
                        .chosen
                        .is_some_and(|i| matches!(PROVIDERS[i].0, "Poe" | "OpenRouter"))
                        && editor.method != Some(method)
                    {
                        self.c = editor.select_method(method);
                    }
                }
            }
            Msg::Provider(i) => {
                if let Some(editor) = &mut self.editor {
                    if !editor.adding || connected(&editor.before).contains(&i) {
                        return app::Task::none();
                    }
                    if editor.chosen == Some(i) {
                        return app::Task::none();
                    }
                    self.c.clone_from(&editor.before);
                    editor.chosen = Some(i);
                    editor.method = None;
                }
                switch_provider(&mut self.c, i);
                if self.page == Page::Translation {
                    self.active = i;
                }
            }
            Msg::Forget => {
                if let Some(editor) = &mut self.editor {
                    editor.removing = true;
                }
                self.c["key"] = "".into();
                self.c["model"] = "".into();
                self.c.as_object_mut().unwrap().remove("poe_client");
                self.c.as_object_mut().unwrap().remove("auth_method");
                let forgotten = provider(&self.c);
                if PROVIDERS[forgotten].1.starts_with("http://") {
                    switch_provider(&mut self.c, 0);
                    self.c["profiles"]
                        .as_object_mut()
                        .unwrap()
                        .remove(PROVIDERS[forgotten].0);
                } else if forgotten == 0 {
                    self.c["url"] = "".into();
                    self.c["protocol"] = "chat".into();
                }
            }
            Msg::Protocol(i) => {
                if provider(&self.c) == 0 {
                    self.c["custom_url"] = true.into();
                    self.c["protocol"] = API[i].into();
                }
            }
            Msg::Lang(i) => {
                self.lang = i;
                self.c["language"] = if i + 1 == LANG.len() { "" } else { LANG[i] }.into();
            }
            Msg::Edit(k, s) => {
                if k == "url" {
                    if provider(&self.c) != 0 {
                        return app::Task::none();
                    }
                    self.c["custom_url"] = true.into();
                    if self.c[k] != s {
                        self.c["key"] = "".into();
                    }
                }
                self.c[k] = s.into();
            }
            Msg::Save | Msg::Test => {
                if self.busy {
                    return app::Task::none();
                }
                self.busy = true;
                let cmd = if matches!(m, Msg::Save) {
                    "save"
                } else {
                    "test"
                };
                let mut data = active_config(&self.c, self.active);
                if self.editor.as_ref().is_some_and(|e| e.removing)
                    && !connected(&self.c).contains(&self.active)
                {
                    if connected(&self.c).is_empty() {
                        data = self.c.clone();
                    }
                    if connected(&data).is_empty()
                        || data["model"].as_str().unwrap_or("").trim().is_empty()
                    {
                        data["enabled"] = false.into();
                    }
                }
                if data["enabled"] == true
                    && (connected(&data).is_empty()
                        || data["model"].as_str().unwrap_or("").trim().is_empty())
                {
                    self.busy = false;
                    self.feedback =
                        "Connect a provider, then select a model on Translation.".into();
                    return app::Task::none();
                }
                return app::Task::perform(
                    async move {
                        match bridge(cmd, &data) {
                            Some(s) if cmd == "save" && s.is_empty() => Msg::Saved(data),
                            Some(s) => Msg::Result(s),
                            None => Msg::Result("Could not access translation settings.".into()),
                        }
                    },
                    cosmic::Action::App,
                );
            }
            Msg::Result(s) => {
                self.busy = false;
                self.feedback = s;
            }
        }
        app::Task::none()
    }
    fn view(&self) -> Element<'_, Msg> {
        let updates = || {
            let action = if self.update_info["available"].is_string() {
                button::suggested("Install update").on_press(Msg::InstallUpdate)
            } else {
                button::standard("Check for updates")
                    .on_press_maybe((!self.updating).then_some(Msg::CheckUpdate))
            };
            settings::section().add(settings::item(
                self.update_info["status"]
                    .as_str()
                    .unwrap_or("Giga Dictate"),
                action,
            ))
        };
        if self.page == Page::About {
            let version = match option_env!("GIGA_VERSION") {
                Some(v) => format!("Version {v}"),
                None => format!("Version {} · Development build", env!("CARGO_PKG_VERSION")),
            };
            let header = row::with_capacity(2)
                .spacing(16)
                .align_y(Alignment::Center)
                .push(widget::icon::from_name(Self::APP_ID).size(64))
                .push(
                    column::with_capacity(2)
                        .spacing(4)
                        .push(text::title3("Giga Dictate"))
                        .push(text::body(version)),
                );
            let mut body = column::with_capacity(10)
                .spacing(16)
                .push(header)
                .push(text::body(
                    "Local dictation for the COSMIC desktop, powered by GigaAM 4.",
                ));
            if option_env!("GIGA_RUNTIME").is_some() {
                body = body.push(updates());
            }
            let theme = if cosmic::theme::is_dark() {
                cosmic::iced::Theme::Dark
            } else {
                cosmic::iced::Theme::Light
            };
            let mut typography = markdown::Settings::with_text_size(14, theme);
            typography.h1_size = 20.into();
            typography.h2_size = 16.into();
            body = body
                .push(text::title4("Project"))
                .push(
                    settings::section()
                        .add(settings::item(
                            "Repository",
                            button::standard("netsvetoch/giga-dictate ↗").on_press(Msg::OpenLink(
                                "https://github.com/netsvetoch/giga-dictate".into(),
                            )),
                        ))
                        .add(settings::item(
                            "Author · Artem Netsvetaev",
                            button::standard("@netsvetoch ↗")
                                .on_press(Msg::OpenLink("https://github.com/netsvetoch".into())),
                        )),
                )
                .push(markdown::view(&self.changelog, typography).map(Msg::OpenLink))
                .push(
                    button::standard("All releases on GitHub ↗").on_press(Msg::OpenLink(
                        "https://github.com/netsvetoch/giga-dictate/releases".into(),
                    )),
                );
            return widget::scrollable(container(body).padding(16).width(Length::Fill))
                .width(Length::Fill)
                .into();
        }
        if self.page == Page::Server {
            let v = &self.service;
            let field = |k: &str| v[k].as_str().unwrap_or("—");
            let running = v["running"] == true;
            let mut body = column::with_capacity(7)
                .spacing(16)
                .push(text::title3("Local Server"));
            if v["state"].is_null() {
                body = body.push(text::body(v["error"].as_str().unwrap_or(if self.pending {
                    "Checking service…"
                } else {
                    "Service unavailable"
                })));
            } else {
                let mut controls = row::with_capacity(2).spacing(8);
                if running {
                    controls = controls
                        .push(button::standard("Restart").on_press(Msg::Service("restart")))
                        .push(button::standard("Stop").on_press(Msg::Service("stop")));
                } else {
                    controls = controls.push(
                        button::suggested(if v["installed"] == true {
                            "Start"
                        } else {
                            "Download and start"
                        })
                        .on_press(Msg::Service("start")),
                    );
                }
                body = body
                    .push(
                        settings::section()
                            .add(settings::item(field("state"), controls))
                            .add(settings::item(
                                "Start at login",
                                widget::toggler(v["enabled"] == true).on_toggle(|on| {
                                    Msg::Service(if on { "enable" } else { "disable" })
                                }),
                            ))
                            .add(settings::item(
                                "API",
                                text::body("http://127.0.0.1:8765/v1"),
                            )),
                    )
                    .push(text::title4("Speech recognition"))
                    .push(
                        settings::section()
                            .add(settings::item(
                                "GigaAM 4 · Russian and English",
                                text::body(field("model")),
                            ))
                            .add(settings::item("CPU · 100% per core", text::body(&self.cpu)))
                            .add(settings::item("Memory", text::body(field("memory")))),
                    );
                if v["installed"] != true {
                    body = body.push(text::body(
                        "Starting the server downloads the model and tokenizers (464 MiB).",
                    ));
                }
                if let Some(reason) = v["detail"].as_str().filter(|s| !s.is_empty()) {
                    body = body.push(text::body(reason));
                }
                if !self.service_error.is_empty() {
                    body = body.push(text::body(&self.service_error));
                }
            }
            return widget::scrollable(container(body).padding(16).width(Length::Fill))
                .width(Length::Fill)
                .into();
        }
        if self.c.is_null() {
            return text::body("Unable to load translation settings.").into();
        }
        if self.page == Page::Providers && self.editor.is_none() {
            let ids = connected(&self.c);
            let header = row::with_capacity(3)
                .align_y(Alignment::Center)
                .push(text::title3("Providers"))
                .push(cosmic::iced::widget::space::horizontal())
                .push(button::suggested("Add Provider").on_press(Msg::OpenEditor(None)));
            let mut body = column::with_capacity(2).spacing(16).push(header);
            if ids.is_empty() {
                body = body.push(text::body("No providers connected."));
            } else {
                let mut list = settings::section();
                for i in ids {
                    let mut item = row::with_capacity(4).align_y(Alignment::Center).spacing(12);
                    if i > 0 {
                        let mut logo = widget::icon::from_svg_bytes(LOGOS[i - 1]);
                        logo.symbolic = true;
                        item = item.push(widget::icon(logo).size(20));
                    }
                    list = list.add(
                        item.push(text::body(PROVIDERS[i].0))
                            .push(cosmic::iced::widget::space::horizontal())
                            .push(button::standard("Edit").on_press(Msg::OpenEditor(Some(i)))),
                    );
                }
                body = body.push(list);
            }
            return widget::scrollable(container(body).padding(16).width(Length::Fill))
                .width(Length::Fill)
                .into();
        }
        let input = |key: &'static str, hint: &'static str| {
            widget::text_input(hint, self.c[key].as_str().unwrap_or(""))
                .on_input(move |s| Msg::Edit(key, s))
                .width(Length::Fixed(310.))
        };
        let mut translation = settings::section()
            .add(settings::item(
                "Automatic translation",
                widget::toggler(self.c["enabled"].as_bool().unwrap_or(false))
                    .on_toggle(Msg::Toggle),
            ))
            .add(settings::item(
                "Translate to",
                widget::dropdown(LANG, Some(self.lang), Msg::Lang),
            ));
        if self.lang + 1 == LANG.len() {
            translation = translation.add(settings::item(
                "Language",
                input("language", "Language name"),
            ));
        }
        let selected = provider(&self.c);
        let protocol = API
            .iter()
            .position(|a| self.c["protocol"] == *a)
            .unwrap_or(0);
        let format: Element<'_, Msg> = if selected == 0 {
            widget::dropdown(LABELS, Some(protocol), Msg::Protocol).into()
        } else {
            text::body(LABELS[protocol]).into()
        };
        let current = self.c["model"].as_str().unwrap_or("");
        let selected_model = if self.custom_model {
            0
        } else {
            self.models
                .iter()
                .position(|name| name == current)
                .map_or(0, |i| i + 1)
        };
        let choices: Vec<_> = std::iter::once(String::from("Custom"))
            .chain(self.models.iter().cloned())
            .collect();
        let controls = row::with_capacity(2)
            .spacing(8)
            .align_y(Alignment::Center)
            .push(
                button::standard(if self.fetching {
                    "Loading…"
                } else if self.models.is_empty() {
                    "Fetch models"
                } else {
                    "Refresh"
                })
                .on_press_maybe((!self.busy && !self.fetching).then_some(Msg::Fetch)),
            )
            .push(widget::dropdown(
                choices,
                Some(selected_model),
                Msg::SelectModel,
            ));
        let mut padding = cosmic::iced::Padding::from(8);
        let adding = self.editor.as_ref().is_some_and(|e| e.adding);
        let choosing = self.editor.as_ref().is_some_and(|e| e.chosen.is_none());
        let removing = self.editor.as_ref().is_some_and(|e| e.removing);
        if selected > 0 && !choosing {
            padding.left = 34.;
        }
        let choice = (!choosing).then_some(Provider(selected));
        let field = opaque_menu(
            combo_box(
                &self.providers,
                "Search providers",
                choice.as_ref(),
                |Provider(i)| Msg::Provider(i),
            )
            .width(310.)
            .menu_height(240.)
            .padding(padding)
            .size(14),
        );
        let picker: Element<'_, Msg> = if selected == 0 || choosing {
            field
        } else {
            let mut logo = widget::icon::from_svg_bytes(LOGOS[selected - 1]);
            logo.symbolic = true;
            let inset = container(widget::icon(logo).size(18))
                .padding([0, 8])
                .height(Length::Fill)
                .align_y(Alignment::Center);
            cosmic::iced::widget::stack![field, inset].into()
        };
        let mut server = settings::section();
        let poe = PROVIDERS[selected].0 == "Poe";
        let browser_login = poe || PROVIDERS[selected].0 == "OpenRouter";
        let method = self.editor.as_ref().and_then(|e| e.method);
        let show_form = !choosing && (!browser_login || method.is_some());
        if adding {
            server = server.add(settings::item("Provider", picker));
        }
        if browser_login && !choosing && !removing {
            let mut methods = row::with_capacity(2).spacing(8);
            for (kind, label) in [
                (Method::Account, "Browser sign-in"),
                (Method::Key, "API key"),
            ] {
                let action = if method == Some(kind) {
                    button::suggested(label)
                } else {
                    button::standard(label)
                };
                methods = methods.push(action.on_press_maybe(
                    (method != Some(kind) && !self.busy).then_some(Msg::Method(kind)),
                ));
            }
            server = server.add(settings::item("Connection method", methods));
            if !adding && method.is_none() {
                server = server.add(text::caption(match saved_method(&self.c) {
                    Method::Account => "Current method: Browser sign-in",
                    Method::Key => "Current method: API key",
                }));
            }
        }
        if show_form && !removing {
            if !browser_login {
                server = server
                    .add(settings::item("API format", format))
                    .add(settings::item(
                        "Base URL",
                        input("url", "http://127.0.0.1:1234/v1").editing(selected == 0),
                    ));
            }
            if !browser_login || method == Some(Method::Key) {
                server = server.add(settings::item(
                    "API key",
                    widget::text_input::secure_input(
                        if browser_login {
                            "Paste your API key"
                        } else {
                            "Optional for local servers"
                        },
                        self.c["key"].as_str().unwrap_or(""),
                        None,
                        true,
                    )
                    .on_input(|s| Msg::Edit("key", s))
                    .width(Length::Fixed(310.)),
                ));
            }
            if browser_login {
                let ready = !self.poe_pending && !self.busy;
                if method == Some(Method::Account) {
                    let (label, cmd) = if poe {
                        ("Sign in with Poe", "poe-login")
                    } else {
                        ("Sign in with OpenRouter", "openrouter-login")
                    };
                    server = server.add(settings::item(
                        "Account",
                        button::suggested(label).on_press_maybe(ready.then_some(Msg::Poe(cmd))),
                    ));
                }
                if poe && !self.c["key"].as_str().unwrap_or("").trim().is_empty() {
                    server = server.add(settings::item(
                        "Points and usage",
                        button::standard("Refresh usage")
                            .on_press_maybe(ready.then_some(Msg::Poe("poe-usage"))),
                    ));
                }
                if !self.poe_status.is_empty() {
                    server = server.add(text::caption(self.poe_status.as_str()));
                }
            }
        }
        if !adding && !removing {
            server = server.add(settings::item(
                "Current connection",
                button::standard("Remove provider")
                    .on_press_maybe((!self.busy).then_some(Msg::Forget)),
            ));
        }
        let ids = connected(&self.c);
        let title = match self.page {
            Page::Translation => "Translation",
            Page::Providers => {
                if adding {
                    "Add Provider"
                } else {
                    "Edit Provider"
                }
            }
            Page::Preferences => "Preferences",
            Page::Server | Page::About => unreachable!(),
        };
        let heading = row::with_capacity(2)
            .spacing(14)
            .align_y(Alignment::Center)
            .push(widget::icon::from_name(Self::APP_ID).size(52))
            .push(
                column::with_capacity(2)
                    .push(text::title3(title))
                    .push(text::caption(
                        "Speech recognition runs locally. Only text is sent for translation.",
                    )),
            );
        let mut body = column::with_capacity(8).spacing(16).push(heading);
        let mut buttons = row::with_capacity(4).spacing(12);
        match self.page {
            Page::Translation if ids.is_empty() => {
                body = body
                    .push(text::body(
                        "Connect a provider to choose a translation model.",
                    ))
                    .push(button::suggested("Add Provider").on_press(Msg::OpenEditor(None)));
            }
            Page::Translation => {
                let names: Vec<_> = ids.iter().map(|&i| PROVIDERS[i].0).collect();
                let index = ids.iter().position(|&i| i == selected);
                let list = widget::dropdown(names, index, move |n| Msg::Provider(ids[n]));
                let mut section = settings::section().add(settings::item("Provider", list));
                if index.is_some() {
                    section = section.add(settings::item("Model", controls));
                    if selected_model == 0 {
                        section = section
                            .add(settings::item("Model ID", input("model", "Chat model ID")));
                    }
                    buttons = buttons.push(
                        button::standard("Test translation")
                            .on_press_maybe((!self.busy).then_some(Msg::Test)),
                    );
                }
                body = body.push(section);
            }
            Page::Preferences => {
                body = body.push(translation);
                if option_env!("GIGA_RUNTIME").is_some() {
                    body = body
                        .push(text::title4("Application updates"))
                        .push(updates());
                }
            }
            Page::Server | Page::About => unreachable!(),
            Page::Providers => {
                let editor = self.editor.as_ref().unwrap();
                body = column::with_capacity(5)
                    .spacing(16)
                    .push(text::title3(if adding {
                        "Add Provider".to_owned()
                    } else {
                        format!("Edit {}", PROVIDERS[editor.chosen.unwrap()].0)
                    }));
                if removing {
                    body = body.push(text::body("Remove this connection from GigaAM? This deletes the saved credentials locally. The key remains valid at the provider. If this connection is active, GigaAM will select another provider or disable translation."));
                } else {
                    body = body.push(server);
                    if show_form {
                        body = body.push(text::caption(
                            "Credentials are saved locally. Select the model on Translation.",
                        ));
                    }
                }
            }
        }
        let changed = !self.busy
            && !self.poe_pending
            && match &self.editor {
                Some(editor) => editor.changed(&self.c),
                None => active_config(&self.c, self.active) != self.saved,
            };
        buttons = buttons
            .push(cosmic::iced::widget::space::horizontal())
            .push(
                button::standard("Cancel")
                    .on_press_maybe((changed || self.editor.is_some()).then_some(Msg::Cancel)),
            );
        if removing {
            buttons = buttons
                .push(button::destructive("Remove").on_press_maybe(changed.then_some(Msg::Save)));
        } else if self.editor.is_none() || show_form {
            buttons = buttons
                .push(button::suggested("Save").on_press_maybe(changed.then_some(Msg::Save)));
        }
        body = body.push(buttons).push(text::body(if self.busy {
            "Working…"
        } else {
            &self.feedback
        }));
        widget::scrollable(container(body).padding(16).width(Length::Fill))
            .width(Length::Fill)
            .into()
    }
}
