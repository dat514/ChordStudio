use serde_json::Value;
use std::{ffi::OsString, io::{BufRead, BufReader}, path::PathBuf, process::{Command, Stdio}, sync::mpsc::Sender, thread};

#[derive(Clone)]
pub struct Backend { pub python: PathBuf, pub script: PathBuf }
pub enum Message { Progress(u64, String), Finished(Result<Value, String>) }
impl Backend {
    pub fn discover() -> Result<Self, String> {
        let exe = std::env::current_exe().map_err(|e| e.to_string())?;
        let parent = exe.parent().ok_or("No executable directory")?;
        let mut roots = vec![parent.join("backend"), parent.join("../Resources/backend"), std::env::current_dir().unwrap_or_default(), PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("..")];
        if let Some(p) = std::env::var_os("CHORDSTUDIO_BACKEND") { roots.insert(0, PathBuf::from(p)); }
        let root = roots.into_iter().find(|p| p.join("native_bridge.py").is_file()).ok_or("Backend missing. Extract the entire native package or set CHORDSTUDIO_BACKEND.")?;
        let mut candidates = vec![];
        if let Some(p) = std::env::var_os("CHORDSTUDIO_PYTHON") { candidates.push(PathBuf::from(p)); }
        for base in [root.join("../runtime"), root.join("runtime"), root.join(".venv")] {
            if cfg!(windows) { candidates.push(base.join("python.exe")); candidates.push(base.join("Scripts/python.exe")); }
            else { candidates.push(base.join("bin/python3")); candidates.push(base.join("bin/python")); }
        }
        let python = candidates.into_iter().find(|p| p.is_file()).ok_or("Private Python runtime missing. For development, set CHORDSTUDIO_PYTHON to an absolute Python executable path.")?;
        Ok(Self { python, script: root.join("native_bridge.py") })
    }
    fn command(&self, args: &[OsString]) -> Command {
        let mut cmd = Command::new(&self.python);
        cmd.arg("-u").arg(&self.script).args(args).env("PYTHONNOUSERSITE", "1").env("PYTHONIOENCODING", "utf-8").env_remove("PYTHONHOME").env_remove("PYTHONPATH");
        #[cfg(windows)] { use std::os::windows::process::CommandExt; cmd.creation_flags(0x08000000); }
        cmd
    }
    pub fn run(&self, args: Vec<OsString>, tx: Sender<Message>) {
        let this = self.clone();
        thread::spawn(move || {
            let result = (|| -> Result<Value, String> {
                let mut p = this.command(&args).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().map_err(|e| e.to_string())?;
                let err = p.stderr.take().ok_or("Missing diagnostic pipe")?;
                let t = tx.clone();
                let reader = thread::spawn(move || {
                    let mut last = String::new();
                    for line in BufReader::new(err).lines().map_while(Result::ok) {
                        if let Some(body) = line.strip_prefix("CS_PROGRESS ") {
                            if let Ok(v) = serde_json::from_str::<Value>(body) {
                                let _ = t.send(Message::Progress(v["percent"].as_u64().unwrap_or(0), v["message"].as_str().unwrap_or("").to_owned()));
                            }
                        } else { last = line; }
                    }
                    last
                });
                let output = p.wait_with_output().map_err(|e| e.to_string())?;
                let last = reader.join().unwrap_or_default();
                let v: Value = serde_json::from_slice(&output.stdout).map_err(|e| format!("Invalid backend response: {e}; {last}"))?;
                if let Some(e) = v["error"].as_str() { return Err(e.to_owned()); }
                if !output.status.success() { return Err(format!("Backend stopped: {}", output.status)); }
                Ok(v)
            })();
            let _ = tx.send(Message::Finished(result));
        });
    }
    pub fn classic(&self) -> Result<(), String> {
        self.command(&["classic".into()]).status().map_err(|e| e.to_string()).and_then(|s| if s.success() { Ok(()) } else { Err(format!("Classic workspace stopped: {s}")) })
    }
    pub fn smoke(&self) -> Result<(), String> {
        let output = self.command(&["self-test".into()]).output().map_err(|e| e.to_string())?;
        if !output.status.success() { return Err(String::from_utf8_lossy(&output.stdout).into_owned()); }
        let result: Value = serde_json::from_slice(&output.stdout).map_err(|e| e.to_string())?;
        if result["ok"] != true { return Err("Runtime smoke test failed".into()); }
        println!("{result}"); Ok(())
    }
}
