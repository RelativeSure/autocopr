%global debug_package %{nil}

Name:    zellij
Version: 0.46.2
Release: 2%{?dist}
Summary: A terminal workspace with batteries included

License:    MIT AND Apache-2.0 AND BSD-3-Clause AND OFL-1.1 AND CC-BY-4.0 AND Bitstream-Vera AND Unlicense
URL:        https://github.com/zellij-org/zellij
Source:     %{url}/releases/download/v%{version}/%{name}-x86_64-unknown-linux-musl.tar.gz
# The binary contains fonts for the web client, which have their own licences
Source1:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/LICENSE.md#/%{name}-LICENSE.md
Source2:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/THIRD_PARTY_LICENSES.md#/%{name}-THIRD_PARTY_LICENSES.md
Source3:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/zellij-terminal/assets/fonts/LICENSE.md#/%{name}-LICENSE-fonts.md
Source4:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/zellij-terminal/assets/fonts/LICENSE-NotoColorEmoji.md#/%{name}-LICENSE-NotoColorEmoji.md
Source5:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/zellij-terminal/assets/fonts/LICENSE-NotoSansMonoCJK.md#/%{name}-LICENSE-NotoSansMonoCJK.md
Source6:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/zellij-terminal/assets/fonts/LICENSE-SymbolsNerdFont.md#/%{name}-LICENSE-SymbolsNerdFont.md
Source7:    https://raw.githubusercontent.com/zellij-org/zellij/v%{version}/zellij-terminal/assets/fonts/LICENSE-SymbolsNerdFont-IconSets.md#/%{name}-LICENSE-SymbolsNerdFont-IconSets.md

%description
Zellij is a workspace aimed at developers, ops-oriented people and anyone
who loves the terminal. At its core, it is a terminal multiplexer (similar to
tmux and screen), but this is merely its infrastructure layer. Zellij includes
a layout system, and a plugin system allowing one to create plugins in any
language that compiles to WebAssembly.

%prep
# This source file doesn't have a high level directory, so create one
%autosetup -c
cp %{SOURCE1} LICENSE.md
cp %{SOURCE2} THIRD_PARTY_LICENSES.md
cp %{SOURCE3} LICENSE-fonts.md
cp %{SOURCE4} LICENSE-NotoColorEmoji.md
cp %{SOURCE5} LICENSE-NotoSansMonoCJK.md
cp %{SOURCE6} LICENSE-SymbolsNerdFont.md
cp %{SOURCE7} LICENSE-SymbolsNerdFont-IconSets.md

%build
# Generate shell completions
./%{name} setup --generate-completion bash > %{name}.bash
./%{name} setup --generate-completion zsh > _%{name}
./%{name} setup --generate-completion fish > %{name}.fish

%install
install -p -D %{name} %{buildroot}%{_bindir}/%{name}

# Shell completions
install -pvD -m 0644 %{name}.bash %{buildroot}%{bash_completions_dir}/%{name}
install -pvD -m 0644 _%{name} %{buildroot}%{zsh_completions_dir}/_%{name}
install -pvD -m 0644 %{name}.fish %{buildroot}%{fish_completions_dir}/%{name}.fish

%check
%{buildroot}%{_bindir}/%{name} --version

%files
%license LICENSE*.md THIRD_PARTY_LICENSES.md
%{_bindir}/%{name}
%{bash_completions_dir}/%{name}
%{zsh_completions_dir}/_%{name}
%{fish_completions_dir}/%{name}.fish

%changelog
%autochangelog
