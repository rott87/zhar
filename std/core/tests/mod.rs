//! Unit tests за core модула

#![allow(non_snake_case)]

#[cfg(test)]
#[path = "основен_tests.rs"]
mod osnoven_tests;

#[cfg(test)]
#[path = "типове_tests.rs"]
mod tipove_tests;

#[cfg(test)]
#[path = "рефлексия_tests.rs"]
mod refleksiya_tests;

#[cfg(test)]
#[path = "универсални_tests.rs"]
mod universali_tests;
