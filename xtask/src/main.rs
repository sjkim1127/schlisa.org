//! muliti-agent 공통 작업 인터페이스.
//!
//!   cargo xtask doctor      설치된 도구/환경 확인
//!   cargo xtask init        대회용 디렉터리 초기화 (분야/문제 단위)
//!   cargo xtask inventory   문제 파일 목록 + sha256
//!   cargo xtask status      문제별 진행 상황
//!   cargo xtask verify      로컬 풀이 검증 (verify.sh / verify.py / flag.txt)
//!   cargo xtask report      notes/REPORT.md 생성
//!   cargo xtask resources   CPU/RAM/디스크 + 무거운 프로세스
//!
//! 의존성 없이 std 만 씁니다. 외부 요청/플래그 제출은 하지 않습니다.

use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

const CATEGORIES: [&str; 7] = [
    "reversing",
    "pwnable",
    "crypto",
    "web",
    "forensics",
    "automotive",
    "ai",
];

fn main() {
    // `| head` 처럼 파이프가 닫혀도 panic 대신 조용히 종료
    #[cfg(unix)]
    unsafe {
        libc::signal(libc::SIGPIPE, libc::SIG_DFL);
    }

    let args: Vec<String> = env::args().skip(1).collect();
    let cmd = args.first().map(String::as_str).unwrap_or("help");
    let rest: &[String] = if args.len() > 1 { &args[1..] } else { &[] };

    let code = match cmd {
        "doctor" => doctor(),
        "init" => init(rest.first().map(String::as_str)),
        "inventory" => inventory(),
        "status" => status(),
        "verify" => verify(rest.first().map(String::as_str)),
        "report" => report(),
        "resources" => resources(),
        "help" | "-h" | "--help" => {
            help();
            0
        }
        other => {
            eprintln!("알 수 없는 명령: {other}\n");
            help();
            2
        }
    };
    std::process::exit(code);
}

fn help() {
    println!(
        "\
usage: cargo xtask <command>

  doctor      설치된 분석 도구와 python 모듈 확인
  init        분야 디렉터리 초기화 (선택: init <분야>/<문제>)
  inventory   문제 파일 목록과 sha256
  status      문제별 진행 상황 (.status, flag.txt)
  verify      로컬 풀이 검증  verify <분야>/<문제>
  report      notes/REPORT.md 생성
  resources   CPU/RAM/디스크 + 무거운 프로세스

분야: {}",
        CATEGORIES.join(", ")
    );
}

fn cwd() -> PathBuf {
    env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}

fn run(cmd: &str, args: &[&str]) -> String {
    match Command::new(cmd).args(args).output() {
        Ok(o) if o.status.success() => String::from_utf8_lossy(&o.stdout).trim().to_string(),
        _ => String::new(),
    }
}

fn which(cmd: &str) -> Option<PathBuf> {
    let p = Path::new(cmd);
    if p.components().count() > 1 {
        return p.is_file().then(|| p.to_path_buf());
    }
    let paths = env::var_os("PATH")?;
    env::split_paths(&paths)
        .map(|dir| dir.join(cmd))
        .find(|candidate| candidate.is_file())
}

fn py_has(module: &str) -> bool {
    let code = format!("import {module}");
    Command::new("python3")
        .arg("-c")
        .arg(&code)
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .map(|s| s.success())
        .unwrap_or(false)
}

// ---------------------------------------------------------------- doctor

fn doctor() -> i32 {
    println!("== 환경 ==");
    println!("  os   {}", env::consts::OS);
    println!("  arch {}", env::consts::ARCH);
    println!("  cwd  {}", cwd().display());
    println!("  rust {}", run("rustc", &["--version"]));

    let mut missing = 0usize;
    let groups: [(&str, &[&str]); 7] = [
        (
            "core",
            &["git", "python3", "pip3", "jq", "file", "strings", "xxd", "curl", "gh"],
        ),
        (
            "reversing",
            &[
                "kuna",
                "fission_cli",
                "radare2",
                "r2",
                "gdb",
                "objdump",
                "readelf",
                "upx",
                "binwalk",
                "yara",
                "qemu-aarch64-static",
                "z3",
            ],
        ),
        ("pwnable", &["gdb-multiarch", "one_gadget", "patchelf", "seccomp-tools"]),
        ("web", &["ffuf", "gobuster", "sqlmap", "nikto", "whatweb", "nmap"]),
        (
            "forensics",
            &["tshark", "exiftool", "steghide", "zsteg", "fls", "icat", "foremost"],
        ),
        ("automotive", &["candump", "cansend", "caringcaribou"]),
        ("crypto", &["sage", "gp", "ecm", "hashcat", "john"]),
    ];

    for (group, cmds) in groups {
        println!("\n{group}");
        for cmd in cmds {
            match which(cmd) {
                Some(p) => println!("  ok   {:<20} {}", cmd, p.display()),
                None => {
                    println!("  --   {:<20} 없음", cmd);
                    missing += 1;
                }
            }
        }
    }

    let mods: [(&str, &str); 16] = [
        ("pwn", "pwntools"),
        ("angr", "angr"),
        ("z3", "z3-solver"),
        ("capstone", "capstone"),
        ("unicorn", "unicorn"),
        ("gmpy2", "gmpy2"),
        ("fpylll", "fpylll"),
        ("sympy", "sympy"),
        ("Crypto", "pycryptodome"),
        ("volatility3", "volatility3"),
        ("pydicom", "pydicom"),
        ("can", "python-can"),
        ("playwright", "playwright"),
        ("torch", "torch"),
        ("fickling", "fickling"),
        ("httpx", "httpx"),
    ];
    println!("\npython");
    for (module, label) in mods {
        if py_has(module) {
            println!("  ok   {label}");
        } else {
            println!("  --   {label} 없음");
        }
    }

    println!("\n없는 CLI {missing}개 (선택 도구 포함)");
    println!("Actions 쪽은 ./ctf doctor 대신 ./ctf kit --cmd \"cargo xtask doctor\"");
    0
}

// ---------------------------------------------------------------- init

fn init(spec: Option<&str>) -> i32 {
    let root = cwd();
    let mut made = 0;

    for cat in CATEGORIES {
        let dir = root.join(cat);
        if !dir.exists() {
            if let Err(e) = fs::create_dir_all(&dir) {
                eprintln!("생성 실패 {}: {e}", dir.display());
                return 1;
            }
            made += 1;
        }
        let keep = dir.join(".gitkeep");
        if !keep.exists() {
            let _ = fs::write(&keep, "");
        }
    }
    if let Err(e) = fs::create_dir_all(root.join("notes")) {
        eprintln!("notes 생성 실패: {e}");
        return 1;
    }

    if let Some(spec) = spec {
        let mut parts = spec.splitn(2, '/');
        let cat = parts.next().unwrap_or("");
        let name = parts.next().unwrap_or("");
        if !CATEGORIES.contains(&cat) || name.is_empty() {
            eprintln!(
                "형식: cargo xtask init <분야>/<문제이름>   (분야: {})",
                CATEGORIES.join(", ")
            );
            return 2;
        }
        let dir = root.join(cat).join(name);
        let _ = fs::create_dir_all(dir.join("files"));
        let readme = dir.join("README.md");
        if !readme.exists() {
            let _ = fs::write(
                &readme,
                format!("# {name}\n\n- 분야: {cat}\n- 상태: todo\n\n## 관찰\n\n## 시도\n\n## 결론\n"),
            );
        }
        for (name, body) in [(".status", "todo\n"), ("files/.gitkeep", "")] {
            let p = dir.join(name);
            if !p.exists() {
                let _ = fs::write(&p, body);
            }
        }
        println!(
            "문제 디렉터리: {}",
            dir.strip_prefix(&root).unwrap_or(&dir).display()
        );
    }

    println!("init 완료 (분야 디렉터리 {made}개 생성)");
    0
}

// ---------------------------------------------------------------- status

fn read_status(dir: &Path) -> String {
    if dir.join("flag.txt").exists() {
        return "solved".to_string();
    }
    match fs::read_to_string(dir.join(".status")) {
        Ok(s) => {
            let t = s.trim();
            if t.is_empty() {
                "todo".to_string()
            } else {
                t.to_string()
            }
        }
        Err(_) => "todo".to_string(),
    }
}

fn challenge_dirs(cat_dir: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    let Ok(rd) = fs::read_dir(cat_dir) else {
        return out;
    };
    for entry in rd.flatten() {
        let path = entry.path();
        let name = entry.file_name().to_string_lossy().into_owned();
        if path.is_dir() && !name.starts_with('.') {
            out.push(path);
        }
    }
    out.sort();
    out
}

fn status() -> i32 {
    let root = cwd();
    let mut total = 0;
    let mut solved = 0;

    for cat in CATEGORIES {
        let dirs = challenge_dirs(&root.join(cat));
        if dirs.is_empty() {
            continue;
        }
        println!("{cat}:");
        for dir in dirs {
            let name = dir
                .file_name()
                .map(|n| n.to_string_lossy().into_owned())
                .unwrap_or_default();
            let st = read_status(&dir);
            total += 1;
            if st == "solved" {
                solved += 1;
            }
            let mut file_count = 0;
            let mut files = Vec::new();
            walk(&dir, &mut files);
            file_count += files.len();
            println!("  {:<28} {:<8} files={}", name, st, file_count);
        }
    }

    if total == 0 {
        println!("아직 문제 디렉터리가 없습니다 → cargo xtask init <분야>/<문제이름>");
    } else {
        println!("\n{solved}/{total} solved");
    }
    0
}

// ---------------------------------------------------------------- inventory

fn walk(dir: &Path, out: &mut Vec<PathBuf>) {
    let Ok(rd) = fs::read_dir(dir) else {
        return;
    };
    let mut entries: Vec<_> = rd.flatten().collect();
    entries.sort_by_key(|e| e.file_name());
    for entry in entries {
        let path = entry.path();
        let name = entry.file_name().to_string_lossy().into_owned();
        if name.starts_with('.') {
            continue;
        }
        if path.is_dir() {
            walk(&path, out);
        } else if path.is_file() {
            out.push(path);
        }
    }
}

fn sha256(path: &Path) -> String {
    let attempts: [(&str, Vec<&str>); 2] = [
        ("sha256sum", vec![]),
        ("shasum", vec!["-a", "256"]),
    ];
    for (cmd, args) in attempts {
        if let Ok(out) = Command::new(cmd).args(&args).arg(path).output() {
            if out.status.success() {
                let text = String::from_utf8_lossy(&out.stdout);
                if let Some(hash) = text.split_whitespace().next() {
                    return hash.to_string();
                }
            }
        }
    }
    "?".to_string()
}

fn inventory() -> i32 {
    let root = cwd();
    let mut files = Vec::new();
    for cat in CATEGORIES {
        walk(&root.join(cat), &mut files);
    }
    files.sort();

    if files.is_empty() {
        println!("문제 파일이 없습니다 → cargo xtask init <분야>/<문제이름>");
        return 0;
    }

    println!("{:<58} {:>10}  sha256", "path", "bytes");
    for file in &files {
        let rel = file.strip_prefix(&root).unwrap_or(file);
        let size = fs::metadata(file).map(|m| m.len()).unwrap_or(0);
        println!("{:<58} {:>10}  {}", rel.display(), size, sha256(file));
    }
    println!("\n{}개 파일", files.len());
    0
}

// ---------------------------------------------------------------- verify

fn verify(target: Option<&str>) -> i32 {
    let root = cwd();
    let Some(target) = target else {
        eprintln!("usage: cargo xtask verify <분야>/<문제>");
        return 2;
    };
    let dir = root.join(target);
    if !dir.is_dir() {
        eprintln!("없음: {}", dir.display());
        return 2;
    }

    for (name, runner) in [("verify.sh", "bash"), ("verify.py", "python3")] {
        let script = dir.join(name);
        if script.is_file() {
            println!("실행: {}", script.display());
            return match Command::new(runner).arg(&script).status() {
                Ok(s) if s.success() => {
                    println!("검증 통과");
                    0
                }
                Ok(s) => {
                    eprintln!("검증 실패 (exit {})", s.code().unwrap_or(-1));
                    1
                }
                Err(e) => {
                    eprintln!("실행 오류: {e}");
                    1
                }
            };
        }
    }

    if let Ok(text) = fs::read_to_string(dir.join("flag.txt")) {
        let flag = text.trim();
        let ok = flag.starts_with("LISATHON{") && flag.ends_with('}');
        println!("flag 형식: {}", if ok { "OK" } else { "불일치" });
        return if ok { 0 } else { 1 };
    }

    eprintln!("verify.sh / verify.py / flag.txt 가 없습니다");
    1
}

// ---------------------------------------------------------------- report

fn report() -> i32 {
    let root = cwd();
    let mut md = String::new();
    md.push_str("# CTF 진행 리포트\n\n");
    md.push_str(&format!(
        "생성: {}\n\n",
        run("date", &["-u", "+%Y-%m-%d %H:%M:%SZ"])
    ));
    md.push_str("## 진행 상황\n\n| 분야 | 문제 | 상태 | 파일 |\n|---|---|---|---|\n");

    let mut total = 0;
    let mut solved = 0;
    for cat in CATEGORIES {
        for dir in challenge_dirs(&root.join(cat)) {
            let name = dir
                .file_name()
                .map(|n| n.to_string_lossy().into_owned())
                .unwrap_or_default();
            let st = read_status(&dir);
            let mut files = Vec::new();
            walk(&dir, &mut files);
            total += 1;
            if st == "solved" {
                solved += 1;
            }
            md.push_str(&format!("| {cat} | {name} | {st} | {} |\n", files.len()));
        }
    }
    md.push_str(&format!("\n합계: {solved}/{total} solved\n\n"));

    md.push_str("## 파일 인벤토리\n\n| 경로 | 크기 | sha256 |\n|---|---|---|\n");
    let mut files = Vec::new();
    for cat in CATEGORIES {
        walk(&root.join(cat), &mut files);
    }
    files.sort();
    for file in &files {
        let rel = file.strip_prefix(&root).unwrap_or(file);
        let size = fs::metadata(file).map(|m| m.len()).unwrap_or(0);
        md.push_str(&format!("| {} | {size} | {} |\n", rel.display(), sha256(file)));
    }

    let notes = root.join("notes");
    if let Err(e) = fs::create_dir_all(&notes) {
        eprintln!("notes 생성 실패: {e}");
        return 1;
    }
    if let Err(e) = fs::write(notes.join("REPORT.md"), md) {
        eprintln!("리포트 쓰기 실패: {e}");
        return 1;
    }
    println!("notes/REPORT.md 갱신 ({solved}/{total} solved, {}개 파일)", files.len());
    0
}

// ---------------------------------------------------------------- resources

fn resources() -> i32 {
    println!("== 리소스 ==");
    if env::consts::OS == "macos" {
        println!("load   {}", run("sysctl", &["-n", "vm.loadavg"]));
        println!("cpu    {} cores", run("sysctl", &["-n", "hw.ncpu"]));
        let top = run("top", &["-l", "1", "-n", "0"]);
        if let Some(line) = top.lines().find(|l| l.contains("PhysMem")) {
            println!("mem    {}", line.trim());
        }
        println!("\n{}", run("df", &["-h", "."]));
        let ps = run("ps", &["-Ao", "pcpu,pmem,rss,comm", "-r"]);
        println!("\n{}", ps.lines().take(12).collect::<Vec<_>>().join("\n"));
    } else {
        let load = fs::read_to_string("/proc/loadavg").unwrap_or_default();
        println!("load   {}", load.trim());
        println!("cpu    {} cores", run("nproc", &[]));
        let mem = fs::read_to_string("/proc/meminfo").unwrap_or_default();
        for key in ["MemTotal", "MemAvailable"] {
            if let Some(line) = mem.lines().find(|l| l.starts_with(key)) {
                println!("{key:<12} {}", line.trim());
            }
        }
        println!("\n{}", run("df", &["-h", "."]));
        let ps = run("ps", &["-eo", "pcpu,pmem,rss,comm", "--sort=-pcpu"]);
        println!("\n{}", ps.lines().take(12).collect::<Vec<_>>().join("\n"));
    }

    let procs = run("ps", &["-Ao", "comm"]);
    let keywords = ["python", "qemu", "z3", "sage", "java", "ghidra", "angr", "node"];
    let heavy: Vec<String> = procs
        .lines()
        .map(|l| l.to_lowercase())
        .filter(|l| keywords.iter().any(|k| l.contains(k)))
        .collect();
    println!("\n무거운 프로세스 {}개 (python/qemu/z3/sage/java/ghidra/node)", heavy.len());
    if heavy.len() > 6 {
        println!("! 동시 실행이 많습니다 — 24GB 에서는 스왑으로 느려질 수 있으니 에이전트 병렬 수를 줄이세요");
    }
    println!("\n권장: 무거운 에뮬레이션/SMT 는 ./ctf pwn / ./ctf rev 로 Actions 에 넘기기");
    0
}
