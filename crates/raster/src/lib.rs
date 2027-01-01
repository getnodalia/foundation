//! Raster decoding, encoding, adaptive PNG filtering and image metadata for document layout.
//! Scales and fallback sizes are application policy.

pub mod blur;
pub mod bmp;
pub mod decode;
pub mod encode;
pub mod filters;
pub mod jpeg;
pub mod png;
pub mod qoi;
pub mod reduce;
pub mod resolution;
