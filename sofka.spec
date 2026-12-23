%global debug_package %{nil}

Name:    sofka
Version: 0.44.1
Release: 1%{?dist}
Summary: A Kubernetes TUI, reimagined in Rust

# sofka itself is MIT OR Apache-2.0. The rest covers the crates linked into the
# binary, as listed in THIRD-PARTY-LICENSES.txt.
License: (MIT OR Apache-2.0) AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT AND MPL-2.0 AND Unicode-3.0 AND Zlib
URL:     https://github.com/nklmilojevic/sofka
Source:  %{url}/releases/download/v%{version}/%{name}-v%{version}-x86_64-unknown-linux-gnu.tar.gz
Source1: https://raw.githubusercontent.com/nklmilojevic/sofka/v%{version}/README.md

ExclusiveArch: x86_64

# TLS roots are read from the system trust store
Requires: ca-certificates
# Describe, shell, debug and file copy run kubectl
Recommends: /usr/bin/kubectl

%description
sofka is a terminal UI for Kubernetes, in the style of k9s. It is built on
kube-rs and ratatui. Use it to browse, filter, edit and debug the resources
in your clusters.

%prep
# The archive has no top-level directory, so create one
%autosetup -c
cp -p %{SOURCE1} README.md

%build
./%{name} completion bash > %{name}.bash
./%{name} completion zsh > _%{name}
./%{name} completion fish > %{name}.fish

%install
install -p -D -m 0755 %{name} %{buildroot}%{_bindir}/%{name}

# Shell completions
install -pvD -m 0644 %{name}.bash %{buildroot}%{bash_completions_dir}/%{name}
install -pvD -m 0644 _%{name} %{buildroot}%{zsh_completions_dir}/_%{name}
install -pvD -m 0644 %{name}.fish %{buildroot}%{fish_completions_dir}/%{name}.fish

%check
%{buildroot}%{_bindir}/%{name} --version | grep -Fx "%{name} %{version}"

%files
%license LICENSE-APACHE LICENSE-MIT RUST-LICENSES.html THIRD-PARTY-LICENSES.txt THIRD-PARTY-SOURCES
%doc README.md
%{_bindir}/%{name}
%{bash_completions_dir}/%{name}
%{zsh_completions_dir}/_%{name}
%{fish_completions_dir}/%{name}.fish

%changelog
%autochangelog
