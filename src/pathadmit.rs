//! FIX-04: bounded local path admission (portable_io equivalent).
//! Not an OS sandbox; it rejects lexical escapes, links, and non-regular files.

use crate::verdict::Verdict;
use std::fs;
use std::io::Read;
use std::path::Path;

/// Lexical check of a relative POSIX-style name. Returns its components.
pub fn checked_relative(name: &str) -> Result<Vec<&str>, Verdict> {
    if name.is_empty() || name.contains('\\') || name.contains(':') || name.contains('\0') {
        return Err(Verdict::deny("HOLD_PATH_SYNTAX"));
    }
    let parts: Vec<&str> = name.split('/').collect();
    if parts.iter().any(|p| p.is_empty() || *p == "." || *p == "..") {
        return Err(Verdict::deny("HOLD_PATH_TRAVERSAL"));
    }
    Ok(parts)
}

fn is_link(meta: &fs::Metadata) -> bool {
    if meta.file_type().is_symlink() {
        return true;
    }
    #[cfg(windows)]
    {
        use std::os::windows::fs::MetadataExt;
        if meta.file_attributes() & 0x400 != 0 {
            return true;
        }
    }
    false
}

#[cfg(unix)]
fn multi_linked(meta: &fs::Metadata) -> bool {
    use std::os::unix::fs::MetadataExt;
    meta.nlink() != 1
}

#[cfg(not(unix))]
fn multi_linked(_meta: &fs::Metadata) -> bool {
    false
}

/// Read a regular file below `root`, rejecting links, escapes and oversize files.
pub fn safe_read(root: &Path, relative: &str, max_bytes: u64) -> Result<Vec<u8>, Verdict> {
    let comps = checked_relative(relative)?;
    let root_meta =
        fs::symlink_metadata(root).map_err(|_| Verdict::deny("HOLD_INPUT_NOT_FOUND"))?;
    if is_link(&root_meta) {
        return Err(Verdict::deny("HOLD_ROOT_LINK"));
    }
    if !root_meta.is_dir() {
        return Err(Verdict::deny("HOLD_ROOT_NOT_DIR"));
    }
    let mut p = root.to_path_buf();
    let mut last = root_meta;
    for c in &comps {
        p.push(c);
        last = fs::symlink_metadata(&p).map_err(|_| Verdict::deny("HOLD_INPUT_NOT_FOUND"))?;
        if is_link(&last) {
            return Err(Verdict::deny("HOLD_PATH_LINK_OR_REPARSE"));
        }
    }
    if !last.is_file() || multi_linked(&last) {
        return Err(Verdict::deny("HOLD_NONREGULAR_OR_HARDLINK"));
    }
    if last.len() > max_bytes {
        return Err(Verdict::deny("HOLD_FILE_SIZE_LIMIT"));
    }
    let canon_root =
        fs::canonicalize(root).map_err(|_| Verdict::deny("HOLD_INPUT_NOT_FOUND"))?;
    let canon_p = fs::canonicalize(&p).map_err(|_| Verdict::deny("HOLD_INPUT_NOT_FOUND"))?;
    if !canon_p.starts_with(&canon_root) {
        return Err(Verdict::deny("HOLD_PATH_ESCAPE"));
    }
    let file = fs::File::open(&p).map_err(|_| Verdict::deny("HOLD_OPEN_FAILED"))?;
    let mut buf = Vec::new();
    file.take(max_bytes.saturating_add(1))
        .read_to_end(&mut buf)
        .map_err(|_| Verdict::deny("HOLD_READ_FAILED"))?;
    if u64::try_from(buf.len()).map_or(true, |n| n > max_bytes) {
        return Err(Verdict::deny("HOLD_FILE_CHANGED_OR_LIMIT"));
    }
    Ok(buf)
}
