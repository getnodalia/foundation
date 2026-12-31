//! Schema changes apply to the whole manifest before the host decodes layers.
use super::{COMPOSITE, Error, Limits, Manifest, THUMB, parse_manifest};
use serde::de::DeserializeOwned;
use serde_json::Value;

/// Upgrade one revision in place. Slot zero converts revision 1 to 2.
pub type Step<E = Error> = fn(&mut Value) -> Result<(), E>;

fn version(input: &Value) -> Result<u32, Error> {
    let number = input.get("format_version").and_then(Value::as_u64).ok_or_else(|| Error::Corrupt("manifest has no format_version".into()))?;
    match u32::try_from(number) {
        Ok(0) => Err(Error::Corrupt("format_version 0 is invalid".into())),
        Ok(n) => Ok(n),
        Err(_) => Err(Error::Corrupt("format_version out of range".into())),
    }
}

/// Upgrade through the requested revision and return the starting revision.
/// On error the caller can inspect the state left by the last attempted step.
pub fn migrate<E: From<Error>>(input: &mut Value, steps: &[Step<E>], target: u32) -> Result<u32, E> {
    let found = version(input)?;
    if found > target {
        let generator = input.get("generator").and_then(Value::as_str).map(str::to_owned);
        return Err(Error::TooNew { found, supported: target, generator }.into());
    }
    for from in found..target {
        let upgrade = steps.get((from - 1) as usize).ok_or_else(|| Error::Unsupported(format!("no migration from format {from}")))?;
        upgrade(input)?;
        let fields = input.as_object_mut().ok_or_else(|| Error::Corrupt("a migration step left the manifest without an object".into()))?;
        if let Some(slot) = fields.get_mut("format_version") {
            *slot = (from + 1).into();
        } else {
            fields.insert("format_version".into(), (from + 1).into());
        }
    }
    Ok(found)
}

fn required<T>(field: &'static str, value: Option<T>) -> Result<T, Error> {
    value.ok_or_else(|| Error::Json(serde::de::Error::missing_field(field)))
}

fn preview(member: &str, path: Option<String>, expected: &str) -> Result<Option<String>, Error> {
    if let Some(actual) = &path
        && actual != expected
    {
        return Err(Error::Corrupt(format!("`{member}` names {actual:?}, not {expected:?}")));
    }
    Ok(path)
}

/// Decode a Serde model after applying all requested upgrades.
pub fn read_manifest<D: DeserializeOwned, E: From<Error>>(bytes: &[u8], limits: &Limits, steps: &[Step<E>], target: u32) -> Result<Manifest<D>, E> {
    read_manifest_with(bytes, limits, steps, target, |value| Ok(serde_json::from_value(value).map_err(Error::from)?))
}

/// Give the caller ownership of the document subtree exactly once when present.
/// A host can supply its own decoder and propagate its errors unchanged.
pub fn read_manifest_with<D, E: From<Error>>(
    bytes: &[u8],
    limits: &Limits,
    steps: &[Step<E>],
    target: u32,
    decode: impl FnOnce(Value) -> Result<D, E>,
) -> Result<Manifest<D>, E> {
    let mut root = parse_manifest(bytes, limits)?;
    migrate(&mut root, steps, target)?;
    let Value::Object(fields) = root else {
        return Err(Error::Corrupt("manifest has no format_version".into()).into());
    };

    // Iterate in Serde's map order so competing type errors are reported in
    // the same order as in a derived struct. Missing fields are checked last.
    let mut pending = Some(decode);
    let mut model = None;
    let mut generator = None;
    let mut thumbnail = None;
    let mut composite = None;
    for (name, value) in fields {
        match name.as_str() {
            "document" => model = Some(required("document", pending.take())?(value)?),
            "generator" => generator = Some(serde_json::from_value::<String>(value).map_err(Error::from)?),
            "thumbnail" => thumbnail = serde_json::from_value(value).map_err(Error::from)?,
            "composite" => composite = serde_json::from_value(value).map_err(Error::from)?,
            _ => {}
        }
    }
    Ok(Manifest {
        format_version: target,
        generator: required("generator", generator)?,
        document: required("document", model)?,
        thumbnail: preview("thumbnail", thumbnail, THUMB)?,
        composite: preview("composite", composite, COMPOSITE)?,
    })
}
