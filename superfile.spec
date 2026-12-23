%global debug_package %{nil}
%global binary_name spf

Name:    superfile
Version: 1.6.1
Release: 2%{?dist}
Summary: Pretty fancy and modern terminal file manager

License: MIT AND GPL-3.0-only AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MPL-2.0 AND OFL-1.1 AND Unlicense
URL:     https://github.com/yorukot/superfile
Source:  %{url}/releases/download/v%{version}/%{name}-linux-v%{version}-amd64.tar.gz
Source1: https://raw.githubusercontent.com/yorukot/superfile/v%{version}/README.md
Source2: https://raw.githubusercontent.com/yorukot/superfile/v%{version}/LICENSE
# Licences of the linked libraries, including the GPL text
Source3: https://raw.githubusercontent.com/yorukot/superfile/v%{version}/NOTICE.md#/%{name}-NOTICE.md
# Source code for the binary, which links two GPL-3.0 libraries. Check their
# versions in go.mod when updating.
Source4: %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source5: https://github.com/barasher/go-exiftool/archive/v1.10.0/go-exiftool-1.10.0.tar.gz
Source6: https://github.com/lazysegtree/go-zoxide/archive/v0.1.0/go-zoxide-0.1.0.tar.gz

%description
%{summary}

%prep
%autosetup -c
cp %{SOURCE1} CONFIGURATION.md
cp %{SOURCE2} LICENSE
cp %{SOURCE3} NOTICE.md

%build

%install
install -p -D dist/%{name}-linux-v%{version}-amd64/%{binary_name} %{buildroot}%{_bindir}/%{binary_name}

%files
%doc CONFIGURATION.md
%license LICENSE NOTICE.md
%{_bindir}/%{binary_name}

%check
%{buildroot}%{_bindir}/%{binary_name} --version

%changelog
%autochangelog
