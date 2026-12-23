###
# Inspiration taken from https://github.com/scottames/copr/blob/main/ghostty/ghostty.spec
###
%global debug_package %{nil}

# Ghostty only builds with the Zig version named in its build.zig.zon, and
# Fedora ships a different one on most releases. The matching toolchain is
# downloaded as a build-only source instead. scripts/update_tagged_specs.py
# updates these three values together with Version.
%global zigver 0.17.0
%global zig_sha256_x86_64 1cbe9df9f27e6b78d14ccbca43b6703a404ef79ef1c463de901d7f088d4e2026
%global zig_sha256_aarch64 9e8d11661d4ae3bd57702a3832781e23ad151dde5798e16a5ccd503f65234ff8

Name:           ghostty
Version:        1.4.0
Release:        2%{?dist}
Summary:        Fast, feature-rich, cross-platform terminal emulator

# ghostty is MIT. The shell integration (GPLv3+), the Nautilus extension (GPLv2+),
# the z2d library (MPL) and the embedded fonts (OFL) have their own licences.
License:        MIT AND GPL-3.0-or-later AND GPL-2.0-or-later AND MPL-2.0 AND OFL-1.1
URL:            https://github.com/ghostty-org/ghostty
# The release archive has the generated GTK files. Building from the Git archive
# needs a newer blueprint-compiler than Fedora 43 has.
Source0:        https://release.files.ghostty.org/%{version}/ghostty-%{version}.tar.gz
Source1:        https://ziglang.org/download/%{zigver}/zig-x86_64-linux-%{zigver}.tar.xz
Source2:        https://ziglang.org/download/%{zigver}/zig-aarch64-linux-%{zigver}.tar.xz
Source3:        https://www.gnu.org/licenses/gpl-3.0.txt#/%{name}-gpl-3.0.txt

ExclusiveArch: x86_64 aarch64

BuildRequires: blueprint-compiler
BuildRequires: bzip2-devel
BuildRequires: fontconfig-devel
BuildRequires: freetype-devel
BuildRequires: glib2-devel
BuildRequires: gtk4-devel
BuildRequires: gtk4-layer-shell-devel
BuildRequires: harfbuzz-devel
BuildRequires: libadwaita-devel
BuildRequires: libglvnd-devel
BuildRequires: libpng-devel
BuildRequires: oniguruma-devel
BuildRequires: pandoc-cli
BuildRequires: pixman-devel
BuildRequires: pkg-config
BuildRequires: wayland-protocols-devel
BuildRequires: xz
BuildRequires: zlib-ng-devel
BuildRequires: zstd

Requires: fontconfig
Requires: freetype
Requires: gtk4
Requires: harfbuzz
Requires: oniguruma
Requires: pixman
Requires: zlib-ng

%description
%{summary},
using platform-native UI and GPU acceleration.

%package        devel
Summary:        Development files for libghostty-vt
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
This package provides the development files for libghostty-vt.

%prep
%setup -q -n ghostty-%{version}

%ifarch x86_64
echo "%{zig_sha256_x86_64}  %{SOURCE1}" | sha256sum -c -
%endif
%ifarch aarch64
echo "%{zig_sha256_aarch64}  %{SOURCE2}" | sha256sum -c -
%endif
mkdir -p ../zig-toolchain
%ifarch x86_64
tar -xf %{SOURCE1} -C ../zig-toolchain --strip-components=1
%endif
%ifarch aarch64
tar -xf %{SOURCE2} -C ../zig-toolchain --strip-components=1
%endif

cp -p src/font/res/OFL.txt LICENSE.fonts-OFL
cp -p vendor/nerd-fonts/LICENSE LICENSE.nerd-fonts
cp -p %{SOURCE3} LICENSE.GPL-3.0

%build
# Zig downloads ghostty's dependencies here and checks each one against the
# hash in build.zig.zon, so this needs network access during the build.
export PATH="%{_builddir}/zig-toolchain:$PATH"
export ZIG_GLOBAL_CACHE_DIR=%{_builddir}/zig-global-cache

# Link the system fontconfig/freetype/harfbuzz rather than letting zig vendor
# them. Without -fsys=, zig statically links its own copies *and* exports their
# symbols from the executable, while GTK4 separately pulls in the system libs.
# The executable wins global symbol resolution, so GTK's Fc*/FT_*/hb_* calls are
# interposed into the vendored copies while operating on system-lib state.
# Install into a local staging dir rather than %%{buildroot} directly: zig
# build compiles and installs in one invocation with no separate "compile
# then copy" step, and %%install always runs against a freshly-emptied
# %%{buildroot} (rpm clears it first), so a DESTDIR=%%{buildroot} here would
# get wiped out before %%files ever sees it. Staging locally keeps %%build
# from touching %%{buildroot} at all, so %%install can do a plain, ordinary
# copy into it instead.
DESTDIR=%{_builddir}/ghostty-install zig build \
    --summary all \
    --prefix "%{_prefix}" \
    -fsys=fontconfig \
    -fsys=freetype \
    -fsys=harfbuzz \
    -Dversion-string=%{version}-%{release} \
    -Doptimize=ReleaseFast \
    -Dcpu=baseline \
    -Dpie=true \
    -Dstrip=false \
    -Demit-docs \
    -Demit-themes=true

%if 0%{?fedora} >= 42
    rm -f "%{_builddir}/ghostty-install%{_prefix}/share/terminfo/g/ghostty"
%endif

%install
cp -a %{_builddir}/ghostty-install/. %{buildroot}/
# Static libraries are not packaged
rm -f %{buildroot}%{_prefix}/lib/libghostty-vt.a %{buildroot}%{_prefix}/share/pkgconfig/libghostty-vt-static.pc
%find_lang com.mitchellh.ghostty

%check
%{buildroot}%{_bindir}/ghostty --version

%files -f com.mitchellh.ghostty.lang
%license LICENSE LICENSE.fonts-OFL LICENSE.nerd-fonts LICENSE.GPL-3.0
%{_bindir}/ghostty
%{_prefix}/share/applications/com.mitchellh.ghostty.desktop
%{_prefix}/share/bash-completion/completions/ghostty.bash
%{_prefix}/share/bat/syntaxes/ghostty.sublime-syntax
%{_prefix}/share/fish/vendor_completions.d/ghostty.fish
%{_prefix}/share/ghostty
%{_prefix}/share/icons/hicolor/*/apps/com.mitchellh.ghostty.png
%{_prefix}/share/kio/servicemenus/com.mitchellh.ghostty.desktop
%{_prefix}/share/man/man1/ghostty.1*
%{_prefix}/share/man/man5/ghostty.5*
%{_prefix}/share/nautilus-python/extensions/ghostty.py
%{_prefix}/share/nvim/site/compiler/ghostty.vim
%{_prefix}/share/nvim/site/ftdetect/ghostty.vim
%{_prefix}/share/nvim/site/ftplugin/ghostty.vim
%{_prefix}/share/nvim/site/syntax/ghostty.vim
%{_prefix}/share/vim/vimfiles/compiler/ghostty.vim
%{_prefix}/share/vim/vimfiles/ftdetect/ghostty.vim
%{_prefix}/share/vim/vimfiles/ftplugin/ghostty.vim
%{_prefix}/share/vim/vimfiles/syntax/ghostty.vim
%{_prefix}/share/zsh/site-functions/_ghostty
%{_prefix}/share/dbus-1/services/com.mitchellh.ghostty.service
%{_prefix}/share/metainfo/com.mitchellh.ghostty.metainfo.xml
%{_prefix}/share/systemd/user/app-com.mitchellh.ghostty.service
%{_prefix}/lib/libghostty-vt.so.*

%{_prefix}/share/terminfo/x/xterm-ghostty
%if 0%{?fedora} < 42
    %{_prefix}/share/terminfo/g/ghostty
%endif

%files devel
%{_prefix}/include/ghostty/vt.h
%{_prefix}/include/ghostty/vt/
%{_prefix}/lib/libghostty-vt.so
%{_prefix}/share/pkgconfig/libghostty-vt.pc

%changelog
%autochangelog
