Name:           htc-ccb
Version:        0.8.6
Release:        1%{?dist}
Summary:        Connection broker (CCB) for HTCondor

License:        Apache-2.0
URL:            https://github.com/bbockelm/golang-ccb
Source0:        %{name}-%{version}.tar.gz
# Go modules listed in go.sum, fetched by osg-build (gomod_dirs=.)
Source1:        %{name}-%{version}-goproxy.tar.gz

BuildRequires:  golang >= 1.26
Recommends:     condor

%description
Makes HTCondor daemons behind NAT or a private network reachable, using
the same wire protocol as the CCB embedded in condor_collector. It can
also tunnel an execution point that has no outbound network through a
single proxied connection. Runs as a DaemonCore daemon under
condor_master.

%prep
%setup -q -a 1

%build
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
# EL8's debugedit cannot read compressed DWARF.
go build -ldflags "-compressdwarf=false" -o htc-ccb ./cmd/htc-ccb

%install
install -D -m 0755 htc-ccb %{buildroot}%{_sbindir}/htc-ccb
install -D -m 0644 packaging/htc-ccb.conf %{buildroot}%{_sysconfdir}/condor/config.d/50-htc-ccb.conf

%check
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
go test -count=1 -short ./cmd/...

%files
%license LICENSE
%doc README.md docs/ADMIN_TUNNELING.md docs/MONITORING.md docs/RATE_LIMITS.md
%{_sbindir}/htc-ccb
%config(noreplace) %{_sysconfdir}/condor/config.d/50-htc-ccb.conf

%changelog
* Wed Dec 16 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.8.6-1
- Update to 0.8.6: adds "htc-ccb top", daemons keep their ccbid when a large
  broker restarts, C++ startds accept its token authentication, and it takes
  ?sock= addresses on its own port

* Thu Dec 10 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.8.1-1
- Update to 0.8.1: CCB_PROXY_CONNECT is authorized at the ADVERTISE_* levels too

* Thu Dec 10 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.8.0-1
- Initial package
