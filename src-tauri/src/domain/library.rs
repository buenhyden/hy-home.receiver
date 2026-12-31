//! Sends a file or an address to the wiki after a person saw it, and lists what was sent.
//!
//! The window names a project and an address only. The app opens the dialog for the file and the
//! question, so the code of the window can neither choose a file nor say yes.

use super::screen::only;
use super::wiki::{Reader, link, shown};
use std::fs::File;
use std::io::Read;
use std::path::{Path, PathBuf};
use wiki::check;
use wiki::library::{LARGEST, check_file};
use wiki::types::{Library, Sent};

impl Reader {
    pub fn takers(&self) -> Result<Vec<String>, &'static str> {
        self.sender()?.takers()
    }

    pub fn library(&self, project: &str) -> Result<Library, &'static str> {
        self.sender()?.library(project)
    }

    /// `pick` lets the person choose a file, and `accepts` shows it before it leaves.
    pub fn send_file(
        &self,
        project: &str,
        pick: impl FnOnce() -> Result<Option<PathBuf>, &'static str>,
        accepts: impl FnOnce(&str) -> bool,
    ) -> Result<Sent, &'static str> {
        let _one = only(&self.sending).ok_or("SENDING")?;
        self.takes(project)?;
        let path = pick()?.ok_or("CANCELLED")?;
        let name = path.file_name().and_then(|name| name.to_str());
        let name = name.ok_or("FILE_NAME")?;
        let pdf = read(&path)?;
        check_file(name, &pdf)?;
        self.ask(accepts, &about_a_file(name, pdf.len(), project))?;
        // Read again: the settings and the token may have changed while the question was open.
        self.sender()?.send_file(project, name, &pdf)
    }

    pub fn send_link(
        &self,
        project: &str,
        address: &str,
        accepts: impl FnOnce(&str) -> bool,
    ) -> Result<Sent, &'static str> {
        let _one = only(&self.sending).ok_or("SENDING")?;
        let mut address = link(address).ok_or("LINK_REFUSED")?;
        // The wiki drops this part, so the person need not judge it.
        address.set_fragment(None);
        self.takes(project)?;
        let server = address.origin().ascii_serialization();
        let secret = if address.query().is_some() {
            "\n\n주소의 ? 뒤에 값이 있습니다. 비밀 열쇠나 서명이면 보내지 마세요."
        } else {
            ""
        };
        let text = format!(
            "이 주소를 위키의 프로젝트로 보냅니다. 위키가 이 주소를 열어 글을 보관합니다.\n\
            같은 주소를 전에 보냈으면 보관한 글이 바뀔 수 있습니다.{secret}\n\n\
            맞으면 확인을, 아니면 취소를 누르세요.\n\n\
            프로젝트:\n{}\n\n서버:\n{server}\n\n주소:\n{address}",
            shown(project)
        );
        self.ask(accepts, &text)?;
        self.sender()?.send_link(project, address.as_str())
    }

    fn takes(&self, project: &str) -> Result<(), &'static str> {
        let takers = self.takers()?;
        let takes = takers.iter().any(|taker| taker == project);
        takes.then_some(()).ok_or("DENIED")
    }
}

/// The long one stands last, because a dialog that is too tall loses its end.
fn about_a_file(name: &str, size: usize, project: &str) -> String {
    format!(
        "이 파일을 위키의 프로젝트로 보냅니다.\n\
        고친 판을 보내도 앞서 보낸 옛 판은 위키에 남습니다.\n\n\
        맞으면 확인을, 아니면 취소를 누르세요.\n\n\
        프로젝트:\n{}\n\n크기:\n{}KB\n\n파일:\n{}",
        shown(project),
        size.div_ceil(1000),
        shown(name)
    )
}

/// The file, or its start when it is too large to be sent.
fn read(path: &Path) -> Result<Vec<u8>, &'static str> {
    let path = check::local(path)?;
    let mut pdf = Vec::new();
    let file = File::open(path).or(Err("FILE_UNREADABLE"))?;
    let read = file.take(LARGEST as u64 + 1).read_to_end(&mut pdf);
    read.or(Err("FILE_UNREADABLE"))?;
    Ok(pdf)
}
