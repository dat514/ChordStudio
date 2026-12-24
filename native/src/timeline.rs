use serde_json::Value;
#[derive(Debug, Clone, PartialEq)]
pub struct Beat { pub start: f64, pub end: f64, pub chord: String, pub bar: Value, pub downbeat: bool }
pub fn groups(a: &Value) -> Vec<Beat> {
    let step = 60.0 / a["bpm"].as_f64().unwrap_or(120.0).max(1.0) / a["subdivision"].as_f64().unwrap_or(1.0).max(1.0);
    let factor = if step < 0.4 { (2_f64.powf((0.4 / step).log2().ceil()) as usize).min(8) } else { 1 };
    let mut out: Vec<Beat> = vec![];
    let mut count = 0;
    for cell in a["cells"].as_array().into_iter().flatten() {
        let b = Beat { start: cell["start"].as_f64().unwrap_or(0.0), end: cell["end"].as_f64().unwrap_or(0.0), chord: cell["chord"].as_str().unwrap_or("N").to_owned(), bar: cell["bar"].clone(), downbeat: cell["downbeat"].as_bool().unwrap_or(false) };
        if let Some(prev) = out.last_mut() {
            if count < factor && !b.downbeat && prev.bar == b.bar && prev.chord == b.chord && (prev.end - b.start).abs() < 0.025 {
                prev.end = b.end; count += 1; continue;
            }
        }
        out.push(b); count = 1;
    }
    out
}
pub fn active(beats: &[Beat], time: f64) -> Option<usize> {
    let i = beats.partition_point(|b| b.start <= time).checked_sub(1)?;
    (time < beats[i].end).then_some(i)
}
pub fn note_name(n: i64, fl: bool) -> String {
    const N: [&str; 12] = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
    format!("{}{}", N[n.rem_euclid(12) as usize], n.div_euclid(12) - if fl { 0 } else { 1 })
}
#[cfg(test)] mod tests {
    use super::*;
    use serde_json::json;
    #[test] fn grouping_preserves_change() {
        let a=json!({"bpm":184,"subdivision":1,"cells":[{"start":0.,"end":0.326,"chord":"C","bar":1,"downbeat":true},{"start":0.326,"end":0.652,"chord":"C","bar":1},{"start":0.652,"end":0.978,"chord":"G","bar":1},{"start":0.978,"end":1.304,"chord":"C","bar":1}]});
        let b=groups(&a); assert_eq!(b.len(),3); assert_eq!(b[0].end,0.652); assert_eq!(active(&b,0.7),Some(1)); assert_eq!(active(&b,1.304),None);
    }
    #[test] fn octave_names() { assert_eq!(note_name(60,false),"C4"); assert_eq!(note_name(60,true),"C5"); }
}
