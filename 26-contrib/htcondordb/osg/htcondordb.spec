%global commit 0eb00bb

Name:           htcondordb
Version:        0.39.0
Release:        1%{?dist}
Summary:        Job and history database for HTCondor

License:        Apache-2.0
URL:            https://github.com/htcondor/htcondordb
Source0:        %{name}-%{version}.tar.gz
# Go modules listed in the go.sum of the main module and the three plugin
# modules, fetched by osg-build (gomod=.,kafkasync,opensearchsync,archivedropbox)
Source1:        %{name}-%{version}-goproxy.tar.gz

BuildRequires:  golang >= 1.26
Requires:       condor

%description
Mirrors an access point's queue and completed-job history into a local
database that answers ClassAd queries, so reporting and agent tooling can
read history without walking the schedd's files. Runs as a DaemonCore
daemon under condor_master. Installing the package does not enable it.

%prep
%setup -q -a 1

%build
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
# The columnar engine's SIMD path is written for Go 1.27's archsimd API.
# With an older Go (EL8 has 1.26) it does not compile, and the scalar path
# is used.
case "$(go env GOVERSION)" in
go1.1[0-9]*|go1.2[0-6]|go1.2[0-6][!0-9]*) export GOEXPERIMENT= ;;
*) export GOEXPERIMENT=simd ;;
esac
# EL8's debugedit cannot read compressed DWARF.
ldflags="-compressdwarf=false -X main.version=v%{version}"
# The daemon ad's CondorVersion comes from golang-htcondor's version package,
# which otherwise reads it from VCS stamps that a tarball build lacks.
ldflags="$ldflags -X github.com/htcondor/golang-htcondor/version.Version=v%{version}"
ldflags="$ldflags -X github.com/htcondor/golang-htcondor/version.Commit=%{commit}"
mkdir -p _bin
for cmd in htcondordb htcondordb-cli htcondordb-history-import htcondordb-restore-dropbox; do
    go build -ldflags "$ldflags" -o _bin/$cmd ./cmd/$cmd
done
for spec in kafkasync:htcondordb-plugin-kafka opensearchsync:htcondordb-plugin-opensearch \
            archivedropbox:htcondordb-plugin-dropbox; do
    (cd ${spec%%:*} && go build -ldflags "$ldflags" -o ../_bin/${spec##*:} ./cmd/${spec##*:})
done

%install
for cmd in htcondordb htcondordb-history-import htcondordb-restore-dropbox \
           htcondordb-plugin-kafka htcondordb-plugin-opensearch htcondordb-plugin-dropbox; do
    install -D -m 0755 _bin/$cmd %{buildroot}%{_sbindir}/$cmd
done
install -D -m 0755 _bin/htcondordb-cli %{buildroot}%{_bindir}/htcondordb-cli
install -D -m 0644 packaging/htcondordb.conf %{buildroot}%{_sysconfdir}/condor/config.d/50-htcondordb.conf

%files
%license LICENSE
%doc README.md
%{_sbindir}/htcondordb
%{_sbindir}/htcondordb-history-import
%{_sbindir}/htcondordb-restore-dropbox
%{_sbindir}/htcondordb-plugin-kafka
%{_sbindir}/htcondordb-plugin-opensearch
%{_sbindir}/htcondordb-plugin-dropbox
%{_bindir}/htcondordb-cli
%config(noreplace) %{_sysconfdir}/condor/config.d/50-htcondordb.conf

%changelog
* Mon Dec 28 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.39.0-1
- Update to 0.39.0
- Ship the LICENSE file

* Fri Dec 11 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.36.1-2
- Stamp the version into the daemon ad's CondorVersion, which read
  "golang-htcondor-unknown"

* Wed Dec 09 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.36.1-1
- Initial package
