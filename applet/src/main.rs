use cosmic::{
    Element, app,
    applet::{menu_button, padded_control},
    iced::{Length, Subscription, time, window},
    surface, theme,
    widget::{column, container, divider, text},
};
use std::{
    io::{Read, Write},
    os::unix::net::UnixStream,
    process::{Command, Stdio},
    time::Duration,
};

fn main() -> cosmic::iced::Result {
    cosmic::applet::run::<Panel>(())
}

#[derive(Debug, Clone)]
enum Msg {
    Toggle,
    Closed(window::Id),
    Refresh,
    Clear,
    Copy(usize),
    Service,
    Translation,
}
struct Panel {
    core: app::Core,
    popup: Option<window::Id>,
    data: Option<(String, Vec<(String, String)>, String)>,
}
impl Panel {
    fn reload(&mut self, cmd: &str) {
        self.data = (|| {
            let mut s = UnixStream::connect(
                std::path::PathBuf::from(std::env::var_os("XDG_RUNTIME_DIR")?)
                    .join("giga-panel.sock"),
            )
            .ok()?;
            s.set_read_timeout(Some(Duration::from_millis(250))).ok()?;
            writeln!(s, "{cmd}").ok()?;
            let mut buf = String::new();
            s.read_to_string(&mut buf).ok()?;
            serde_json::from_str(&buf).ok()
        })();
    }
}
impl cosmic::Application for Panel {
    type Executor = cosmic::SingleThreadExecutor;
    type Flags = ();
    type Message = Msg;
    const APP_ID: &'static str = "local.GigaAM.Panel";
    fn core(&self) -> &app::Core {
        &self.core
    }
    fn core_mut(&mut self) -> &mut app::Core {
        &mut self.core
    }
    fn init(core: app::Core, _: ()) -> (Self, app::Task<Msg>) {
        (
            Self {
                core,
                popup: None,
                data: None,
            },
            app::Task::none(),
        )
    }
    fn on_close_requested(&self, id: window::Id) -> Option<Msg> {
        Some(Msg::Closed(id))
    }
    fn subscription(&self) -> Subscription<Msg> {
        if self.popup.is_some() {
            time::every(Duration::from_secs(1)).map(|_| Msg::Refresh)
        } else {
            Subscription::none()
        }
    }
    fn update(&mut self, msg: Msg) -> app::Task<Msg> {
        match msg {
            Msg::Toggle => {
                if let Some(id) = self.popup.take() {
                    self.data = None;
                    return surface::surface_task(surface::action::destroy_popup(id));
                }
                self.reload("get");
                return surface::surface_task(surface::action::app_popup(
                    |_| Default::default(),
                    |a: &mut Panel| {
                        let id = window::Id::unique();
                        a.popup = Some(id);
                        a.core.applet.get_popup_settings(
                            a.core.main_window_id().unwrap(),
                            id,
                            None,
                            None,
                            None,
                        )
                    },
                    None,
                ));
            }
            Msg::Closed(id) => {
                if self.popup == Some(id) {
                    self.popup = None;
                    self.data = None;
                }
            }
            Msg::Refresh => {
                if self.popup.is_some() {
                    self.reload("get")
                }
            }
            Msg::Clear => self.reload("clear"),
            Msg::Translation => {
                let base = std::env::current_exe()
                    .unwrap()
                    .with_file_name("giga-settings");
                std::thread::spawn(move || {
                    let _ = Command::new("systemd-run")
                        .args(["--user", "--collect", "--quiet"])
                        .arg(base)
                        .status();
                });
                return self.update(Msg::Toggle);
            }
            Msg::Service => {
                let cmd = if self.data.is_some() { "stop" } else { "start" };
                std::thread::spawn(move || {
                    let _ = Command::new("systemctl")
                        .args(["--user", cmd, "giga-dictate.service"])
                        .status();
                });
            }
            Msg::Copy(i) => {
                let value = if i == 10 {
                    Some("http://127.0.0.1:8765/v1".to_string())
                } else {
                    self.data
                        .as_ref()
                        .and_then(|d| d.1.get(i))
                        .map(|r| r.1.clone())
                };
                if let Some(v) = value {
                    std::thread::spawn(move || {
                        let local = std::path::PathBuf::from(std::env::var_os("HOME").unwrap())
                            .join(".local/share/giga-dictate/usr/bin/wl-copy");
                        let bin = if local.exists() {
                            local
                        } else {
                            "wl-copy".into()
                        };
                        if let Ok(mut p) = Command::new(bin)
                            .env_remove("WAYLAND_SOCKET")
                            .stdin(Stdio::piped())
                            .spawn()
                        {
                            if let Some(mut input) = p.stdin.take() {
                                let _ = input.write_all(v.as_bytes());
                            }
                            let _ = p.wait();
                        }
                    });
                    return self.update(Msg::Toggle);
                }
            }
        }
        app::Task::none()
    }
    fn view(&self) -> Element<'_, Msg> {
        self.core
            .applet
            .autosize_window(
                self.core
                    .applet
                    .icon_button("audio-input-microphone-symbolic")
                    .on_press(Msg::Toggle),
            )
            .into()
    }
    fn view_window(&self, _: window::Id) -> Element<'_, Msg> {
        let spacing = theme::active().cosmic().spacing;
        let line = || {
            padded_control(divider::horizontal::default())
                .padding([spacing.space_xxs, spacing.space_s])
        };
        let status = self
            .data
            .as_ref()
            .map(|d| d.0.as_str())
            .unwrap_or("Server stopped");
        let mut body = column::with_capacity(18)
            .push(menu_button(
                column::with_capacity(2)
                    .push(text::body("GigaAM 4").width(Length::Fill))
                    .push(text::caption(status)),
            ))
            .push(menu_button(text::body("Copy API address")).on_press(Msg::Copy(10)))
            .push(
                menu_button(text::body(format!(
                    "Translation · {}",
                    self.data
                        .as_ref()
                        .map(|d| d.2.as_str())
                        .unwrap_or("Settings")
                )))
                .on_press(Msg::Translation),
            )
            .push(line());
        if let Some((_, rows, _)) = &self.data {
            if rows.is_empty() {
                body = body.push(menu_button(
                    column::with_capacity(2)
                        .push(text::body("History"))
                        .push(text::caption("No transcripts yet")),
                ));
            } else {
                body = body.push(menu_button(text::body("History")));
                for (i, (stamp, value)) in rows.iter().enumerate() {
                    let mut s = value.split_whitespace().collect::<Vec<_>>().join(" ");
                    if let Some((pos, _)) = s.char_indices().nth(32) {
                        s.truncate(pos);
                        s.push('…');
                    }
                    body = body.push(
                        menu_button(text::caption(format!("{stamp}   {s}"))).on_press(Msg::Copy(i)),
                    );
                }
                body = body.push(menu_button(text::body("Clear history")).on_press(Msg::Clear));
            }
            body = body.push(line());
        }
        body = body.push(menu_button(text::body("GigaAM Settings…")).on_press(Msg::Translation));
        body = body.push(
            menu_button(text::body(if self.data.is_some() {
                "Stop server"
            } else {
                "Start server"
            }))
            .on_press(Msg::Service),
        );
        self.core
            .applet
            .popup_container(container(body.padding([8, 0])))
            .into()
    }
}
