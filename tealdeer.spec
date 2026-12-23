%global debug_package %{nil}

Name:    tealdeer
Version: 1.9.1
Release: 1%{?dist}
Summary: Fetch and show tldr help pages for many CLI commands

# tealdeer itself is MIT OR Apache-2.0. The rest covers the crates linked into
# the binary; CDLA-Permissive-2.0 is the bundled Mozilla CA list.
License: (MIT OR Apache-2.0) AND Apache-2.0 AND BSD-3-Clause AND CDLA-Permissive-2.0 AND ISC AND MIT AND Zlib
URL:     https://github.com/tealdeer-rs/tealdeer
Source:  %{url}/releases/download/v%{version}/%{name}-linux-x86_64-musl
Source1: %{url}/releases/download/v%{version}/completions_bash
Source2: %{url}/releases/download/v%{version}/completions_zsh
Source3: %{url}/releases/download/v%{version}/completions_fish
Source4: %{url}/releases/download/v%{version}/LICENSE-APACHE.txt
Source5: %{url}/releases/download/v%{version}/LICENSE-MIT.txt
Source6: https://raw.githubusercontent.com/tealdeer-rs/tealdeer/v%{version}/README.md

ExclusiveArch: x86_64

# The binary has its own CA list. The system one is only read when the user sets
# tls_backend = "rustls-with-native-roots".
Recommends: ca-certificates
# Fedora's Python client also installs /usr/bin/tldr and its completions
Conflicts: tldr

%description
tealdeer is a fast tldr client written in Rust. It shows short, example-based
help pages for command line tools and caches them for offline use.

Run "tldr --update" once to download the pages.

%prep
# The sources are plain files, so there is no archive to unpack
%setup -q -c -T
cp -p %{SOURCE4} %{SOURCE5} %{SOURCE6} .

%build
# Prebuilt binary, nothing to build

%install
install -p -D -m 0755 %{SOURCE0} %{buildroot}%{_bindir}/tldr

# Shell completions
install -pvD -m 0644 %{SOURCE1} %{buildroot}%{bash_completions_dir}/tldr
install -pvD -m 0644 %{SOURCE2} %{buildroot}%{zsh_completions_dir}/_tldr
install -pvD -m 0644 %{SOURCE3} %{buildroot}%{fish_completions_dir}/tldr.fish

%check
%{buildroot}%{_bindir}/tldr --version | grep -Fx "%{name} %{version}"

%files
%license LICENSE-APACHE.txt LICENSE-MIT.txt
%doc README.md
%{_bindir}/tldr
%{bash_completions_dir}/tldr
%{zsh_completions_dir}/_tldr
%{fish_completions_dir}/tldr.fish

%changelog
%autochangelog
