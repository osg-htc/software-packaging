Name:           k8s-gahp
Version:        0.3.1
Release:        1%{?dist}
Summary:        HTCondor GAHP that runs grid-universe jobs as Kubernetes pods

License:        Apache-2.0
URL:            https://github.com/bbockelm/k8s-gahp
Source0:        %{name}-%{version}.tar.gz
# Go modules listed in go.sum, fetched by osg-build (gomod_dirs=.)
Source1:        %{name}-%{version}-goproxy.tar.gz

BuildRequires:  golang >= 1.26
Requires:       condor

%description
With KUBERNETES_GAHP pointing at it, condor_gridmanager sends
"grid_resource = batch kubernetes" jobs to k8s_gahp, which runs each job
in a pod of the job's own image and moves its files through the
Kubernetes API. The configuration file ships with everything commented
out; nothing changes until an administrator turns it on.

%prep
%setup -q -a 1

%build
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
# A vX.Y.Z version makes the runner image default to the matching release tag.
# EL8's debugedit cannot read compressed DWARF.
go build -ldflags "-compressdwarf=false -X main.version=v%{version}" -o k8s_gahp ./cmd/k8s_gahp

%install
install -D -m 0755 k8s_gahp %{buildroot}%{_libexecdir}/condor/k8s_gahp
install -D -m 0644 packaging/50-k8s-gahp.conf %{buildroot}%{_sysconfdir}/condor/config.d/50-k8s-gahp.conf

%check
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
go test -count=1 ./backend/... ./internal/... ./cmd/...

%files
%license LICENSE
%doc README.md DESIGN.md docs/admin.md
%{_libexecdir}/condor/k8s_gahp
%config(noreplace) %{_sysconfdir}/condor/config.d/50-k8s-gahp.conf

%changelog
* Wed Dec 09 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.3.1-1
- Initial package
