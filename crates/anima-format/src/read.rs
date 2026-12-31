//! Let the application decode each payload at its original stream position.
use super::Envelope;
use serde::de::{DeserializeSeed, Error, IgnoredAny, MapAccess, Visitor};
use serde::{Deserialize, Deserializer};
use std::fmt;
use std::marker::PhantomData;

/// The host can establish a path lookup context before decoding the model.
pub trait PayloadDecoder<P> {
    /// Application model produced by the decoder.
    type Document;

    /// Read one document using the latest preceding path table.
    fn decode<'de, D>(&mut self, deserializer: D, paths: Option<Vec<P>>) -> Result<Self::Document, D::Error>
    where
        D: Deserializer<'de>;
}

#[derive(Deserialize)]
#[serde(field_identifier, rename_all = "lowercase")]
enum Key {
    Format,
    Version,
    Paths,
    Document,
    #[serde(other)]
    Skip,
}

struct Model<'a, P, D> {
    decoder: &'a mut D,
    paths: Option<Vec<P>>,
}

impl<'de, P, D: PayloadDecoder<P>> DeserializeSeed<'de> for Model<'_, P, D> {
    type Value = D::Document;

    fn deserialize<S: Deserializer<'de>>(self, stream: S) -> Result<Self::Value, S::Error> {
        self.decoder.decode(stream, self.paths)
    }
}

struct Project<'a, P, D>(&'a mut D, PhantomData<P>);

impl<'de, P, D> Visitor<'de> for Project<'_, P, D>
where
    P: Deserialize<'de> + Clone,
    D: PayloadDecoder<P>,
{
    type Value = Envelope<D::Document>;

    fn expecting(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
        out.write_str("an .anicraft envelope object")
    }

    fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Self::Value, M::Error> {
        let mut format = None;
        let mut version = None;
        let mut document = None;
        let mut table: Option<Vec<P>> = None;
        while let Some(key) = map.next_key::<Key>()? {
            match key {
                Key::Format => format = Some(map.next_value()?),
                Key::Version => version = Some(map.next_value()?),
                Key::Paths => table = Some(map.next_value()?),
                Key::Document => {
                    // A later document may reuse the same table. Decode now,
                    // before any later paths can change the reference frame.
                    let model = Model { decoder: &mut *self.0, paths: table.clone() };
                    document = Some(map.next_value_seed(model)?);
                }
                Key::Skip => {
                    map.next_value::<IgnoredAny>()?;
                }
            }
        }
        Ok(Envelope {
            format: format.ok_or_else(|| M::Error::missing_field("format"))?,
            version: version.ok_or_else(|| M::Error::missing_field("version"))?,
            document,
        })
    }
}

/// Read one project in wire order, preserving duplicate field handling and
/// original line numbers for errors inside the caller's document.
pub fn read<'de, P, D>(text: &'de str, decoder: &mut D) -> serde_json::Result<Envelope<D::Document>>
where
    P: Deserialize<'de> + Clone,
    D: PayloadDecoder<P>,
{
    let mut stream = serde_json::Deserializer::from_str(text);
    let envelope = stream.deserialize_map(Project(decoder, PhantomData::<P>))?;
    stream.end()?;
    Ok(envelope)
}
