Name:           tapis-gahp
Version:        0.4.3
Release:        1%{?dist}
Summary:        HTCondor GAHP that runs grid-universe jobs through a Tapis v3 tenant

License:        Apache-2.0
URL:            https://github.com/bbockelm/tapis-gahp
Source0:        %{name}-%{version}.tar.gz
# Go modules listed in go.sum, fetched by osg-build (gomod=true)
Source1:        %{name}-%{version}-goproxy.tar.gz

BuildRequires:  golang >= 1.26
Requires:       condor

%description
condor_gridmanager sends "grid_resource = batch tapis" jobs to tapis_gahp,
which stages each job's files, submits it with the Tapis Jobs API to an
HPC system's batch scheduler, and brings the outputs back. The
htcondor-tapis command logs users in and prepares the tenant.

%prep
%setup -q -a 1

%build
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
# EL8's debugedit cannot read compressed DWARF.
for cmd in tapis_gahp htcondor-tapis; do
    go build -ldflags "-compressdwarf=false -X main.version=v%{version}" -o $cmd ./cmd/$cmd
done

%install
install -D -m 0755 tapis_gahp %{buildroot}%{_libexecdir}/condor/tapis_gahp
install -D -m 0755 htcondor-tapis %{buildroot}%{_bindir}/htcondor-tapis
install -D -m 0644 packaging/50-tapis-gahp.conf %{buildroot}%{_sysconfdir}/condor/config.d/50-tapis-gahp.conf

%check
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
go test -count=1 ./backend/... ./internal/... ./cmd/... ./tapis/... ./tapiscred/...

%files
%license LICENSE
%doc README.md DESIGN.md docs/admin.md docs/tacc.md
%{_libexecdir}/condor/tapis_gahp
%{_bindir}/htcondor-tapis
%config(noreplace) %{_sysconfdir}/condor/config.d/50-tapis-gahp.conf

%changelog
* Thu Dec 10 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.4.3-1
- Update to 0.4.3: fixes a test race that failed %check (Text file busy)

* Wed Dec 09 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.4.2-1
- Initial package
