%global debug_package %{nil}
Name:    lua-language-server
Version: 3.19.4
Release: 1%{?dist}
Summary: A language server that offers Lua language support - programmed in Lua
License: MIT
URL:     https://github.com/LuaLS/lua-language-server
# Note: Using git instead of tarball because submodules are required for build
# Source0: %%{url}/archive/refs/tags/%%{version}.tar.gz

BuildRequires: fdupes
BuildRequires: gcc
BuildRequires: git
BuildRequires: gcc-c++
BuildRequires: libstdc++-static
BuildRequires: ninja-build

%description
%{summary}

%prep
# Clone specific version tag to ensure reproducible builds
git clone --recurse-submodules --depth 1 --branch %{version} %{url}

%build
cd lua-language-server
pushd 3rd/luamake
./compile/build.sh
popd
3rd/luamake/luamake rebuild

%install
cd lua-language-server
root=%{buildroot}%{_libexecdir}/%{name}
mkdir -p %{buildroot}%{_bindir} "$root"

# The server treats the parent of the binary's directory as its root and
# loads main.lua, script/, meta/ and locale/ from there
cp -r bin main.lua debugger.lua changelog.md script meta locale "$root/"

# Drop .git gitlink files left over from the submodule checkouts
find "$root" -name '.git' -delete

# The default log and meta paths are inside the root, which users can't write
cat > %{buildroot}%{_bindir}/%{name} <<'EOF'
#!/bin/sh
cache="${XDG_CACHE_HOME:-$HOME/.cache}/lua-language-server"
exec %{_libexecdir}/%{name}/bin/lua-language-server \
    --logpath="$cache/log" --metapath="$cache/meta" "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
# Fails if the runtime files are missing or misplaced
%{buildroot}%{_libexecdir}/%{name}/bin/lua-language-server \
    --logpath="$PWD/check-log" --metapath="$PWD/check-meta" --version

%files
%doc lua-language-server/README.md
%license lua-language-server/LICENSE
%{_bindir}/%{name}
%{_libexecdir}/%{name}/

%changelog
%autochangelog
