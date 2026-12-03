# egui 0.37.0 with a subtler rubber band

This is the published `egui` 0.37.0 crate (MIT OR Apache-2.0, Emil Ernerfeldt, Rerun and the egui
contributors) with one change: four constants in `src/containers/scroll_physics.rs` that set how far a
trackpad or touch drag can stretch a scroll area past its edge. Upstream allows a third of the viewport;
here it is 7% (15% for touch). Nothing else differs. Apps depend on it through `[patch.crates-io]`.
