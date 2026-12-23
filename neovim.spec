# Repackages upstream's release binary, so there are no sources to make
# debuginfo from
%global debug_package %{nil}

%global archive nvim-linux-x86_64
%global raw https://raw.githubusercontent.com

Name:    neovim
Version: 0.13.0
Release: 1%{?dist}
Summary: Vim-fork focused on extensibility and agility

# neovim: Apache-2.0 AND Vim
# Linked into the binary or the parsers:
#   LuaJIT, luv's lua-compat-5.3, lpeg, lua-mpack, lua-cjson, klib, libvterm,
#   tree-sitter and most of its parsers: MIT
#   luv, vimdoc and query parsers: Apache-2.0
#   libuv: MIT AND BSD-2-Clause AND ISC
#   unibilium: LGPL-3.0-or-later
#   libxdiff: LGPL-2.1-or-later
#   utf8proc: MIT AND Unicode-DFS-2015
#   ICU headers in tree-sitter: Unicode-DFS-2016
# Runtime files with their own licence header: the rest, plus some of the above.
# Fedora allows OPUBL-1.0 for documentation, which is where it applies here (the
# Vim user manual).
License: Apache-2.0 AND Vim AND MIT AND BSD-2-Clause AND BSD-3-Clause AND ISC AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND GPL-1.0-or-later AND GPL-3.0-or-later AND Unicode-DFS-2015 AND Unicode-DFS-2016 AND Apache-2.0 WITH Swift-exception AND CC-BY-3.0 AND OPUBL-1.0
# The daily updater reads this, so it has to be the GitHub repository
URL:     https://github.com/neovim/neovim
Source0: %{url}/releases/download/v%{version}/%{archive}.tar.gz
# Licence files, docs and translations, which the release archive leaves out
Source1: %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Licences of the statically linked libraries and the parsers. The versions are
# those in cmake.deps/deps.txt for 0.13.0. The updater doesn't change them:
# check that file when neovim adds or replaces a dependency.
Source10: %{raw}/luajit/luajit/b82d612fe6d4d9901e63cb9fb9d7ddd201b03180/COPYRIGHT#/LICENSE.luajit
Source11: %{raw}/libuv/libuv/v1.53.0/LICENSE#/LICENSE.libuv
Source12: %{raw}/libuv/libuv/v1.53.0/LICENSE-extra#/LICENSE-extra.libuv
Source13: %{raw}/lunarmodules/lua-compat-5.3/v0.13/LICENSE#/LICENSE.lua-compat-5.3
Source14: %{raw}/neovim/unibilium/v2.1.4/LICENSE#/LICENSE.unibilium
Source15: %{raw}/neovim/unibilium/v2.1.4/LGPLv3#/LGPLv3.unibilium
Source16: %{raw}/neovim/unibilium/v2.1.4/GPLv3#/GPLv3.unibilium
Source17: %{raw}/juliastrings/utf8proc/v2.12.0/LICENSE.md#/LICENSE.utf8proc.md
Source18: %{raw}/tree-sitter/tree-sitter/v0.27.2/LICENSE#/LICENSE.tree-sitter
Source19: %{raw}/tree-sitter/tree-sitter/v0.27.2/lib/src/unicode/LICENSE#/LICENSE.tree-sitter-icu
Source20: %{raw}/tree-sitter-grammars/tree-sitter-c/v0.24.3/LICENSE#/LICENSE.tree-sitter-c
Source21: %{raw}/tree-sitter-grammars/tree-sitter-diff/v0.2.0/LICENSE#/LICENSE.tree-sitter-diff
Source22: %{raw}/tree-sitter-grammars/tree-sitter-lua/v0.5.0/LICENSE.md#/LICENSE.tree-sitter-lua.md
Source23: %{raw}/tree-sitter-grammars/tree-sitter-vim/v0.8.1/LICENSE#/LICENSE.tree-sitter-vim
Source24: %{raw}/tree-sitter-grammars/tree-sitter-markdown/v0.5.4/LICENSE#/LICENSE.tree-sitter-markdown

ExclusiveArch: x86_64

BuildRequires: desktop-file-utils
BuildRequires: gettext

# Same weak dependencies as Fedora's neovim
Recommends: inotify-tools
Recommends: ripgrep
Recommends: tree-sitter-cli
Recommends: wl-clipboard
Recommends: xsel
Suggests:   (python3-neovim if python3)

# Statically linked. No versions, because the updater wouldn't change them.
Provides: bundled(libuv)
Provides: bundled(libvterm)
Provides: bundled(libxdiff)
Provides: bundled(lua-cjson)
Provides: bundled(lua-compat53)
Provides: bundled(lua-lpeg)
Provides: bundled(lua-luv)
Provides: bundled(lua-mpack)
Provides: bundled(luajit)
Provides: bundled(tree-sitter)
Provides: bundled(unibilium)
Provides: bundled(utf8proc)

%description
Neovim is a refactor - and sometimes redactor - in the tradition of
Vim, which itself derives from Stevie. It is not a rewrite, but a
continuation and extension of Vim. It is built for users who want the
good parts of Vim, without compromise, and more.

This package contains the stable release binary built by the Neovim project.

%prep
%setup -q -c -a 1

mkdir licenses
cp -p %{name}-%{version}/LICENSE.txt licenses/
# Libraries kept in neovim's own tree, such as src/lpeg/LICENSE
find %{name}-%{version}/src -type f \( -name 'LICENSE*' -o -name 'COPYING*' \) |
while read -r file; do
    cp -p "$file" "licenses/$(basename "$file").$(basename "$(dirname "$file")")"
done
cp -p %{SOURCE10} %{SOURCE11} %{SOURCE12} %{SOURCE13} %{SOURCE14} \
    %{SOURCE15} %{SOURCE16} %{SOURCE17} %{SOURCE18} %{SOURCE19} \
    %{SOURCE20} %{SOURCE21} %{SOURCE22} %{SOURCE23} %{SOURCE24} licenses/

cat > sysinit.vim <<'VIM'
" Use Fedora's Python, which python3-neovim is installed for
let g:python3_host_prog = '/usr/bin/python3'
VIM

%build
# Upstream's binary supports translations, but its archive doesn't have them.
# OLD_PO_FILE_INPUT is what upstream's build sets for these files. Skip a file
# that doesn't compile: upstream also leaves out sr.po, which is broken.
mkdir locale
for po in %{name}-%{version}/src/nvim/po/*.po; do
    lang=$(basename "$po" .po)
    if OLD_PO_FILE_INPUT=yes msgfmt -o nvim.mo "$po"; then
        install -pD -m 0644 nvim.mo "locale/$lang/LC_MESSAGES/nvim.mo"
    fi
done

%install
install -pD -m 0755 %{archive}/bin/nvim %{buildroot}%{_bindir}/nvim

# Not %%{_libdir}: nvim looks for its parsers in ../lib/nvim, relative to the
# binary, and doesn't search lib64
install -d %{buildroot}%{_prefix}/lib/nvim/parser
install -p -m 0755 %{archive}/lib/nvim/parser/*.so %{buildroot}%{_prefix}/lib/nvim/parser/

install -d %{buildroot}%{_datadir}/nvim
cp -a %{archive}/share/nvim/runtime %{buildroot}%{_datadir}/nvim/
install -p -m 0644 sysinit.vim %{buildroot}%{_datadir}/nvim/sysinit.vim

install -pD -m 0644 %{archive}/share/man/man1/nvim.1 %{buildroot}%{_mandir}/man1/nvim.1
install -pD -m 0644 %{archive}/share/icons/hicolor/128x128/apps/nvim.png \
    %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/nvim.png
desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
    %{archive}/share/applications/org.neovim.nvim.desktop

cp -a locale %{buildroot}%{_datadir}/
%find_lang nvim

%check
export HOME=$PWD/home XDG_STATE_HOME=$PWD/home/state
mkdir -p "$XDG_STATE_HOME"
unset VIM VIMRUNTIME

%{buildroot}%{_bindir}/nvim --version | grep -Fx 'NVIM v%{version}'

# nvim -l exits with an error if the script fails
cat > check.lua <<'LUA'
local prefix = arg[1]
local v = vim.version()
local version = ('%d.%d.%d'):format(v.major, v.minor, v.patch)
assert(version == arg[2] and not v.prerelease, 'wrong version: ' .. tostring(v))
assert(vim.env.VIMRUNTIME == prefix .. '/share/nvim/runtime',
  'wrong $VIMRUNTIME: ' .. tostring(vim.env.VIMRUNTIME))
assert(vim.fn.filereadable(vim.env.VIMRUNTIME .. '/doc/help.txt') == 1, 'no help')
assert(vim.filetype.match({ filename = 'a.lua' }) == 'lua', 'no filetypes')

-- Every parser has to load from the package and match its queries
local count = 0
for file in vim.fs.dir(prefix .. '/lib/nvim/parser') do
  local lang = file:gsub('%.so$', '')
  local found = vim.api.nvim_get_runtime_file('parser/' .. file, false)[1]
  assert(found == prefix .. '/lib/nvim/parser/' .. file, 'parser not found: ' .. file)
  assert(vim.treesitter.language.add(lang))
  assert(vim.treesitter.query.get(lang, 'highlights'), 'no queries: ' .. lang)
  count = count + 1
end
assert(count > 0, 'no parsers')

for lang, code in pairs({ lua = 'local x = 1\n', c = 'int main(void) { return 0; }\n' }) do
  local root = vim.treesitter.get_string_parser(code, lang):parse()[1]:root()
  assert(root:child_count() > 0 and not root:has_error(), 'cannot parse ' .. lang)
end
LUA
%{buildroot}%{_bindir}/nvim --headless -u NONE -i NONE -l check.lua \
    %{buildroot}%{_prefix} %{version}

# Plugin packages such as neovim-ale put help files in nvim's runtime. Update
# the help index when they are installed or removed, as Fedora's neovim does.
%transfiletriggerin -- %{_datadir}/nvim/runtime/doc
NVIM_LOG_FILE=/dev/null %{_bindir}/nvim -u NONE -i NONE -es -c ":helptags %{_datadir}/nvim/runtime/doc" -c ":q" &> /dev/null || :

%transfiletriggerpostun -- %{_datadir}/nvim/runtime/doc
NVIM_LOG_FILE=/dev/null %{_bindir}/nvim -u NONE -i NONE -es -c ":helptags %{_datadir}/nvim/runtime/doc" -c ":q" &> /dev/null || :

%files -f nvim.lang
%license licenses/*
%doc %{name}-%{version}/{CONTRIBUTING,MAINTAIN,README}.md
%{_bindir}/nvim
%{_prefix}/lib/nvim/
%dir %{_datadir}/nvim
%{_datadir}/nvim/runtime/
# Rewritten by the triggers above
%verify(not md5 size mtime) %{_datadir}/nvim/runtime/doc/tags
%{_datadir}/nvim/sysinit.vim
%{_mandir}/man1/nvim.1*
%{_datadir}/applications/org.neovim.nvim.desktop
%{_datadir}/icons/hicolor/128x128/apps/nvim.png

%changelog
%autochangelog
