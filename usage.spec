%global debug_package %{nil}

Name:    usage
Version: 7.7.0
Release: 2%{?dist}
Summary: A specification for CLIs

License:    MIT AND Apache-2.0
URL:        https://github.com/jdx/usage
Source:     %{url}/releases/download/v%{version}/%{name}-x86_64-unknown-linux-musl.tar.gz
Source1:    https://raw.githubusercontent.com/jdx/usage/v%{version}/README.md
Source2:    https://raw.githubusercontent.com/jdx/usage/v%{version}/LICENSE#/%{name}-LICENSE
Source3:    https://raw.githubusercontent.com/jdx/usage/v%{version}/NOTICE.md#/%{name}-NOTICE.md
Source4:    https://raw.githubusercontent.com/jdx/usage/v%{version}/lib/third-party/LICENSE-APACHE-2.0#/%{name}-LICENSE-APACHE-2.0

%description
Usage is a spec and CLI for defining CLI tools.
Arguments, flags, environment variables, and config files can all
be defined in a Usage spec.
It can be thought of like OpenAPI (swagger) for CLIs.
Here are some potential reasons for defining your CLI with a Usage spec:

- Generate autocompletion scripts
- Generate markdown documentation
- Generate man pages
- Use an advanced arg parser in any language
- Scaffold one spec into different CLI frameworks—even different languages

%prep
%autosetup -c -n %{name}

cp %{SOURCE1} CONFIGURATION.md
cp %{SOURCE2} LICENSE
cp %{SOURCE3} NOTICE.md
cp %{SOURCE4} LICENSE-APACHE-2.0

%build

%install
# Ensure the source binary is in the expected location
install -p -D %{name} %{buildroot}%{_bindir}/%{name}
install -p -D -m 0644 %{name}.1 %{buildroot}%{_mandir}/man1/%{name}.1

%files
%license LICENSE NOTICE.md LICENSE-APACHE-2.0
%doc CONFIGURATION.md
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1*

%check
%{buildroot}%{_bindir}/%{name} --version

%changelog
%autochangelog
