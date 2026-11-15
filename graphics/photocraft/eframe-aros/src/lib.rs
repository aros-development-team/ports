//! eframe for AROS: the [`App`] trait and the [`Frame`] handed to it, with no window system
//! behind them. The application's AROS shell creates the `egui::Context`, feeds it input and
//! paints its output; it passes the app a [`Frame::new`], which reports no wgpu render state, so
//! the app takes its CPU paths.

pub use {egui, egui::emath, egui::epaint};
pub use {egui_wgpu, egui_wgpu::wgpu};

/// Saved state between runs. The AROS shells keep their own settings files, so no storage is
/// ever handed out; the trait exists for `App::save`.
pub trait Storage {
    fn get_string(&self, key: &str) -> Option<String>;
    fn set_string(&mut self, key: &str, value: String);
    fn remove_string(&mut self, key: &str);
    fn flush(&mut self);
}

/// The application, as in eframe: `logic` and `ui` are called once per frame by the shell.
pub trait App {
    fn logic(&mut self, ctx: &egui::Context, frame: &mut Frame) {
        _ = (ctx, frame);
    }

    fn ui(&mut self, ui: &mut egui::Ui, frame: &mut Frame);

    fn save(&mut self, _storage: &mut dyn Storage) {}

    fn on_exit(&mut self) {}

    fn auto_save_interval(&self) -> core::time::Duration {
        core::time::Duration::from_secs(30)
    }

    fn clear_color(&self, _visuals: &egui::Visuals) -> [f32; 4] {
        egui::Color32::from_rgba_unmultiplied(12, 12, 12, 180).to_normalized_gamma_f32()
    }

    fn persist_egui_memory(&self) -> bool {
        true
    }

    fn raw_input_hook(&mut self, _ctx: &egui::Context, _raw_input: &mut egui::RawInput) {}
}

/// What the integration knows about the run.
#[derive(Clone, Debug, Default)]
pub struct IntegrationInfo {
    /// Seconds of CPU the previous frame took, when the shell measures it.
    pub cpu_usage: Option<f32>,
}

/// The per-frame handle given to [`App::logic`] and [`App::ui`].
#[derive(Default)]
pub struct Frame {
    info: IntegrationInfo,
}

impl Frame {
    pub fn new() -> Self {
        Self::default()
    }

    /// The name the real crate gives its window-less frame (used by tests there).
    #[doc(hidden)]
    pub fn _new_kittest() -> Self {
        Self::default()
    }

    pub fn info(&self) -> &IntegrationInfo {
        &self.info
    }

    /// For the shell: record how long the previous frame took.
    pub fn set_cpu_usage(&mut self, seconds: Option<f32>) {
        self.info.cpu_usage = seconds;
    }

    /// Always `None`: the shell draws egui's output itself.
    pub fn wgpu_render_state(&self) -> Option<&egui_wgpu::RenderState> {
        None
    }

    pub fn storage(&self) -> Option<&dyn Storage> {
        None
    }

    pub fn storage_mut(&mut self) -> Option<&mut (dyn Storage + 'static)> {
        None
    }
}
