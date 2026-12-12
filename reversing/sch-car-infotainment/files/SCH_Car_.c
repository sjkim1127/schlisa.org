#include <stdio.h>
#include <stdlib.h>
#include <string.h>
 
/*
 * SCH-Car Infotainment System  v2.3.1 (community patch)
 * -------------------------------------------------------
 * 비공식 네비게이션 펌웨어 패치를 올렸더니...
 * 입력 처리 루틴이 헐거워졌다는 소문이 있다.
 */
 
void engineer_mode(void)
{
    const char FAKE_FLAG[] = "LISATHON{REPLACE_WITH_REAL_FLAG}";

    puts("");
    puts("  ┌───────────────────────────────────────┐");
    puts("  │  [ENGINEER MODE] 숨겨진 진단 콘솔 진입  │");
    puts("  └───────────────────────────────────────┘");
    printf("  UNLOCK CODE: %s\n", FAKE_FLAG);
}
 
void boot_banner(void)
{
    puts("====================================================");
    puts("   SCH-Car  Infotainment  v2.3.1  (community patch) ");
    puts("====================================================");
}
 
void navigation(void)
{
    char destination[32];
 
    printf("목적지를 입력하세요: ");
    scanf("%s", destination);
 
    printf("\n>> '%s' 까지 경로를 탐색합니다...\n", destination);
    printf(">> 예상 소요시간: 23분, 거리 14.2km\n");
}
 
int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stdin, NULL, _IONBF, 0);
 
    boot_banner();
 
    int choice;
    printf("\n자동차의 기능을 선택하세요!\n");
    printf("  0 : 네비게이션 목적지 설정\n");
    printf("  1 : 차문 잠금 설정\n");
    printf("  2 : 실내 공조 설정\n");
    printf("선택> ");
 
    if (scanf("%d", &choice) != 1)
        return 0;
    getchar();
 
    switch (choice) {
        case 0:
            navigation();
            break;
        case 1:
            puts("차문을 잠급니다. 철컹.");
            break;
        case 2:
            puts("실내 온도를 22도로 설정했습니다.");
            break;
        default:
            puts("알 수 없는 기능입니다.");
    }
 
    puts("\n시스템을 종료합니다. 안전운전 하세요!");
    return 0;
}

