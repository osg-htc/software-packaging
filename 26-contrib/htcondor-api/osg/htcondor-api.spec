# Commit of the v%%{version} tag, reported by /api/v1/version
%global commit 66d331e

Name:           htcondor-api
Version:        0.33.0
Release:        1%{?dist}
Summary:        REST and MCP API server for HTCondor

License:        Apache-2.0
URL:            https://github.com/htcondor/golang-htcondor
Source0:        %{name}-%{version}.tar.gz
# Go modules listed in webapi/go.sum and siteagent/go.sum, fetched by
# osg-build (gomod=webapi,siteagent)
Source1:        %{name}-%{version}-goproxy.tar.gz
# The Web UI's static export (Next.js), attached to each upstream release;
# the Go code is compiled here, the JavaScript is not.
Source2:        %{name}-webui-v%{version}.tar.gz

BuildRequires:  golang >= 1.26
Requires:       condor

%description
Serves an HTTP API, a web UI and a Model Context Protocol endpoint in
front of an HTCondor access point. Runs as a DaemonCore daemon under
condor_master, so it inherits the pool's configuration and security.
Also installs the site GAHP (siteagent_gahp) and the site agent builds
that login nodes download.

%prep
%setup -q -a 1 -a 2
rm -rf webapi/httpserver/webui/dist
mv webui webapi/httpserver/webui/dist

%build
export CGO_ENABLED=0 GOPROXY=file://$PWD/goproxy GOSUMDB=off GOTOOLCHAIN=local GOWORK=off
export GOMODCACHE=$PWD/.gomodcache GOCACHE=$PWD/.gocache GOFLAGS="-mod=readonly -modcacherw"
version_ldflags="-X github.com/htcondor/golang-htcondor/version.Version=v%{version} -X github.com/htcondor/golang-htcondor/version.Commit=%{commit}"
mkdir -p _bin/site-agent webapi/httpserver/jupyterhelperbin/dist

# JupyterLab tunnel helpers, embedded in htcondor-api and handed to jobs
for target in linux/amd64 linux/arm64 darwin/arm64; do
    (cd webapi && GOOS=${target%%/*} GOARCH=${target##*/} go build -trimpath -ldflags "-s -w $version_ldflags" \
        -o httpserver/jupyterhelperbin/dist/htcondor-jupyter-helper-${target%%/*}-${target##*/} \
        ./cmd/htcondor-jupyter-helper)
done

# Site agents, served to login nodes of either architecture
for arch in amd64 arm64; do
    (cd siteagent && GOOS=linux GOARCH=$arch go build -trimpath \
        -ldflags "-s -w -X github.com/htcondor/golang-htcondor/siteagent/agent.Version=v%{version}" \
        -o ../_bin/site-agent/htcondor-site-agent-linux-$arch ./cmd/htcondor-site-agent)
done

# EL8's debugedit cannot read compressed DWARF.
(cd webapi && go build -tags "embed_frontend embed_jupyter_helper package_rpm" \
    -ldflags "-compressdwarf=false $version_ldflags" -o ../_bin/htcondor-api ./cmd/htcondor-api)
(cd siteagent && go build -ldflags "-compressdwarf=false -X main.version=v%{version}" \
    -o ../_bin/siteagent_gahp ./cmd/siteagent_gahp)

%install
install -D -m 0755 _bin/htcondor-api %{buildroot}%{_sbindir}/htcondor-api
install -D -m 0755 _bin/siteagent_gahp %{buildroot}%{_libexecdir}/condor/siteagent_gahp
install -d %{buildroot}%{_datadir}/%{name}/site-agent
install -m 0755 _bin/site-agent/htcondor-site-agent-linux-* %{buildroot}%{_datadir}/%{name}/site-agent/
install -D -m 0644 packaging/htcondor-api.conf %{buildroot}%{_sysconfdir}/condor/config.d/50-htcondor-api.conf

%files
%license LICENSE
%doc docs/README.md docs/developer docs/operator docs/user docs/images
%{_sbindir}/htcondor-api
%{_libexecdir}/condor/siteagent_gahp
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/site-agent
%config(noreplace) %{_sysconfdir}/condor/config.d/50-htcondor-api.conf

%changelog
* Thu Dec 10 2026 Brian Bockelman <bbockelman@morgridge.org> - 0.33.0-1
- Initial package
