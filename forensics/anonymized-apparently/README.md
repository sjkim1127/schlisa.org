# Anonymized, Apparently

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

### 풀이 (Writeup)

**취약점**: 익명화 도구가 `StudyInstanceUID = "1.2.826.0.1." + int(sha256(f"{name}|{birth_year}|{StudyDate+StudyTime}")[:24],16)` 로 UID 를 만든다. 입력(이름, 출생연도, 날짜시간)이 모두 추측/열거 가능하고 솔트/비밀키가 없어 결정적 해시를 오프라인으로 역산(사전 대입)할 수 있다.

**재식별(오프라인)**: `files/anonymized_studies.zip` 의 41개 DICOM 각각에서 StudyDate+StudyTime 을 읽고, `appointments.csv` 의 모든 (name, birth_year) 에 대해 UID 를 계산해 대조 → 41개 모두 1:1 매칭. `release_requested=YES` 는 Maya Okafor(1979) 하나뿐이며 `anon_000.dcm` (20260110 070000) 에 대응.

**요청(라이브 1회)**:
```
GET https://anonymized.ctf.schlisa.org/wado/1.2.826.0.1.73567855883779230597788568377/1.2.826.0.1.3114904487947245039801608109/1.2.826.0.1.64396635480587876431152993441?name=Maya+Okafor&birth_year=1979
```
원본 DICOM 이 반환되었고 (0010,21B0) Additional Patient History 에 진단 노트: `Diagnosis: LISATHON{d3t3rm1n1st1c_u1d_r31d3nt1f1c4t10n}`

재현: `python3 solve.py` (오프라인), `python3 solve.py --live` (요청 1회), `./verify.sh`.
