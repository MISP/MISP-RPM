%global __python %{__python3}
%global _python_bytecompile_extra 0
%global debug_package %{nil}
%define _build_id_links none
%define _binaries_in_noarch_packages_terminate_build 0
# disable mangling of shebangs #!
%define __brp_mangle_shebangs /usr/bin/true
%global __os_install_post %(echo '%{__os_install_post}' | sed -e 's!/usr/lib[^[:space:]]*/brp-python-bytecompile[[:space:]].*$!!g')

# exclude for requirements
%global __requires_exclude ^/opt/python/cp3.*

# global definitions
%define pymispver 3.0.0
%define mispstixver 2026.9.8

# RHEL version dependencies
%define phpbasever php83
%define pythonvershort python3.12
%define pythonver python3.12
%define pythonbin python3.12

%if 0%{?rhel} == 9
%define pythonver python3.14
%define pythonvershort python3.14
%define pythonbin python3.14
%endif
%if 0%{?rhel} == 10
%define pythonver python3.14
%define pythonvershort python3.14
%define pythonbin python3.14
%endif

Name:		misp
Version:	3.0.1
Release:	1%{?dist}
Summary:	MISP - malware information sharing platform

Group:		Internet Applications
License:	GPLv3
URL:		http://www.misp-project.org/
Source1:	misp.conf
Source2:	misp-httpd.pp
Source3:	misp-bash.pp
Source4:	misp-ps.pp
Source5:	misp-workers.service
Source6:	start-misp-workers.sh
Source7:	misp-workers.ini
Source8:	misp-workers8.pp
Source9:	misp-worker-status-supervisord.pp
Patch0:		MISP-AppModel.php.patch

BuildRequires:	git, %{pythonvershort}-devel, %{pythonvershort}-pip
BuildRequires:	libxslt-devel, zlib-devel
BuildRequires:	%{phpbasever}-php, %{phpbasever}-php-cli, %{phpbasever}-php-xml
BuildRequires:	%{phpbasever}-php-mbstring
BuildRequires:	ssdeep-devel
BuildRequires:	cmake3, bash-completion, gcc

%if 0%{?rhel} < 9
BuildRequires:  /usr/bin/pathfix.py
%endif

Requires:	httpd, mod_ssl, libxslt, zlib
# requires either mod_php or php-fpm
Requires:	(%{phpbasever}-php or %{phpbasever}-php-fpm)
Requires:	%{phpbasever}-php-cli, %{phpbasever}-php-gd, %{phpbasever}-php-pdo
Requires:	%{phpbasever}-php-mysqlnd, %{phpbasever}-php-mbstring, %{phpbasever}-php-xml
Requires:	%{phpbasever}-php-bcmath, %{phpbasever}-php-opcache, %{phpbasever}-php-json
Requires:	%{phpbasever}-php-pecl-zip, %{phpbasever}-php-pecl-redis6, %{phpbasever}-php-intl
Requires:	%{phpbasever}-php-pecl-gnupg, %{phpbasever}-php-pecl-ssdeep, %{phpbasever}-php-process
Requires:	%{phpbasever}-php-pecl-apcu, %{phpbasever}-php-brotli, %{phpbasever}-php-pecl-rdkafka
Requires:	%{phpbasever}-php-pecl-simdjson, %{phpbasever}-php-zstd
Requires:	supervisor
Requires:	misp-python-virtualenv = %{version}-%{release}

# redis / valkey depending on rhel version
%if 0%{?rhel} < 10
Requires:  redis
%endif
%if 0%{?rhel} > 9
Requires:  valkey
%endif

%package python-virtualenv
Summary:	the python virtual environment for MISP
Group:		Internet Applications
License:	GPLv3

%description python-virtualenv
The python vitualenvironment for MISP

%description
MISP - malware information sharing platform & threat sharing

%prep
%setup -q -T -c

git clone https://github.com/MISP/MISP.git
cd MISP
#git checkout v%{version}
git submodule update --init --recursive
git submodule foreach --recursive git config core.filemode false
git config core.filemode false

# patch app/Model/Server.php to show commit ID
patch --ignore-whitespace -p0 < %{PATCH0}

%build
# intentionally left blank

%install
mkdir -p $RPM_BUILD_ROOT/var/www/MISP
cp -r MISP/app $RPM_BUILD_ROOT/var/www/MISP
cp -r MISP/PyMISP $RPM_BUILD_ROOT/var/www/MISP
cp -r MISP/format $RPM_BUILD_ROOT/var/www/MISP
cp -r MISP/tools $RPM_BUILD_ROOT/var/www/MISP
cp -r MISP/*.json $RPM_BUILD_ROOT/var/www/MISP
cp -r MISP/.git $RPM_BUILD_ROOT/var/www/MISP
mkdir -p $RPM_BUILD_ROOT/var/www/MISP/INSTALL
cp MISP/INSTALL/*.sql $RPM_BUILD_ROOT/var/www/MISP/INSTALL

# create initial configuartion files
cd  $RPM_BUILD_ROOT/var/www/MISP/app/Config
mv bootstrap.default.php bootstrap.php
mv config.default.php config.php
mv core.default.php core.php
mv database.default.php database.php

# create python3 virtualenv
%{pythonbin} -m venv --copies $RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv

$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U pip setuptools

$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install ordered-set python-dateutil six weakrefmethod
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install $RPM_BUILD_ROOT/var/www/MISP/app/files/scripts/misp-stix

cd $RPM_BUILD_ROOT/var/www/MISP/app/files/scripts/python-cybox
git config core.filemode false
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install .

cd $RPM_BUILD_ROOT/var/www/MISP/app/files/scripts/python-stix
git config core.filemode false
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install .

cd $RPM_BUILD_ROOT/var/www/MISP/app/files/scripts/mixbox
git config core.filemode false
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install .

cd $RPM_BUILD_ROOT/var/www/MISP/app/files/scripts/cti-python-stix2
git config core.filemode false
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install .

cd $RPM_BUILD_ROOT/var/www/MISP/app/files/scripts/python-maec
git config core.filemode false
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install .

$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U zmq
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U redis
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U python-magic
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U plyara
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U pydeep
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U lief

cd $RPM_BUILD_ROOT/var/www/MISP/PyMISP
$RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/pip install -U .

# CakePHP
cd $RPM_BUILD_ROOT/var/www/MISP/app
/opt/remi/%{phpbasever}/root/usr/bin/php composer.phar install --no-dev
/opt/remi/%{phpbasever}/root/usr/bin/php composer.phar require --with-all-dependencies supervisorphp/supervisor:^4.0 guzzlehttp/guzzle php-http/message php-http/message-factory lstrojny/fxmlrpc jakub-onderka/openid-connect-php

cd $RPM_BUILD_ROOT/var/www/MISP

# clean up before PATH rewriting
rm -rf $RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/__pycache__

# rewrite PATH in virtualenv
sed -e "s|%{buildroot}||g" -i $RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/pyvenv.cfg
sed -e "s|%{buildroot}||g" -i $RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/bin/*
sed -e "s|%{buildroot}||g" -i $RPM_BUILD_ROOT/var/www/cgi-bin/misp-virtualenv/lib/%{pythonver}/site-packages/*/direct_url.json

%py3_shebang_fix $RPM_BUILD_ROOT/var/www/MISP

# save commit ID of this installation
git rev-parse HEAD > .git_commit_version

# cleanup
pushd $RPM_BUILD_ROOT
find . -not -name '.git_commit_version' -name .git* | xargs rm -rf
find . -type f -name empty | xargs rm -f

rm -f var/www/MISP/app/Makefile
rm -f var/www/MISP/app/update_thirdparty.sh
popd

mkdir -p $RPM_BUILD_ROOT/etc/httpd/conf.d
install -m 644 %{SOURCE1} $RPM_BUILD_ROOT/etc/httpd/conf.d/
mkdir -p $RPM_BUILD_ROOT/usr/share/MISP/policy/selinux
install -m 644 %{SOURCE2} $RPM_BUILD_ROOT/usr/share/MISP/policy/selinux/
install -m 644 %{SOURCE3} $RPM_BUILD_ROOT/usr/share/MISP/policy/selinux/
install -m 644 %{SOURCE4} $RPM_BUILD_ROOT/usr/share/MISP/policy/selinux/
install -m 644 %{SOURCE8} $RPM_BUILD_ROOT/usr/share/MISP/policy/selinux/
install -m 644 %{SOURCE9} $RPM_BUILD_ROOT/usr/share/MISP/policy/selinux/
mkdir -p $RPM_BUILD_ROOT%{_sysconfdir}/systemd/system
install -m 644 %{SOURCE5} $RPM_BUILD_ROOT%{_sysconfdir}/systemd/system
mkdir -p $RPM_BUILD_ROOT/usr/local/sbin
install -m 755 %{SOURCE6} $RPM_BUILD_ROOT/usr/local/sbin
chmod g+w $RPM_BUILD_ROOT/var/www/MISP/app/Config
mkdir -p $RPM_BUILD_ROOT/etc/supervisord.d
install -m 644 %{SOURCE7} $RPM_BUILD_ROOT/etc/supervisord.d

%files python-virtualenv
%defattr(-,apache,apache,-)
/var/www/cgi-bin/misp-virtualenv
%exclude /var/www/cgi-bin/misp-virtualenv/*.pyc

%files
%defattr(-,root,root,-)
%doc MISP/{AUTHORS,CITATION.cff,code_of_conduct.md,CODINGSTYLE.md,CONTRIBUTING.md,GITWORKFLOW.md,README.md,ROADMAP.md,SECURITY.md}
%doc MISP/docs
%license MISP/LICENSE
# configuration directory: read or read/write permission, through group ownership
%dir %attr(0775,root,apache) /var/www/MISP/app/Config
%config(noreplace) %attr(0640,root,apache) /var/www/MISP/app/Config/bootstrap.php
%config(noreplace) %attr(0660,root,apache) /var/www/MISP/app/Config/config.php
%config(noreplace) %attr(0640,root,apache) /var/www/MISP/app/Config/core.php
%config(noreplace) %attr(0640,root,apache) /var/www/MISP/app/Config/database.php
%config(noreplace) %attr(0640,root,apache) /var/www/MISP/app/Config/email.php
%config(noreplace) %attr(0640,root,apache) /var/www/MISP/app/Config/routes.php
%config(noreplace) /var/www/MISP/app/Lib/cakephp/lib/Cake/Config/config.php
# data directories: full read/write access, through user ownership
%attr(-,apache,apache) /var/www/MISP/app/tmp
%attr(-,apache,apache) /var/www/MISP/app/files
%attr(-,apache,apache) /var/www/MISP/app/Lib/cakephp/app/tmp
%config(noreplace) /etc/httpd/conf.d/misp.conf
%config(noreplace) /etc/supervisord.d/misp-workers.ini
/var/www/MISP
/usr/share/MISP/policy/selinux/misp-*.pp
%{_sysconfdir}/systemd/system/misp-workers.service
/usr/local/sbin/start-misp-workers.sh
# exclude test files whicht get detected by AV solutions
%exclude /var/www/MISP/PyMISP/tests

%post
SELINUXSTATUS=$(getenforce);
if [ SELINUXSTATUS != 'Disabled' ]; then
    chcon -t httpd_sys_rw_content_t /var/www/MISP/app/files
    chcon -t httpd_sys_rw_content_t /var/www/MISP/app/files/terms
    chcon -t httpd_sys_rw_content_t /var/www/MISP/app/files/scripts/tmp
    chcon -t httpd_sys_rw_content_t /var/www/MISP/app/Plugin/CakeResque/tmp
    chcon -R -t httpd_sys_rw_content_t /var/www/MISP/app/tmp
    chcon -R -t httpd_sys_rw_content_t /var/www/MISP/app/webroot/img/orgs
    chcon -R -t httpd_sys_rw_content_t /var/www/MISP/app/webroot/img/custom
    setsebool -P httpd_can_network_connect 1
    setsebool -P httpd_unified 1
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/'
    restorecon -v '/var/www/MISP/app/tmp/'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/logs/'
    restorecon -v '/var/www/MISP/app/tmp/logs/'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/cache/'
    restorecon -v '/var/www/MISP/app/tmp/cache/'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/cache/feeds'
    restorecon -v '/var/www/MISP/app/tmp/cache/feeds'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/cache/models'
    restorecon -v '/var/www/MISP/app/tmp/cache/models'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/cache/persistent'
    restorecon -v '/var/www/MISP/app/tmp/cache/persistent'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/tmp/cache/views'
    restorecon -v '/var/www/MISP/app/tmp/cache/views'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/Config/config.php'
    restorecon -v '/var/www/MISP/app/Config/config.php'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/Lib/cakephp/lib/Cake/Config/config.php'
    restorecon -v '/var/www/MISP/app/Lib/cakephp/lib/Cake/Config/config.php'
    semanage fcontext -a -t httpd_sys_rw_content_t '/var/www/MISP/app/Plugin/CakeResque/Config/config.default.php'
    restorecon -v '/var/www/MISP/app/Plugin/CakeResque/Config/config.php'
    semodule -i /usr/share/MISP/policy/selinux/misp-httpd.pp
    semodule -i /usr/share/MISP/policy/selinux/misp-bash.pp
    semodule -i /usr/share/MISP/policy/selinux/misp-ps.pp
    semodule -i /usr/share/MISP/policy/selinux/misp-workers8.pp
    semodule -i /usr/share/MISP/policy/selinux/misp-worker-status-supervisord.pp
fi

%changelog
* Fri Dec 18 2026 Andreas Muehlemann <amuehlem@gmail.com> - 3.0.1
- version 3.0.1

* Wed Dec 9 2026 Andreas Muehlemann <amuehlem@gmail.com> - 3.0.0
- first version for MISP3, based on the work from MISP 2.5
