from __future__ import annotations
import os
import pathlib
import shutil
import json
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, field

@dataclass
class LanguageCapability:
    language: str
    extensions: Set[str]
    config_files: Set[str]
    install_commands: List[str] = field(default_factory=list)
    lint_commands: List[str] = field(default_factory=list)
    test_commands: List[str] = field(default_factory=list)
    build_commands: List[str] = field(default_factory=list)
    format_commands: List[str] = field(default_factory=list)

LANGUAGE_REGISTRY: Dict[str, LanguageCapability] = {
    "python": LanguageCapability(
        language="Python",
        extensions={".py", ".ipynb"},
        config_files={"setup.py", "pyproject.toml", "requirements.txt", "Pipfile", "poetry.lock", "setup.cfg"},
        install_commands=["pip install -r requirements.txt", "poetry install", "pipenv install"],
        lint_commands=["ruff check --fix .", "mypy ."],
        test_commands=["pytest -q"],
        build_commands=["python -m build"],
        format_commands=["black .", "ruff format ."]
    ),
    "javascript": LanguageCapability(
        language="JavaScript/TypeScript",
        extensions={".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"},
        config_files={"package.json", "tsconfig.json", "jsconfig.json", ".eslintrc", ".eslintrc.json", ".prettierrc", "package-lock.json", "yarn.lock", "pnpm-lock.yaml"},
        install_commands=["npm ci", "pnpm install", "yarn install"],
        lint_commands=["eslint . --fix", "tsc --noEmit"],
        test_commands=["npm test -s", "yarn test", "pnpm test"],
        build_commands=["npm run build -s", "yarn build", "pnpm build"],
        format_commands=["prettier -w ."]
    ),
    "go": LanguageCapability(
        language="Go",
        extensions={".go"},
        config_files={"go.mod", "go.sum"},
        install_commands=["go mod download"],
        lint_commands=["go vet ./...", "golint ./..."],
        test_commands=["go test ./..."],
        build_commands=["go build ./..."],
        format_commands=["go fmt ./..."]
    ),
    "rust": LanguageCapability(
        language="Rust",
        extensions={".rs"},
        config_files={"Cargo.toml", "Cargo.lock"},
        install_commands=["cargo fetch"],
        lint_commands=["cargo clippy -- -D warnings"],
        test_commands=["cargo test"],
        build_commands=["cargo build"],
        format_commands=["cargo fmt"]
    ),
    "java": LanguageCapability(
        language="Java",
        extensions={".java"},
        config_files={"pom.xml", "build.gradle", "build.gradle.kts", "gradlew", "mvnw"},
        install_commands=["./mvnw install -DskipTests", "./gradlew build -x test"],
        lint_commands=[],
        test_commands=["./mvnw test", "./gradlew test", "mvn test"],
        build_commands=["./mvnw package -DskipTests", "./gradlew build", "mvn package -DskipTests"],
        format_commands=["./mvnw formatter:format", "./gradlew spotlessApply"]
    ),
    "csharp": LanguageCapability(
        language="C#/.NET",
        extensions={".cs"},
        config_files={".csproj", ".sln"},
        install_commands=["dotnet restore"],
        lint_commands=[],
        test_commands=["dotnet test"],
        build_commands=["dotnet build -warnaserror"],
        format_commands=["dotnet format"]
    ),
    "cpp": LanguageCapability(
        language="C/C++",
        extensions={".c", ".cc", ".cpp", ".cxx", ".h", ".hpp"},
        config_files={"CMakeLists.txt", "Makefile", "configure", "meson.build"},
        install_commands=["cmake .", "./configure"],
        lint_commands=["clang-tidy *.cpp"],
        test_commands=["ctest", "make test"],
        build_commands=["cmake --build .", "make"],
        format_commands=["clang-format -i *.cpp *.h"]
    ),
    "php": LanguageCapability(
        language="PHP",
        extensions={".php"},
        config_files={"composer.json", "composer.lock"},
        install_commands=["composer install"],
        lint_commands=["php -l **/*.php", "vendor/bin/phpcs"],
        test_commands=["vendor/bin/phpunit"],
        build_commands=[],
        format_commands=["vendor/bin/phpcbf"]
    ),
    "ruby": LanguageCapability(
        language="Ruby",
        extensions={".rb"},
        config_files={"Gemfile", "Gemfile.lock", ".rubocop.yml"},
        install_commands=["bundle install"],
        lint_commands=["rubocop -A"],
        test_commands=["rspec", "rake test"],
        build_commands=["rake build"],
        format_commands=["rubocop -A"]
    ),
    "elixir": LanguageCapability(
        language="Elixir",
        extensions={".ex", ".exs"},
        config_files={"mix.exs", "mix.lock"},
        install_commands=["mix deps.get"],
        lint_commands=["mix format --check-formatted", "mix credo"],
        test_commands=["mix test"],
        build_commands=["mix compile"],
        format_commands=["mix format"]
    ),
    "erlang": LanguageCapability(
        language="Erlang",
        extensions={".erl", ".hrl"},
        config_files={"rebar.config", "rebar.lock"},
        install_commands=["rebar3 get-deps"],
        lint_commands=["rebar3 dialyzer"],
        test_commands=["rebar3 eunit"],
        build_commands=["rebar3 compile"],
        format_commands=[]
    ),
    "dart": LanguageCapability(
        language="Dart/Flutter",
        extensions={".dart"},
        config_files={"pubspec.yaml", "pubspec.lock"},
        install_commands=["dart pub get", "flutter pub get"],
        lint_commands=["dart analyze"],
        test_commands=["dart test", "flutter test"],
        build_commands=["dart compile exe", "flutter build"],
        format_commands=["dart format ."]
    ),
    "swift": LanguageCapability(
        language="Swift",
        extensions={".swift"},
        config_files={"Package.swift", ".xcodeproj", ".xcworkspace"},
        install_commands=["swift package resolve"],
        lint_commands=["swiftlint"],
        test_commands=["swift test"],
        build_commands=["swift build"],
        format_commands=["swiftformat ."]
    ),
    "objectivec": LanguageCapability(
        language="Objective-C",
        extensions={".m", ".mm", ".h"},
        config_files={".xcodeproj", ".xcworkspace"},
        install_commands=[],
        lint_commands=["clang-tidy *.m"],
        test_commands=[],
        build_commands=["xcodebuild"],
        format_commands=["clang-format -i *.m *.h"]
    ),
    "kotlin": LanguageCapability(
        language="Kotlin",
        extensions={".kt", ".kts"},
        config_files={"build.gradle.kts", "gradlew"},
        install_commands=["./gradlew dependencies"],
        lint_commands=["ktlint", "./gradlew ktlintCheck"],
        test_commands=["./gradlew test"],
        build_commands=["./gradlew build"],
        format_commands=["ktlint -F", "./gradlew ktlintFormat"]
    ),
    "scala": LanguageCapability(
        language="Scala",
        extensions={".scala"},
        config_files={"build.sbt", "project/build.properties"},
        install_commands=["sbt update"],
        lint_commands=["sbt scalastyle"],
        test_commands=["sbt test"],
        build_commands=["sbt compile"],
        format_commands=["sbt scalafmt"]
    ),
    "r": LanguageCapability(
        language="R",
        extensions={".r", ".R", ".Rmd"},
        config_files={"DESCRIPTION", ".Rprofile"},
        install_commands=["R -e 'install.packages()'"],
        lint_commands=["R -e 'lintr::lint_dir()'"],
        test_commands=["R -e 'devtools::test()'"],
        build_commands=["R CMD build ."],
        format_commands=["R -e 'styler::style_dir()'"]
    ),
    "lua": LanguageCapability(
        language="Lua",
        extensions={".lua"},
        config_files={".luacheckrc"},
        install_commands=["luarocks install"],
        lint_commands=["luacheck ."],
        test_commands=["busted"],
        build_commands=[],
        format_commands=["lua-format -i **/*.lua"]
    ),
    "perl": LanguageCapability(
        language="Perl",
        extensions={".pl", ".pm"},
        config_files={"cpanfile", "Makefile.PL"},
        install_commands=["cpanm --installdeps ."],
        lint_commands=["perlcritic ."],
        test_commands=["prove -l"],
        build_commands=["perl Makefile.PL && make"],
        format_commands=["perltidy **/*.pl"]
    ),
    "haskell": LanguageCapability(
        language="Haskell",
        extensions={".hs", ".lhs"},
        config_files={"stack.yaml", "cabal.project", ".cabal"},
        install_commands=["stack build --only-dependencies", "cabal install --only-dependencies"],
        lint_commands=["hlint ."],
        test_commands=["stack test", "cabal test"],
        build_commands=["stack build", "cabal build"],
        format_commands=["ormolu --mode inplace **/*.hs"]
    ),
    "shell": LanguageCapability(
        language="Shell",
        extensions={".sh", ".bash", ".zsh"},
        config_files=set(),
        install_commands=[],
        lint_commands=["shellcheck **/*.sh"],
        test_commands=["bats test/"],
        build_commands=[],
        format_commands=["shfmt -w ."]
    ),
    "powershell": LanguageCapability(
        language="PowerShell",
        extensions={".ps1", ".psm1"},
        config_files=set(),
        install_commands=[],
        lint_commands=["Invoke-ScriptAnalyzer -Path ."],
        test_commands=["Invoke-Pester"],
        build_commands=[],
        format_commands=[]
    ),
    "terraform": LanguageCapability(
        language="Terraform",
        extensions={".tf", ".tfvars"},
        config_files={"terraform.tfstate", ".terraform.lock.hcl"},
        install_commands=["terraform init"],
        lint_commands=["terraform validate"],
        test_commands=["terraform plan"],
        build_commands=["terraform plan -out=plan"],
        format_commands=["terraform fmt -recursive"]
    ),
    "ansible": LanguageCapability(
        language="Ansible",
        extensions={".yml", ".yaml"},
        config_files={"ansible.cfg", "playbook.yml", "playbooks/"},
        install_commands=["ansible-galaxy install -r requirements.yml"],
        lint_commands=["ansible-lint"],
        test_commands=["molecule test"],
        build_commands=[],
        format_commands=[]
    ),
    "kubernetes": LanguageCapability(
        language="Kubernetes",
        extensions={".yaml", ".yml"},
        config_files={"kustomization.yaml", "Chart.yaml"},
        install_commands=[],
        lint_commands=["kubectl apply --dry-run=client -f .", "kubeval **/*.yaml"],
        test_commands=[],
        build_commands=["kubectl kustomize", "helm package ."],
        format_commands=[]
    ),
    "helm": LanguageCapability(
        language="Helm",
        extensions={".yaml", ".yml", ".tpl"},
        config_files={"Chart.yaml", "values.yaml"},
        install_commands=["helm dependency update"],
        lint_commands=["helm lint"],
        test_commands=["helm test"],
        build_commands=["helm package ."],
        format_commands=[]
    ),
    "docker": LanguageCapability(
        language="Docker",
        extensions=set(),
        config_files={"Dockerfile", "docker-compose.yml", "docker-compose.yaml", ".dockerignore"},
        install_commands=[],
        lint_commands=["hadolint Dockerfile"],
        test_commands=[],
        build_commands=["docker build -t test ."],
        format_commands=[]
    ),
    "protobuf": LanguageCapability(
        language="Protobuf/gRPC",
        extensions={".proto"},
        config_files={"buf.yaml", "buf.gen.yaml"},
        install_commands=[],
        lint_commands=["buf lint", "protoc --lint_out=. **/*.proto"],
        test_commands=[],
        build_commands=["buf generate", "protoc --python_out=. **/*.proto"],
        format_commands=["buf format -w"]
    ),
    "openapi": LanguageCapability(
        language="OpenAPI/Swagger",
        extensions={".yaml", ".yml", ".json"},
        config_files={"openapi.yaml", "swagger.yaml", "openapi.json"},
        install_commands=[],
        lint_commands=["spectral lint openapi.yaml", "swagger-cli validate"],
        test_commands=[],
        build_commands=[],
        format_commands=[]
    ),
    "web": LanguageCapability(
        language="HTML/CSS",
        extensions={".html", ".htm", ".css", ".scss", ".sass", ".less"},
        config_files={".stylelintrc", ".stylelintrc.json"},
        install_commands=[],
        lint_commands=["stylelint **/*.css", "htmlhint **/*.html"],
        test_commands=[],
        build_commands=["sass --style=compressed"],
        format_commands=["prettier -w **/*.html **/*.css"]
    ),
    "config": LanguageCapability(
        language="Config Files",
        extensions={".json", ".jsonc", ".yaml", ".yml", ".toml", ".ini", ".xml", ".env", ".graphql", ".gql", ".editorconfig", ".csv", ".tsv"},
        config_files={"Procfile", "Vagrantfile"},
        install_commands=[],
        lint_commands=["yamllint .", "jsonlint **/*.json"],
        test_commands=[],
        build_commands=[],
        format_commands=["prettier -w **/*.json **/*.yaml **/*.yml"]
    ),
    "makefile": LanguageCapability(
        language="Makefile/CMake",
        extensions=set(),
        config_files={"Makefile", "CMakeLists.txt", "configure.ac"},
        install_commands=[],
        lint_commands=[],
        test_commands=["make test"],
        build_commands=["make", "cmake --build ."],
        format_commands=[]
    ),
    "markdown": LanguageCapability(
        language="Markdown/Docs",
        extensions={".md", ".rst", ".adoc"},
        config_files=set(),
        install_commands=[],
        lint_commands=["markdownlint **/*.md", "mdl ."],
        test_commands=[],
        build_commands=[],
        format_commands=["prettier -w **/*.md"]
    )
}

USER_REGISTRY_PATH = ".anvil/custom_languages.json"

class RepositoryAnalyzer:
    def __init__(self, repo_root: str):
        self.repo_root = pathlib.Path(repo_root)
        self.detected_languages: Dict[str, LanguageCapability] = {}
        self.available_tools: Dict[str, List[str]] = {}
        self.package_manager: Optional[str] = None
        self._load_user_registry()
    
    def _load_user_registry(self):
        user_registry_file = self.repo_root / USER_REGISTRY_PATH
        if user_registry_file.exists():
            try:
                with open(user_registry_file, 'r') as f:
                    user_languages = json.load(f)
                    for lang_key, lang_data in user_languages.items():
                        LANGUAGE_REGISTRY[lang_key] = LanguageCapability(**lang_data)
            except Exception:
                pass
    
    def detect_repo_capabilities(self) -> Dict[str, LanguageCapability]:
        extensions_found: Set[str] = set()
        config_files_found: Set[str] = set()
        
        for p in self.repo_root.rglob('*'):
            if not p.is_file():
                continue
            if any(part in p.parts for part in ['.git', 'node_modules', '.venv', '__pycache__', '.terraform']):
                continue
            extensions_found.add(p.suffix.lower())
            config_files_found.add(p.name)
        
        self.package_manager = self._detect_package_manager(config_files_found)
        
        for lang_key, capability in LANGUAGE_REGISTRY.items():
            if capability.extensions & extensions_found or capability.config_files & config_files_found:
                self.detected_languages[lang_key] = capability
                self.available_tools[lang_key] = self._detect_available_tools(capability)
        
        return self.detected_languages
    
    def _detect_package_manager(self, config_files: Set[str]) -> Optional[str]:
        if "pnpm-lock.yaml" in config_files:
            return "pnpm"
        elif "yarn.lock" in config_files:
            return "yarn"
        elif "package-lock.json" in config_files:
            return "npm"
        return None
    
    def _detect_available_tools(self, capability: LanguageCapability) -> List[str]:
        available = []
        all_commands = (
            capability.install_commands +
            capability.lint_commands +
            capability.test_commands +
            capability.build_commands +
            capability.format_commands
        )
        
        for cmd in all_commands:
            if not cmd:
                continue
            tool = cmd.split()[0]
            
            if tool.startswith('./'):
                if (self.repo_root / tool).exists():
                    available.append(tool)
            elif shutil.which(tool):
                available.append(tool)
        
        return list(set(available))
    
    def _filter_by_package_manager(self, commands: List[str]) -> List[str]:
        if not self.package_manager:
            return commands
        
        filtered = []
        for cmd in commands:
            if any(pm in cmd for pm in ['npm', 'yarn', 'pnpm']):
                if self.package_manager in cmd:
                    filtered.append(cmd)
            else:
                filtered.append(cmd)
        
        return filtered if filtered else commands
    
    def install_commands(self) -> List[Tuple[str, str]]:
        commands = []
        for lang_key, capability in self.detected_languages.items():
            lang_commands = self._filter_by_package_manager(capability.install_commands)
            for cmd in lang_commands:
                tool = cmd.split()[0]
                if tool.startswith('./') or tool in self.available_tools.get(lang_key, []):
                    commands.append((capability.language, cmd))
                    break
        return commands
    
    def lint_commands(self) -> List[Tuple[str, str]]:
        commands = []
        for lang_key, capability in self.detected_languages.items():
            for cmd in capability.lint_commands:
                tool = cmd.split()[0]
                if tool.startswith('./') or tool in self.available_tools.get(lang_key, []):
                    commands.append((capability.language, cmd))
        return commands
    
    def test_commands(self) -> List[Tuple[str, str]]:
        commands = []
        for lang_key, capability in self.detected_languages.items():
            lang_commands = self._filter_by_package_manager(capability.test_commands)
            for cmd in lang_commands:
                tool = cmd.split()[0]
                if tool.startswith('./') or tool in self.available_tools.get(lang_key, []):
                    commands.append((capability.language, cmd))
                    break
        return commands
    
    def build_commands(self) -> List[Tuple[str, str]]:
        commands = []
        for lang_key, capability in self.detected_languages.items():
            lang_commands = self._filter_by_package_manager(capability.build_commands)
            for cmd in lang_commands:
                tool = cmd.split()[0]
                if tool.startswith('./') or tool in self.available_tools.get(lang_key, []):
                    commands.append((capability.language, cmd))
                    break
        return commands
    
    def format_commands(self) -> List[Tuple[str, str]]:
        commands = []
        for lang_key, capability in self.detected_languages.items():
            for cmd in capability.format_commands:
                tool = cmd.split()[0]
                if tool.startswith('./') or tool in self.available_tools.get(lang_key, []):
                    commands.append((capability.language, cmd))
        return commands
    
    def get_capabilities_summary(self) -> str:
        if not self.detected_languages:
            return "No languages detected"
        
        lines = ["Detected Capabilities:"]
        for lang_key, capability in sorted(self.detected_languages.items(), key=lambda x: x[1].language):
            tools = self.available_tools.get(lang_key, [])
            tools_str = f" ({', '.join(tools[:3])}{'...' if len(tools) > 3 else ''})" if tools else ""
            lines.append(f"  • {capability.language}{tools_str}")
        
        if self.package_manager:
            lines.append(f"\nPackage Manager: {self.package_manager}")
        
        return "\n".join(lines)
