use crate::{EXTENSION, Error, Image, LEGACY_EXTENSION, ReadError, Tail, VERSION, check};
use serde::de::{self, IgnoredAny, MapAccess, SeqAccess, Visitor};
use serde::{Deserialize, Deserializer, Serialize};
use std::collections::BTreeMap;
use std::marker::PhantomData;

type Assets = BTreeMap<String, Image>;

/// A complete serializable envelope. The declaration order is also the wire order.
#[derive(Clone, Debug, PartialEq, Serialize)]
#[non_exhaustive]
pub struct File<D> {
    /// Signature stored inside the JSON.
    pub format: String,
    /// Container revision, independent of the model revision.
    pub version: u32,
    /// Application name and version.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub generator: Option<String>,
    /// Optional thumbnail.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub preview: Option<Image>,
    /// Colour profiles indexed by name.
    #[serde(skip_serializing_if = "BTreeMap::is_empty")]
    pub profiles: Assets,
    /// Optional companion PDF.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub pdf: Option<Image>,
    /// The caller's document representation.
    pub document: D,
    /// Resources indexed by document key.
    pub images: Assets,
}

/// Editable fields. Preview and PDF data can be skipped entirely.
#[derive(Debug, Clone, PartialEq)]
#[non_exhaustive]
pub struct Contents<D> {
    /// Internal signature.
    pub format: String,
    /// Container revision.
    pub version: u32,
    /// Document model.
    pub document: D,
    /// Image resources.
    pub images: Assets,
    /// Colour profiles.
    pub profiles: Assets,
}

/// Select only previews and PDFs. Invalid optional entries are treated as absent.
#[derive(Default, Debug, Clone, PartialEq, Eq, Deserialize)]
#[non_exhaustive]
pub struct Head {
    /// Thumbnail if available.
    #[serde(default, deserialize_with = "optional")]
    pub preview: Option<Image>,
    /// Embedded PDF if available.
    #[serde(default, deserialize_with = "optional")]
    pub pdf: Option<Image>,
}

#[derive(Deserialize)]
#[serde(untagged)]
enum Hint<T> {
    Known(T),
    Unknown(IgnoredAny),
}
fn optional<'de, D: Deserializer<'de>, T: Deserialize<'de>>(input: D) -> Result<Option<T>, D::Error> {
    Ok(Hint::deserialize(input)?.into_option())
}
impl<T> Hint<T> {
    fn into_option(self) -> Option<T> {
        if let Self::Known(item) = self { Some(item) } else { None }
    }
}

impl<D> File<D> {
    /// Start a writable file at the current revision.
    pub fn new(document: D) -> Self {
        Self {
            document,
            version: VERSION,
            format: EXTENSION.to_owned(),
            images: Assets::new(),
            profiles: Assets::new(),
            generator: None,
            pdf: None,
            preview: None,
        }
    }
    /// Validate the revision and signature.
    pub fn check(&self) -> Result<(), Error> {
        check(&self.format, self.version)
    }
    /// Identify files using the earliest signature.
    pub fn is_legacy(&self) -> bool {
        self.format == LEGACY_EXTENSION
    }
    /// Plan binary resources for this revision.
    pub fn tail<'a>(&self) -> Tail<'a> {
        Tail::new(self.version)
    }
    /// Deserialize all fields from uncompressed JSON, excluding the binary tail.
    pub fn read<'de>(json: &'de [u8]) -> Result<Self, ReadError>
    where
        D: Deserialize<'de>,
    {
        let (body, meta) = parse(json, Mode::Complete)?;
        Ok(Self {
            document: body.document,
            format: body.format,
            version: body.version,
            images: body.images,
            profiles: body.profiles,
            generator: meta.generator,
            preview: meta.preview,
            pdf: meta.pdf,
        })
    }
}

impl<D> Contents<D> {
    /// Read only the model and its assets. Optional output settings are ignored.
    pub fn read<'de>(json: &'de [u8]) -> Result<Self, ReadError>
    where
        D: Deserialize<'de>,
    {
        parse(json, Mode::Model).map(|pair| pair.0)
    }
    /// Read the model once. An explicit setting takes precedence over PDF presence.
    pub fn read_with_pdf_preference<'de>(json: &'de [u8]) -> Result<(Self, bool), ReadError>
    where
        D: Deserialize<'de>,
    {
        let (body, meta) = parse(json, Mode::Preference)?;
        Ok((body, meta.explicit.unwrap_or(meta.has_pdf)))
    }
    /// True for the older internal name.
    pub fn is_legacy(&self) -> bool {
        self.format == LEGACY_EXTENSION
    }
}

#[derive(Default)]
struct Metadata {
    generator: Option<String>,
    preview: Option<Image>,
    pdf: Option<Image>,
    explicit: Option<bool>,
    has_pdf: bool,
}

#[derive(Deserialize)]
#[serde(field_identifier, rename_all = "camelCase")]
enum Field {
    Format,
    Version,
    Document,
    Images,
    Profiles,
    Generator,
    Preview,
    Pdf,
    PdfCompatible,
    #[serde(other)]
    Other,
}

#[derive(Clone, Copy)]
enum Mode {
    Complete,
    Model,
    Preference,
}

struct ReadModel<D>(Mode, PhantomData<D>);

fn parse<'de, D: Deserialize<'de>>(input: &'de [u8], mode: Mode) -> Result<(Contents<D>, Metadata), ReadError> {
    let mut decoder = serde_json::Deserializer::from_slice(input);
    let parsed = decoder.deserialize_struct("File", &[], ReadModel::<D>(mode, PhantomData))?;
    decoder.end()?;
    check(&parsed.0.format, parsed.0.version)?;
    Ok(parsed)
}

impl<'de, D: Deserialize<'de>> Visitor<'de> for ReadModel<D> {
    type Value = (Contents<D>, Metadata);
    fn expecting(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("struct File")
    }
    fn visit_seq<S: SeqAccess<'de>>(self, mut seq: S) -> Result<Self::Value, S::Error> {
        // The historical tuple order is different from the serialized object.
        let format = seq.next_element()?.ok_or_else(|| de::Error::invalid_length(0, &self))?;
        let version = seq.next_element()?.ok_or_else(|| de::Error::invalid_length(1, &self))?;
        let document = seq.next_element()?.ok_or_else(|| de::Error::invalid_length(2, &self))?;
        // Never call next_element again after a short sequence.
        let (images, profiles) = match seq.next_element()? {
            None => (Assets::new(), Assets::new()),
            Some(images) => (images, seq.next_element()?.unwrap_or_default()),
        };
        Ok((Contents { document, images, profiles, format, version }, Metadata::default()))
    }
    fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Self::Value, M::Error> {
        let mut signature = None;
        let mut revision = None;
        let mut model = None;
        let mut pictures = None;
        let mut colour = None;
        let mut aux = Metadata::default();

        // Required fields and asset tables must be unique. For optional
        // metadata the last occurrence wins, even if it is null or malformed.
        macro_rules! assign {
            ($slot:ident,$label:literal) => {{
                if $slot.is_some() {
                    return Err(de::Error::duplicate_field($label));
                }
                $slot = Some(map.next_value()?);
            }};
        }
        while let Some(field) = map.next_key::<Field>()? {
            match (field, self.0) {
                (Field::Format, _) => assign!(signature, "format"),
                (Field::Version, _) => assign!(revision, "version"),
                (Field::Document, _) => assign!(model, "document"),
                (Field::Images, _) => assign!(pictures, "images"),
                (Field::Profiles, _) => assign!(colour, "profiles"),
                (Field::Generator, Mode::Complete) => aux.generator = map.next_value::<Hint<String>>()?.into_option(),
                (Field::Preview, Mode::Complete) => aux.preview = map.next_value::<Hint<Image>>()?.into_option(),
                (Field::Pdf, Mode::Complete) => aux.pdf = map.next_value::<Hint<Image>>()?.into_option(),
                (Field::PdfCompatible, Mode::Preference) => aux.explicit = map.next_value()?,
                (Field::Pdf, Mode::Preference) => aux.has_pdf = map.next_value::<Option<IgnoredAny>>()?.is_some(),
                _ => {
                    map.next_value::<IgnoredAny>()?;
                }
            }
        }
        let body = Contents {
            format: signature.ok_or_else(|| de::Error::missing_field("format"))?,
            version: revision.ok_or_else(|| de::Error::missing_field("version"))?,
            document: model.ok_or_else(|| de::Error::missing_field("document"))?,
            profiles: colour.unwrap_or_default(),
            images: pictures.unwrap_or_default(),
        };
        Ok((body, aux))
    }
}
