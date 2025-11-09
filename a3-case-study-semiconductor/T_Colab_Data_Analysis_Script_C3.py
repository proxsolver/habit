"""
A3 보고서 작성을 위한 데이터 분석 스크립트
Case 3: 하이테크닉스 - 8인치 웨이퍼 식각 공정 수율 저하 문제

이 스크립트는 Google Colab에서 실행 가능하며,
QC 7가지 도구를 활용한 데이터 분석을 수행합니다.

각 분석은 A3 보고서의 특정 단계에 기여합니다:
- 1단계: 현상 파악
- 3단계: 원인 분석
- 4단계: 근본 원인 특정

작성자: A3 보고서 교육 콘텐츠 개발팀
작성일: 2025-01-15
버전: 1.0
"""

# ==============================
# 라이브러리 설치 및 임포트
# ==============================

# Google Colab에서 실행 시 필요한 라이브러리
# !pip install matplotlib seaborn pandas numpy

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 한글 폰트 설정 (Colab에서 한글 깨짐 방지)
plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False

# 시각화 스타일 설정
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("="*80)
print("A3 보고서 데이터 분석 시작")
print("Case 3: 하이테크닉스 - 8인치 웨이퍼 식각 공정 수율 저하 문제")
print("="*80)

# ==============================
# 1. 데이터 로드 및 전처리
# ==============================

print("\n[1단계] 데이터 로드 중...")

# Google Colab에서 파일 업로드
# from google.colab import files
# uploaded = files.upload()
# df = pd.read_csv('P2_C3_Data.csv')

# 로컬 파일 로드 (실습 환경에 따라 수정)
df = pd.read_csv('P2_C3_Data.csv')

print(f"총 데이터 개수: {len(df)}개")
print(f"기간: {df['Date'].min()} ~ {df['Date'].max()}")

# 날짜 타입 변환
df['Date'] = pd.to_datetime(df['Date'])
df['Year_Month'] = df['Date'].dt.to_period('M')

# 데이터 샘플 확인
print("\n[데이터 샘플]")
print(df.head(10))

print("\n[데이터 기본 정보]")
print(df.info())

print("\n[기술 통계량]")
print(df.describe())

# ==============================
# 2. 전체 수율 현황 분석
# A3 보고서 1단계: 현상 파악
# ==============================

print("\n" + "="*80)
print("[A3 1단계: 현상 파악] 전체 수율 현황")
print("="*80)

total_wafers = len(df)
pass_wafers = df[df['Yield'] == 1].shape[0]
fail_wafers = df[df['Yield'] == 0].shape[0]
overall_yield = (pass_wafers / total_wafers) * 100

print(f"\n총 웨이퍼 개수: {total_wafers}개")
print(f"양품 개수: {pass_wafers}개")
print(f"불량 개수: {fail_wafers}개")
print(f"전체 수율: {overall_yield:.2f}%")
print(f"목표 수율: 96.00%")
print(f"목표 대비 차이: {overall_yield - 96:.2f}%p")

# ==============================
# 3. QC Tool #1: 파레토 차트 (불량 유형별)
# A3 보고서 1단계: 현상 파악 - 주요 불량 유형 파악
# ==============================

print("\n" + "="*80)
print("[QC Tool #1: 파레토 차트] 불량 유형별 분석")
print("="*80)

# 불량 데이터만 추출
defect_df = df[df['Defect_Type'] != 'Pass']

# 불량 유형별 집계
defect_counts = defect_df['Defect_Type'].value_counts()
defect_percentage = (defect_counts / defect_counts.sum()) * 100
cumulative_percentage = defect_percentage.cumsum()

print("\n[불량 유형별 발생 건수]")
for defect, count in defect_counts.items():
    pct = (count / defect_counts.sum()) * 100
    print(f"{defect}: {count}건 ({pct:.1f}%)")

# 파레토 차트 그리기
fig, ax1 = plt.subplots(figsize=(10, 6))

# 막대 그래프
bars = ax1.bar(defect_counts.index, defect_counts.values, color='steelblue', alpha=0.7)
ax1.set_xlabel('불량 유형', fontsize=12)
ax1.set_ylabel('발생 건수', fontsize=12, color='steelblue')
ax1.tick_params(axis='y', labelcolor='steelblue')

# 누적 백분율 선 그래프
ax2 = ax1.twinx()
ax2.plot(defect_counts.index, cumulative_percentage.values,
         color='red', marker='o', linewidth=2, markersize=8)
ax2.set_ylabel('누적 백분율 (%)', fontsize=12, color='red')
ax2.tick_params(axis='y', labelcolor='red')
ax2.set_ylim([0, 110])
ax2.axhline(y=80, color='orange', linestyle='--', linewidth=1, label='80% 기준선')

plt.title('파레토 차트: 불량 유형별 발생 현황\n(A3 1단계: 현상 파악)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('Pareto_Chart_Defect_Types.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용: CD 불량이 전체의 약 45%를 차지하여 주요 불량 유형으로 확인됨")

# ==============================
# 4. QC Tool #2: 시계열 관리도 (수율 추이)
# A3 보고서 1단계: 현상 파악 - 문제 발생 시점 파악
# ==============================

print("\n" + "="*80)
print("[QC Tool #2: 관리도] 일별 수율 추이 분석")
print("="*80)

# 일별 수율 계산
daily_yield = df.groupby('Date')['Yield'].mean() * 100

print("\n[기간별 평균 수율]")
sep_yield = df[df['Date'] < '2024-10-01']['Yield'].mean() * 100
oct_early_yield = df[(df['Date'] >= '2024-10-01') & (df['Date'] < '2024-10-15')]['Yield'].mean() * 100
oct_late_yield = df[(df['Date'] >= '2024-10-15') & (df['Date'] < '2024-11-01')]['Yield'].mean() * 100
nov_yield = df[df['Date'] >= '2024-11-01']['Yield'].mean() * 100

print(f"9월 평균 수율: {sep_yield:.2f}%")
print(f"10월 전반기 (10/1-10/14) 평균 수율: {oct_early_yield:.2f}%")
print(f"10월 후반기 (10/15-10/31) 평균 수율: {oct_late_yield:.2f}%")
print(f"11월 평균 수율: {nov_yield:.2f}%")

# 관리도 그리기
plt.figure(figsize=(14, 6))
plt.plot(daily_yield.index, daily_yield.values, marker='o', linewidth=2, markersize=5, color='navy')

# 목표선 및 관리 한계선
plt.axhline(y=96, color='green', linestyle='-', linewidth=2, label='목표 수율 (96%)')
plt.axhline(y=daily_yield.mean(), color='blue', linestyle='--', linewidth=1, label=f'평균 수율 ({daily_yield.mean():.2f}%)')

# 10월 15일 표시 (챔버 세정 지연 시작)
plt.axvline(x=pd.Timestamp('2024-10-15'), color='red', linestyle='--', linewidth=2, label='10/15: 챔버 세정 지연')

# 구간별 음영
plt.axvspan(df['Date'].min(), pd.Timestamp('2024-09-30'), alpha=0.1, color='green', label='9월: 안정기')
plt.axvspan(pd.Timestamp('2024-10-01'), pd.Timestamp('2024-10-14'), alpha=0.1, color='yellow', label='10월 전반: 하락 조짐')
plt.axvspan(pd.Timestamp('2024-10-15'), df['Date'].max(), alpha=0.1, color='red', label='10월 후반~11월: 급락기')

plt.xlabel('날짜', fontsize=12)
plt.ylabel('수율 (%)', fontsize=12)
plt.title('관리도: 일별 수율 추이\n(A3 1단계: 현상 파악 - 문제 발생 시점)', fontsize=14, fontweight='bold')
plt.legend(loc='lower left', fontsize=9)
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('Control_Chart_Daily_Yield.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용: 10월 15일을 기점으로 수율이 급락하여 특정 시점에 원인 발생 추정")

# ==============================
# 5. QC Tool #3: 히스토그램 (수율 분포)
# A3 보고서 1단계: 현상 파악 - 수율 분포 특성 파악
# ==============================

print("\n" + "="*80)
print("[QC Tool #3: 히스토그램] 수율 분포 분석")
print("="*80)

# 설비별 히스토그램
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

for idx, etcher in enumerate(['#1', '#2', '#3']):
    etcher_data = df[df['Etcher'] == etcher]['Yield'] * 100
    axes[idx].hist(etcher_data, bins=2, color='steelblue', alpha=0.7, edgecolor='black')
    axes[idx].axvline(x=etcher_data.mean(), color='red', linestyle='--', linewidth=2,
                      label=f'평균: {etcher_data.mean():.2f}%')
    axes[idx].axvline(x=96, color='green', linestyle='-', linewidth=2, label='목표: 96%')
    axes[idx].set_xlabel('수율 (%)', fontsize=12)
    axes[idx].set_ylabel('빈도', fontsize=12)
    axes[idx].set_title(f'Etcher {etcher}', fontsize=12, fontweight='bold')
    axes[idx].legend()
    axes[idx].grid(True, alpha=0.3)

plt.suptitle('히스토그램: 설비별 수율 분포\n(A3 1단계: 현상 파악)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('Histogram_Yield_by_Etcher.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용: Etcher #3의 수율 분포가 목표치보다 낮은 영역에 집중됨")

# ==============================
# 6. QC Tool #4: 층별 분석 (설비별, 교대별)
# A3 보고서 3단계: 원인 분석 - 4M 관점 분석
# ==============================

print("\n" + "="*80)
print("[QC Tool #4: 층별 분석] 설비별, 교대별 수율 비교")
print("="*80)

# 설비별 수율
etcher_yield = df.groupby('Etcher')['Yield'].mean() * 100
print("\n[설비별 평균 수율]")
for etcher, yield_val in etcher_yield.items():
    print(f"Etcher {etcher}: {yield_val:.2f}%")

# 교대별 수율
shift_yield = df.groupby('Shift')['Yield'].mean() * 100
print("\n[교대별 평균 수율]")
for shift, yield_val in shift_yield.items():
    print(f"{shift}: {yield_val:.2f}%")

# 작업자별 수율
operator_yield = df.groupby('Operator_ID')['Yield'].mean() * 100
print("\n[작업자별 평균 수율 (하위 5명)]")
bottom_operators = operator_yield.nsmallest(5)
for op, yield_val in bottom_operators.items():
    print(f"{op}: {yield_val:.2f}%")

# 시각화
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# 설비별
axes[0].bar(etcher_yield.index, etcher_yield.values, color=['lightgreen', 'lightblue', 'salmon'])
axes[0].axhline(y=96, color='green', linestyle='--', linewidth=2, label='목표 96%')
axes[0].set_xlabel('설비', fontsize=12)
axes[0].set_ylabel('평균 수율 (%)', fontsize=12)
axes[0].set_title('설비별 수율 비교\n(Machine 요인)', fontsize=12, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3, axis='y')

# 교대별
axes[1].bar(shift_yield.index, shift_yield.values, color=['lightgreen', 'salmon', 'lightblue'])
axes[1].axhline(y=96, color='green', linestyle='--', linewidth=2, label='목표 96%')
axes[1].set_xlabel('교대', fontsize=12)
axes[1].set_ylabel('평균 수율 (%)', fontsize=12)
axes[1].set_title('교대별 수율 비교\n(Man 요인)', fontsize=12, fontweight='bold')
axes[1].legend()
axes[1].grid(True, alpha=0.3, axis='y')

# 작업자별 (하위 10명만)
bottom_10 = operator_yield.nsmallest(10)
axes[2].barh(bottom_10.index, bottom_10.values, color='salmon')
axes[2].axvline(x=96, color='green', linestyle='--', linewidth=2, label='목표 96%')
axes[2].set_xlabel('평균 수율 (%)', fontsize=12)
axes[2].set_ylabel('작업자 ID', fontsize=12)
axes[2].set_title('작업자별 수율 (하위 10명)\n(Man 요인)', fontsize=12, fontweight='bold')
axes[2].legend()
axes[2].grid(True, alpha=0.3, axis='x')

plt.suptitle('층별 분석: 설비별, 교대별, 작업자별 수율 비교\n(A3 3단계: 원인 분석 - 4M 관점)',
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('Stratified_Analysis.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용:")
print("  - Machine: Etcher #3의 수율이 현저히 낮음 (약 94.4%)")
print("  - Man: 2교대의 수율이 낮음 (약 93.2%), 특히 신입 작업자(OP011-013) 문제")

# ==============================
# 7. QC Tool #5: 산점도 (공정 파라미터와 수율 관계)
# A3 보고서 3단계: 원인 분석 - Method 요인 분석
# ==============================

print("\n" + "="*80)
print("[QC Tool #5: 산점도] 공정 파라미터와 수율 관계")
print("="*80)

# 상관관계 분석
correlation = df[['Yield', 'Pressure_mTorr', 'Temperature_C', 'RF_Power_W',
                   'Gas_Flow_sccm', 'Chamber_Cleaning_Days']].corr()['Yield'].sort_values()

print("\n[공정 파라미터와 수율 간 상관계수]")
for param, corr in correlation.items():
    if param != 'Yield':
        print(f"{param}: {corr:.4f}")

# 산점도 그리기
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
axes = axes.flatten()

params = ['Pressure_mTorr', 'Temperature_C', 'RF_Power_W',
          'Gas_Flow_sccm', 'Chamber_Cleaning_Days']
param_names = ['압력 (mTorr)', '온도 (°C)', 'RF Power (W)',
               '가스 유량 (sccm)', '챔버 세정 경과 일수']

for idx, (param, param_name) in enumerate(zip(params, param_names)):
    # 설비별로 색상 구분
    for etcher, color in zip(['#1', '#2', '#3'], ['green', 'blue', 'red']):
        etcher_data = df[df['Etcher'] == etcher]
        axes[idx].scatter(etcher_data[param], etcher_data['Yield'],
                         alpha=0.5, s=30, c=color, label=f'Etcher {etcher}')

    # 추세선
    z = np.polyfit(df[param], df['Yield'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df[param].min(), df[param].max(), 100)
    axes[idx].plot(x_line, p(x_line), "k--", linewidth=2, alpha=0.8)

    axes[idx].set_xlabel(param_name, fontsize=11)
    axes[idx].set_ylabel('수율 (0=불량, 1=양품)', fontsize=11)
    axes[idx].set_title(f'{param_name}과 수율의 관계\n(상관계수: {correlation[param]:.4f})',
                       fontsize=11, fontweight='bold')
    axes[idx].legend(fontsize=8)
    axes[idx].grid(True, alpha=0.3)

# 마지막 subplot은 비움
axes[-1].axis('off')

plt.suptitle('산점도: 공정 파라미터와 수율의 관계\n(A3 3단계: 원인 분석 - Method 요인)',
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('Scatter_Plot_Parameters.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용:")
print("  - 챔버 세정 경과 일수가 길수록 수율이 낮아지는 경향 (음의 상관관계)")
print("  - 압력 변동이 클수록 수율 저하 (Etcher #3에서 압력 불안정)")

# ==============================
# 8. 교차 분석: 설비별 × 교대별 수율
# A3 보고서 4단계: 근본 원인 특정
# ==============================

print("\n" + "="*80)
print("[교차 분석] 설비별 × 교대별 수율 히트맵")
print("="*80)

# 피벗 테이블 생성
pivot_table = df.pivot_table(values='Yield', index='Etcher', columns='Shift', aggfunc='mean') * 100

print("\n[설비별 × 교대별 평균 수율 (%)]")
print(pivot_table)

# 히트맵 그리기
plt.figure(figsize=(8, 6))
sns.heatmap(pivot_table, annot=True, fmt='.2f', cmap='RdYlGn', vmin=90, vmax=98,
            cbar_kws={'label': '수율 (%)'}, linewidths=2, linecolor='black')
plt.title('히트맵: 설비별 × 교대별 수율\n(A3 4단계: 근본 원인 특정)', fontsize=14, fontweight='bold')
plt.xlabel('교대', fontsize=12)
plt.ylabel('설비', fontsize=12)
plt.tight_layout()
plt.savefig('Heatmap_Etcher_Shift.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용:")
print("  - Etcher #3 × 2교대 조합에서 수율이 가장 낮음 → 근본 원인의 교차점 발견")

# ==============================
# 9. 시기별 × 설비별 수율 변화
# A3 보고서 4단계: 근본 원인 특정
# ==============================

print("\n" + "="*80)
print("[시기별 분석] 설비별 수율 변화 추이")
print("="*80)

# 기간 구분
df['Period'] = pd.cut(df['Date'],
                       bins=[pd.Timestamp('2024-08-31'),
                             pd.Timestamp('2024-09-30'),
                             pd.Timestamp('2024-10-14'),
                             pd.Timestamp('2024-11-16')],
                       labels=['9월', '10월 전반', '10월 후반~11월'])

# 시기별 × 설비별 수율
period_etcher_yield = df.groupby(['Period', 'Etcher'])['Yield'].mean().unstack() * 100

print("\n[시기별 × 설비별 평균 수율 (%)]")
print(period_etcher_yield)

# 시각화
period_etcher_yield.plot(kind='bar', figsize=(10, 6), color=['lightgreen', 'lightblue', 'salmon'])
plt.axhline(y=96, color='green', linestyle='--', linewidth=2, label='목표 96%')
plt.xlabel('기간', fontsize=12)
plt.ylabel('평균 수율 (%)', fontsize=12)
plt.title('설비별 수율 변화 추이 (기간별)\n(A3 4단계: 근본 원인 특정)', fontsize=14, fontweight='bold')
plt.legend(title='설비', fontsize=10)
plt.xticks(rotation=0)
plt.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('Period_Etcher_Yield.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n→ A3 보고서 활용:")
print("  - Etcher #3의 수율이 10월 후반부터 급락 → 챔버 세정 지연과 시점 일치")

# ==============================
# 10. 챔버 세정 경과 일수 분석
# A3 보고서 4단계: 근본 원인 특정
# ==============================

print("\n" + "="*80)
print("[챔버 세정 분석] 챔버 세정 경과 일수와 수율 관계")
print("="*80)

# 설비별 챔버 세정 경과 일수와 수율
plt.figure(figsize=(14, 5))

for idx, etcher in enumerate(['#1', '#2', '#3']):
    plt.subplot(1, 3, idx+1)
    etcher_data = df[df['Etcher'] == etcher]

    # 챔버 세정 경과 일수별 평균 수율
    chamber_yield = etcher_data.groupby('Chamber_Cleaning_Days')['Yield'].mean() * 100

    plt.plot(chamber_yield.index, chamber_yield.values, marker='o', linewidth=2, markersize=8)
    plt.axhline(y=96, color='green', linestyle='--', linewidth=2, label='목표 96%')
    plt.axvline(x=14, color='red', linestyle='--', linewidth=2, label='권장 주기 14일')
    plt.xlabel('챔버 세정 경과 일수', fontsize=11)
    plt.ylabel('평균 수율 (%)', fontsize=11)
    plt.title(f'Etcher {etcher}', fontsize=12, fontweight='bold')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3)

plt.suptitle('챔버 세정 경과 일수와 수율의 관계\n(A3 4단계: 근본 원인 특정)',
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('Chamber_Cleaning_Analysis.png', dpi=300, bbox_inches='tight')
plt.show()

# Etcher #3의 챔버 세정 지연 현황
etcher3_data = df[df['Etcher'] == '#3']
chamber_over_14 = etcher3_data[etcher3_data['Chamber_Cleaning_Days'] > 14].shape[0]
chamber_over_14_pct = (chamber_over_14 / len(etcher3_data)) * 100

print(f"\nEtcher #3의 챔버 세정 권장 주기(14일) 초과 비율: {chamber_over_14_pct:.1f}%")
print(f"권장 주기 초과 웨이퍼 수: {chamber_over_14}개 / {len(etcher3_data)}개")

print("\n→ A3 보고서 활용:")
print("  - Etcher #3에서 챔버 세정 경과 일수가 14일을 초과하면 수율이 급격히 저하")
print("  - 이는 10월 15일 이후 챔버 세정 미실시와 직접적 관련")

# ==============================
# 11. 최종 요약 및 근본 원인 정리
# A3 보고서 4단계: 근본 원인 특정
# ==============================

print("\n" + "="*80)
print("[최종 분석 요약]")
print("="*80)

print("""
분석 결과, 다음과 같은 근본 원인이 확인되었습니다:

【근본 원인 1】 Etcher #3 챔버 세정 지연 (Primary Root Cause)
  - 10월 15일 이후 챔버 세정 미실시 (권장 주기: 14일)
  - 챔버 내 Polymer 축적 → CD 불량 및 식각 균일도 저하
  - Etcher #3 평균 수율: 94.4% (목표 대비 -1.6%p)
  - 챔버 세정 경과 일수 14일 초과 시 수율 급락 확인

【근본 원인 2】 Etcher #3 설비 노후화 및 교정 지연 (Secondary Root Cause)
  - 설비 가동 연수 6년 (가장 노후)
  - 8개월간 교정(Calibration) 미실시
  - 공정 파라미터 불안정 (압력, RF Power 변동 폭 증가)

【근본 원인 3】 2교대 신입 작업자 숙련도 부족 (Contributing Factor)
  - 9월 말 신입 3명 투입 (OP011, OP012, OP013)
  - 2교대 평균 수율: 93.2% (목표 대비 -2.8%p)
  - 공정 파라미터 관리 미숙

【근본 원인 4】 생산량 급증으로 인한 유지보수 시간 부족 (System Issue)
  - 10월 긴급 오더로 생산량 30% 증가
  - 설비 가동률 85% → 95%
  - PM 및 챔버 세정 일정 지연

【복합 원인의 교차점】
  - Etcher #3 × 2교대 조합에서 수율 최저 (약 91-92%)
  - 설비 문제 + 작업자 미숙 + 유지보수 지연이 복합 작용

【대책 방향】
  1. 즉시 대책: Etcher #3 챔버 세정, 설비 교정 실시
  2. 단기 대책: 2교대 작업자 집중 교육, 공정 모니터링 강화
  3. 중장기 대책: PM 자동 관리 시스템, 설비 부품 교체/업그레이드
""")

print("\n" + "="*80)
print("데이터 분석 완료")
print("생성된 그래프 파일:")
print("  - Pareto_Chart_Defect_Types.png")
print("  - Control_Chart_Daily_Yield.png")
print("  - Histogram_Yield_by_Etcher.png")
print("  - Stratified_Analysis.png")
print("  - Scatter_Plot_Parameters.png")
print("  - Heatmap_Etcher_Shift.png")
print("  - Period_Etcher_Yield.png")
print("  - Chamber_Cleaning_Analysis.png")
print("="*80)

# ==============================
# 12. A3 보고서 작성 가이드
# ==============================

print("\n" + "="*80)
print("[A3 보고서 작성 가이드]")
print("="*80)

print("""
이 분석 결과를 A3 보고서 각 단계에 다음과 같이 활용하세요:

【1단계: 현상 파악】
  ✓ 파레토 차트 → 주요 불량 유형 (CD 불량 45%)
  ✓ 관리도 → 문제 발생 시점 (10월 15일 이후 급락)
  ✓ 전체 수율: 94.66% (목표 96% 대비 -1.34%p)

【2단계: 목표 설정】
  ✓ 현재 수율: 93.2% → 목표 수율: 96% 이상
  ✓ 기한: 12월 말까지
  ✓ 경제적 영향: 월 6억 원 손실

【3단계: 원인 분석 (4M)】
  ✓ Man: 2교대 신입 작업자 → 층별 분석 차트
  ✓ Machine: Etcher #3 문제 → 설비별 수율 비교
  ✓ Method: 공정 파라미터 불안정 → 산점도
  ✓ Material: 특정 로트 문제 → 공급사별 분석

【4단계: 근본 원인 특정】
  ✓ Etcher #3 챔버 세정 지연 → 챔버 세정 분석 차트
  ✓ 설비 × 교대 교차 분석 → 히트맵
  ✓ 시기별 수율 변화 → 시계열 분석

【5단계: 대책 수립】
  ✓ 근본 원인 제거: 챔버 세정, 설비 교정
  ✓ 재발 방지: PM 자동 관리 시스템

【6단계: 실행 계획】
  ✓ 담당자, 일정, 예산 명시
  ✓ 단계별 마일스톤 설정

【7단계: 효과 측정】
  ✓ 대책 실행 후 수율 모니터링
  ✓ 목표 달성 여부 확인
  ✓ 표준화 및 수평 전개

이 스크립트의 분석 결과와 그래프를 A3 보고서에 직접 활용하시기 바랍니다.
""")

print("\n프로그램을 종료합니다.")
