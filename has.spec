%global debug_package %{nil}

Name:    has
Version: 1.6.0
Release: 2%{?dist}
Summary: Checks presence of command line tools and their versions on the path
BuildArch: noarch

License: MIT
URL:     https://github.com/kdabir/has
Source0: https://github.com/kdabir/has/archive/v%{version}.tar.gz

BuildRequires: bash
BuildRequires: git
BuildRequires: make
BuildRequires: ncurses

# tput, used for coloured output
Requires: ncurses

%description
has checks presence of various command line tools on the PATH and
reports their installed version.

%prep
%autosetup -n has-%{version}

%build
# Nothing to build

%install
rm -rf %{buildroot}
make install PREFIX=%{buildroot}%{_prefix}

%check
%{buildroot}%{_bindir}/has --version

%files
%license LICENSE
%{_bindir}/has

%changelog
%autochangelog
