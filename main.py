# -*- coding: utf-8 -*-
"""공부시간 CSV를 분석한다. 예) python main.py 영어, python main.py --저장"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 과목명_통일(분류):
    """기록을 읽을 때와 검색할 때 같은 기준으로 과목 이름을 바꾼다."""
    과목표기 = {"수 학": "수학", "Math": "수학", "물 리": "물리",
              "영 어": "영어", "English": "영어", "Programming": "프로그래밍"}
    분류 = 분류.strip()
    return 과목표기.get(분류, 분류)


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        if 설정["이름"] == "공부시간":
            분류 = 과목명_통일(분류)
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """과목별로 [합계, 건수, 최댓값]을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]
        결과[분류][0] += 값
        결과[분류][1] += 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 표_찍기(제목, 표, 단위):
    """값이 큰 과목부터 한 줄씩 출력한다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """과목별 합계, 건수, 최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)
    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 과목_찾기(묶음, 검색어):
    """찾은 과목의 합계, 건수, 최댓값과 한 번당 평균을 보여 준다."""
    과목 = 과목명_통일(검색어)
    if 과목 not in 묶음:
        print("해당 과목의 기록이 없습니다.")
        return

    합계, 건수, 최댓값 = 묶음[과목]
    print("[%s 검색 결과]" % 과목)
    print("합계: %s 분" % format(합계, ","))
    print("건수: %d 건" % 건수)
    print("최댓값: %d 분" % 최댓값)
    print("평균: %.1f 분" % (합계 / 건수))


def 내보내기(묶음, 경로="공부시간_결과.csv"):
    """총 공부시간이 긴 과목부터 한 줄씩 CSV에 쓴다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as 파일:
        쓰기 = csv.writer(파일)
        쓰기.writerow(["과목", "합계(분)", "건수", "최댓값(분)"])
        for 과목 in sorted(묶음, key=lambda k: -묶음[k][0]):
            합계, 건수, 최댓값 = 묶음[과목]
            쓰기.writerow([과목, 합계, 건수, 최댓값])


def main():
    설정 = config.설정()
    인자 = sys.argv[1:]
    if 인자 and 인자[0] == 설정["이름"]:
        인자 = 인자[1:]
    if len(인자) > 1:
        print('사용법: python main.py [과목명 또는 --저장]  (예: python main.py "영 어")')
        return

    행들 = 읽기(설정["파일"])
    남김, 버림 = 정제(행들, 설정)

    if 인자:
        if 인자[0] == "--저장":
            try:
                내보내기(묶기(남김))
                print("공부시간_결과.csv에 저장했습니다.")
            except PermissionError:
                print("저장할 수 없습니다. 결과 파일을 닫고 폴더의 쓰기 권한을 확인하세요.")
        else:
            과목_찾기(묶기(남김), 인자[0])
        return

    print("=== %s 분석 ===" % 설정["이름"])
    print("읽은 행 수: %d" % len(행들))
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
