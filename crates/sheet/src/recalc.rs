//! Iterative scheduling for spreadsheet dependencies.

/// Partition cells into strongly connected groups in dependency-first order.
///
/// Each row lists the zero-based cells read by a formula. Missing rows (out-of-grid
/// references) are ignored. Returns the group of each cell and the size of each group.
/// A singleton can still read itself, so callers should check self-references separately.
///
/// Uses a path-based search with explicit frames. Each vertex enters the active path
/// once and each edge is inspected once, even in a deeply nested circular workbook.
pub fn components(reads: &[Vec<usize>]) -> (Vec<usize>, Vec<usize>) {
    const UNSET: usize = usize::MAX;
    let mut group = vec![UNSET; reads.len()];
    let mut position = vec![UNSET; reads.len()];
    let mut sizes = Vec::new();
    let mut active = Vec::new();
    let mut boundaries = Vec::new();
    let mut frames = Vec::new();

    for start in 0..reads.len() {
        if group[start] != UNSET {
            continue;
        }
        frames.push((start, reads[start].iter()));
        while let Some((cell, neighbors)) = frames.last_mut() {
            let current = *cell;
            if position[current] == UNSET {
                position[current] = active.len();
                boundaries.push(active.len());
                active.push(current);
            }
            if let Some(&next) = neighbors.next() {
                if next >= reads.len() || group[next] != UNSET {
                    continue;
                }
                if position[next] == UNSET {
                    frames.push((next, reads[next].iter()));
                } else {
                    // A return edge unites every open group after the target's group.
                    while boundaries.last().is_some_and(|&offset| offset > position[next]) {
                        boundaries.pop();
                    }
                }
            } else {
                frames.pop();
                let offset = position[current];
                if boundaries.last() == Some(&offset) {
                    boundaries.pop();
                    let count = active.len() - offset;
                    for member in active.drain(offset..) {
                        group[member] = sizes.len();
                    }
                    sizes.push(count);
                }
            }
        }
    }
    (group, sizes)
}

#[cfg(test)]
mod tests {
    use super::components;

    #[test]
    fn completes_dependencies_before_consumers() {
        let edges = [vec![1, 2, 1], vec![3], vec![1], vec![1], vec![4], vec![usize::MAX]];
        assert_eq!(components(&edges), (vec![2, 0, 1, 0, 3, 4], vec![2, 1, 1, 1, 1]));
        assert_eq!(components(&[]), (vec![], vec![]));
    }

    #[test]
    fn merges_paths_through_a_previous_sibling() {
        let edges = [vec![1, 2], vec![0], vec![3], vec![1, 4], vec![]];
        assert_eq!(components(&edges), (vec![1, 1, 1, 1, 0], vec![1, 4]));
    }

    #[test]
    fn deep_chain_does_not_use_the_call_stack() {
        let n = 100_000;
        let mut chain: Vec<_> = (1..=n).map(|i| vec![i]).collect();
        chain[n - 1].clear();
        let (groups, sizes) = components(&chain);
        assert!(groups.into_iter().eq((0..n).rev()));
        assert_eq!(sizes, vec![1; n]);
        chain[n - 1].push(0);
        assert_eq!(components(&chain), (vec![0; n], vec![n]));
    }
}
