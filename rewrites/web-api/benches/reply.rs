// SPDX-License-Identifier: MIT OR Apache-2.0
//! Reply shaping of a screenshot reply that carries a 4 MiB PNG.

#[path = "../../support/bench.rs"]
mod bench;

fn main() {
    #[cfg(not(target_arch = "wasm32"))]
    {
        let reply = serde_json::json!({"ok": true, "result": {"png": "A".repeat(4 << 20), "width": 1920}});
        // The clone is part of each iteration in both the old and the new numbers.
        bench::run("reply/clone only, 4 MiB", || reply.clone());
        bench::run("reply/screenshot_data, 4 MiB", || nodalia_web_api::reply::screenshot_data(reply.clone()));
    }
}
