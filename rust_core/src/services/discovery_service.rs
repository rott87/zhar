//! Simple in-memory service discovery implementation.
//!
//! This module provides lightweight helpers used by the Rust services layer.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;

/// Metadata describing a node in the ЖАР cluster.
#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct NodeMetadata {
    pub node_id: String,
    pub address: String,
    pub tags: HashMap<String, String>,
    pub capacity: Option<u32>,
}

/// Strategy for selecting nodes.
#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub enum ClusterSelector {
    Any,
    WithTag,
}

/// Minimal discovery service for local development.
#[derive(Debug, Default)]
pub struct DiscoveryService {
    nodes: Vec<NodeMetadata>,
}

impl DiscoveryService {
    pub fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    pub fn register_node(&mut self, metadata: NodeMetadata) {
        self.nodes.push(metadata);
    }

    pub fn nodes(&self) -> &[NodeMetadata] {
        &self.nodes
    }

    pub fn find_node(&self, selector: ClusterSelector, tag: Option<(&str, &str)>) -> Option<&NodeMetadata> {
        match selector {
            ClusterSelector::Any => self.nodes.first(),
            ClusterSelector::WithTag => {
                let (key, value) = tag?;
                self.nodes
                    .iter()
                    .find(|node| node.tags.get(key).map(|v| v == value).unwrap_or(false))
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_discovery_service() {
        let mut service = DiscoveryService::new();
        let mut metadata = NodeMetadata::default();
        metadata.node_id = "node-1".to_string();
        metadata.address = "127.0.0.1:9000".to_string();
        metadata.tags.insert("role".into(), "primary".into());

        service.register_node(metadata);
        assert!(service.find_node(ClusterSelector::Any, None).is_some());
        assert!(service
            .find_node(ClusterSelector::WithTag, Some(("role", "primary")))
            .is_some());
    }
}











