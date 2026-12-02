Summary: XRootD Monitoring Shoveler
Name: xrootd-monitoring-shoveler
Version: 2.4.0
Release: 1%{?dist}
License: ASL 2.0
URL: https://github.com/opensciencegrid/xrootd-monitoring-shoveler

# Pre-compiled go binaries
Source0: %{name}_Linux_x86_64.tar.gz
Source1: %{name}_Linux_arm64.tar.gz
# Source tarball (for config and service files)
Source2: v%{version}.tar.gz
Source3: dependency-licenses.txt

# go compiler doesn't generate build id files by default.
# We also don't have them if we're using a pre-compiled binary.
%global _missing_build_ids_terminate_build 0
# Making debuginfo package dies on el8 due to lack of build id
%global debug_package %{nil}

%description
This shoveler gathers UDP messages and sends them to a message bus.
This shoveling is used to convert unreliable UDP to reliable message bus.

%prep
%ifarch x86_64
%setup -n %{name}_Linux_x86_64
%endif
%ifarch x86_64_v2
%setup -n %{name}_Linux_x86_64
%endif
%ifarch aarch64
%setup -n %{name}_Linux_arm64 -T -b 1
%endif
tar -xf %{SOURCE2} %{name}-%{version}/config
cp %{SOURCE3} .
# ^^ needed for the %%doc macro to find it

%build
exit 0

%install
install -m 755 -d $RPM_BUILD_ROOT/%{_bindir}/
install -m 755 %{name} $RPM_BUILD_ROOT/%{_bindir}/
install -m 755 xrootd-monitoring-collector $RPM_BUILD_ROOT/%{_bindir}/
install -m 755 createtoken $RPM_BUILD_ROOT/%{_bindir}/
install -m 755 shoveler-status $RPM_BUILD_ROOT/%{_bindir}/

install -m 755 -d $RPM_BUILD_ROOT/%{_unitdir}/
install -m 644 %{name}-%{version}/config/*.service $RPM_BUILD_ROOT/%{_unitdir}/

install -m 755 -d $RPM_BUILD_ROOT/%{_sysconfdir}/%{name}/
install -m 644 %{name}-%{version}/config/*.yaml $RPM_BUILD_ROOT/%{_sysconfdir}/%{name}/

install -m 700 -d $RPM_BUILD_ROOT/%_localstatedir/spool/shoveler-queue
install -m 700 -d $RPM_BUILD_ROOT/%_localstatedir/lib/%{name}

%pre
# Create group if not exists
if ! getent group xrootd-monitoring-shoveler >/dev/null; then
   if groupadd -r xrootd-monitoring-shoveler 2>&1; then
      echo "Created group xrootd-monitoring-shoveler"
   else
      # Check if group now exists (might have been created despite error message)
      if ! getent group xrootd-monitoring-shoveler >/dev/null; then
         echo "ERROR: Failed to create group xrootd-monitoring-shoveler"
         exit 1
      fi
   fi
fi

# Create user if not exists
if ! getent passwd xrootd-monitoring-shoveler >/dev/null; then
   if useradd -r -g xrootd-monitoring-shoveler -c "XRootD monitoring shoveler user" \
       -s /sbin/nologin -d /var/spool/xrootd-monitoring-shoveler xrootd-monitoring-shoveler 2>&1; then
      echo "Created user xrootd-monitoring-shoveler"
   else
      # Check if user now exists (might have been created despite error message)
      if ! getent passwd xrootd-monitoring-shoveler >/dev/null; then
         echo "ERROR: Failed to create user xrootd-monitoring-shoveler"
         exit 1
      fi
   fi
fi



%files
%{_bindir}/%{name}
%{_bindir}/xrootd-monitoring-collector
%{_bindir}/createtoken
%{_bindir}/shoveler-status
%{_unitdir}/*.service
%config(noreplace) %{_sysconfdir}/%{name}/*.yaml
%dir %attr(0700,xrootd-monitoring-shoveler,xrootd-monitoring-shoveler) %_localstatedir/spool/shoveler-queue
# OAuth mode's private key, registration state and access token
%dir %attr(0700,xrootd-monitoring-shoveler,xrootd-monitoring-shoveler) %_localstatedir/lib/%{name}
%doc README.md
%doc LICENSE.txt
%doc dependency-licenses.txt

%changelog
* Wed Dec 02 2026 Mátyás Selmeci <mselmeci@wisc.edu> - 2.4.0-1
- Update to version 2.4.0, which includes xrootd-monitoring-collector (SOFTWARE-6459)
- Add additional config and service files from the source repo

* Wed Sep 24 2025 Mátyás Selmeci <mselmeci@wisc.edu> - 1.4.0-3
- Bump to rebuild for x86_64 on EL10

* Thu Sep 11 2025 Mátyás Selmeci <mselmeci@wisc.edu> - 1.4.0-2
- Add missing shoveler-status binary (SOFTWARE-6212)

* Mon Dec 30 2024 Mátyás Selmeci <matyas@cs.wisc.edu> - 1.4.0-1
- Update to 1.4.0 (SOFTWARE-6930); make ARM packages too

* Thu Oct 10 2024 Mátyás Selmeci <matyas@cs.wisc.edu> - 1.1.2-3
- Add ExclusiveArch: x86_64 since we're repackaging a compiled binary

* Thu Feb 16 2023 Carl Edquist <edquist@cs.wisc.edu> - 1.1.2-2
- Bump to rebuild for RPM GPG key (SOFTWARE-5457)

* Wed Jun 22 2022 Carl Edquist <edquist@cs.wisc.edu> - 1.1.2-1
- Update to v1.1.2 (SOFTWARE-5235)

* Fri Mar 11 2022 Carl Edquist <edquist@cs.wisc.edu> - 1.0.0-1
- Initial version

