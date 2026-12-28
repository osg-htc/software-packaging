%global commit 564919a
# golang-htcondor's module path in this release's go.mod.
%global htcondor_mod github.com/htcondor/golang-htcondor
# Daemons go in %%{_sbindir}; helpers in %%{_libexecdir}/%%{name}.
%global sbin_cmds pelican-man pelican-web
%global libexec_cmds pelican-shadow-hook

Name:           pelican-ap-manager
Version:        0.3.0
Release:        1%{?dist}
Summary:        Pelican transfer management for an HTCondor access point

License:        Apache-2.0
URL:            https://github.com/bbockelm/pelican-ap-manager
Source0:        %{name}-%{version}.tar.gz
# Go modules listed in go.sum, fetched by osg-build (gomod_dirs=.)
Source1:        %{name}-%{version}-goproxy.tar.gz

BuildRequires:  golang >= 1.26
Requires:       condor

%description
pelican-man reads the schedd's transfer and job history, advertises
per-user, per-site transfer statistics to the collector, and installs
schedd startup limits. pelican-web serves the sandbox API for the Pelican
transfer plugin and the HTCondor REST API. Both run as DaemonCore daemons
under condor_master.

%prep
%setup -q -a 1

%build
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
# EL8's debugedit cannot read compressed DWARF.
ldflags="-compressdwarf=false -X main.version=v%{version}"
# The daemon ad's CondorVersion comes from golang-htcondor's version package,
# which otherwise reads it from VCS stamps that a tarball build lacks.
ldflags="$ldflags -X %{htcondor_mod}/version.Version=v%{version}"
ldflags="$ldflags -X %{htcondor_mod}/version.Commit=%{commit}"
mkdir -p _bin
for cmd in %{sbin_cmds} %{libexec_cmds}; do
    go build -ldflags "$ldflags" -o _bin/$cmd ./cmd/$cmd
done

%install
for cmd in %{sbin_cmds}; do
    install -D -m 0755 _bin/$cmd %{buildroot}%{_sbindir}/$cmd
done
install -d -m 0755 %{buildroot}%{_libexecdir}/%{name}
for cmd in %{libexec_cmds}; do
    install -m 0755 _bin/$cmd %{buildroot}%{_libexecdir}/%{name}/$cmd
done
install -D -m 0644 packaging/99-pelican-manager.conf %{buildroot}%{_sysconfdir}/condor/config.d/99-pelican-manager.conf

%check
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
go test -count=1 -short ./cmd/... ./internal/...

%files
%license LICENSE
%doc README.md docs/WEBSERVER.md docs/control-algorithm.md docs/deployment-example.md
%doc docs/example-config.conf
%{_sbindir}/pelican-man
%{_sbindir}/pelican-web
%{_libexecdir}/%{name}
%config(noreplace) %{_sysconfdir}/condor/config.d/99-pelican-manager.conf

%changelog
* Sat Dec 26 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.3.0-1
- Update to 0.3.0: sandbox validation, the shadow prepare-job hook, the
  pelican-web status page, and registration only by the job's account

* Wed Dec 23 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.2.1-1
- Initial package
