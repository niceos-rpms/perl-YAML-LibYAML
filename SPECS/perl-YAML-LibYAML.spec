# RU: Дополнительные тесты (включаются явно сборщиком).
# EN: Extra tests (enabled explicitly by the builder).
%bcond_with extra_tests

Name:           perl-YAML-LibYAML
Epoch:          1
Version:        0.904.0
Release:        1%{?dist}
Summary:        Perl YAML serialization using XS and libyaml
Summary(ru):    Сериализация YAML для Perl через XS и libyaml

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/YAML-LibYAML
Source0:        https://cpan.metacpan.org/modules/by-module/YAML/YAML-LibYAML-v%{version}.tar.gz
Patch0:         YAML-LibYAML-0.79-Unbundled-libyaml.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: XS-модуль — архитектурно-зависимый пакет (BuildArch не указываем).
# EN: XS module — architecture-dependent package (do not set BuildArch).

# RU: Избегаем мусорных provides/requires от документации и служебных сущностей.
# EN: Avoid noisy provides/requires from documentation and helper artifacts.
%{?perl_default_filter}

BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  libyaml >= 0.2.4
BuildRequires:  libyaml-devel >= 0.2.4
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(B)
BuildRequires:  perl(B::Deparse)
BuildRequires:  perl(Carp)
BuildRequires:  perl(Config)
BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(Devel::Peek)
BuildRequires:  perl(Encode)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(File::Find)
BuildRequires:  perl(File::Path)
BuildRequires:  perl(Filter::Util::Call)
BuildRequires:  perl(FindBin)
BuildRequires:  perl(IO::File)
BuildRequires:  perl(IO::Pipe)
BuildRequires:  perl(Scalar::Util)
BuildRequires:  perl(Test::Builder)
BuildRequires:  perl(Test::More) >= 0.90
BuildRequires:  perl(Tie::Array)
BuildRequires:  perl(Tie::Hash)
BuildRequires:  perl(XSLoader)
BuildRequires:  perl(base)
BuildRequires:  perl(blib)
BuildRequires:  perl(constant)
BuildRequires:  perl(experimental)
BuildRequires:  perl(if)
BuildRequires:  perl(lib)
BuildRequires:  perl(strict)
BuildRequires:  perl(utf8)
BuildRequires:  perl(warnings)
BuildRequires:  perl-devel
BuildRequires:  sed

%if %{with extra_tests}
BuildRequires:  perl(Path::Class)
BuildRequires:  perl(JSON::PP)
BuildRequires:  perl(boolean)
%endif

Requires:       libyaml >= 0.2.4
Requires:       perl(B::Deparse)

# RU: Фильтруем модульные зависимости/провайды, возникающие только из тестов в libexec.
# EN: Filter deps/provides that originate only from test artifacts shipped in libexec.
%global __provides_exclude_from %{?__provides_exclude_from:%__provides_exclude_from|}^%{_libexecdir}
%global __requires_exclude %{?__requires_exclude:%__requires_exclude|}^perl\\(TestYAML.*\\)

%description
YAML::LibYAML provides fast YAML load/dump for Perl by binding to libyaml via
XS.

%description -l ru
YAML::LibYAML — быстрый YAML парсер/дампер для Perl, использующий libyaml через
XS. Это позволяет эффективно преобразовывать структуры данных Perl в YAML и
обратно.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness

%description    -n %{name}-tests
Tests shipped with %{name}. Run: "%{_libexecdir}/%{name}/test".

%description    -l ru -n %{name}-tests
Набор тестов из %{name}. Запуск: "%{_libexecdir}/%{name}/test".

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%prep
%setup -q -n YAML-LibYAML-v%{version}

# RU: Отвязываем (unbundle) исходники libyaml и используем системный libyaml/libyaml-devel.
# EN: Unbundle libyaml sources and use the system libyaml/libyaml-devel.
%patch0 -p1 -b .orig

# RU: Удаляем вложенные исходники libyaml из дерева модуля и MANIFEST, чтобы они не попадали в сборку.
# EN: Remove bundled libyaml sources from the tree and MANIFEST to keep them out of the build.
for file in api.c dumper.c emitter.c loader.c parser.c reader.c scanner.c \
    writer.c yaml.h yaml_private.h; do
    %{__rm} -f LibYAML/"$file"
    %{__sed} -i -e "/^LibYAML\/$file/d" MANIFEST
done

# RU: Помогаем генераторам распознавать perl-скрипты по корректному shebang.
# EN: Help generators recognize perl scripts by fixing the shebang.
for F in t/*.t; do
    %{__perl} -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    %{__chmod} 0755 "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    OPTIMIZE="%{optflags}" \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1

%make_build

%install
%{__rm} -rf %{buildroot}

%make_install

%perl_process_packlist
%perl_gen_filelist
%{_fixperms} -c %{buildroot}

# RU: Установка тестов в подпакет tests.
# EN: Install tests into the tests subpackage.
%{__mkdir_p} %{buildroot}%{_libexecdir}/%{name}
%{__cp} -a t %{buildroot}%{_libexecdir}/%{name}

# RU: Этому тесту нужны библиотеки из lib/ (не из системных путей) — удаляем.
# EN: This test expects libs from lib/ (not system paths) — remove it.
%{__rm} -f %{buildroot}%{_libexecdir}/%{name}/t/000-require-modules.t

# RU: Авторские тесты в релизной сборке не ставим.
# EN: Do not ship author tests in release builds.
%{__rm} -f %{buildroot}%{_libexecdir}/%{name}/t/author-pod-syntax.t

# RU: Не используем blib при запуске тестов из libexec.
# EN: Do not use blib when running tests from libexec.
%{__perl} -i -pe 's{^use blib;}{#use blib;}' %{buildroot}%{_libexecdir}/%{name}/t/TestYAML.pm
%{__perl} -i -pe 's{^use_blib: 1}{use_blib: 0}' %{buildroot}%{_libexecdir}/%{name}/t/yaml_tests.yaml

cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/bash
set -e
# Part of the tests writes into temporary directories. Copy tests into a writable
# directory and run them from there.
DIR=$(mktemp -d)
pushd "$DIR" >/dev/null
cp -a %{_libexecdir}/%{name}/* ./
prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
popd >/dev/null
rm -rf "$DIR"
EOF
%{__chmod} 0755 %{buildroot}%{_libexecdir}/%{name}/test

%check
%make_build test

%files -f %{name}.files
%license LICENSE
%doc Changes CONTRIBUTING.md README


%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Mon Jan 19 2026 NiceOS Team <niceos@ncsgp.ru> - 1:0.904.0-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
