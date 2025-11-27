#!/usr/bin/env python3
import os
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import subprocess

class NASMonitor:
    def __init__(self, nas_path):
        self.nas_path = nas_path
        self.archive_days = 90
        
    def get_folder_info(self):
        """폴더별 용량과 생성일 정보 수집"""
        folders_info = []
        
        print(f"📁 {self.nas_path} 스캔 중...")
        
        try:
            if not os.path.exists(self.nas_path):
                print(f"❌ 경로를 찾을 수 없습니다: {self.nas_path}")
                return []
                
            for item in Path(self.nas_path).iterdir():
                if item.is_dir() and not item.name.startswith('.'):
                    print(f"   📂 {item.name} 분석 중...")
                    
                    # 폴더 크기 계산
                    folder_size = self.get_folder_size(item)
                    
                    # 생성일 확인
                    created_date = datetime.fromtimestamp(item.stat().st_ctime)
                    days_old = (datetime.now() - created_date).days
                    
                    # 90일 이상 여부 확인
                    needs_archive = days_old >= self.archive_days
                    
                    folders_info.append({
                        'name': item.name,
                        'size_gb': round(folder_size / (1024**3), 2),
                        'created_date': created_date.strftime('%Y-%m-%d'),
                        'days_old': days_old,
                        'needs_archive': needs_archive,
                        'path': str(item)
                    })
                    
        except Exception as e:
            print(f"❌ 에러 발생: {e}")
            
        return sorted(folders_info, key=lambda x: x['days_old'], reverse=True)
    
    def get_folder_size(self, folder_path):
        """폴더 크기 계산 (바이트)"""
        try:
            result = subprocess.run(['du', '-s', str(folder_path)], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                size_kb = int(result.stdout.split()[0])
                return size_kb * 1024  # KB to bytes
            else:
                return 0
        except:
            return 0
    
    def get_total_usage(self):
        """전체 디스크 사용량 정보"""
        try:
            total, used, free = shutil.disk_usage(self.nas_path)
            return {
                'total_tb': round(total / (1024**4), 2),
                'used_tb': round(used / (1024**4), 2),
                'free_tb': round(free / (1024**4), 2),
                'usage_percent': round((used / total) * 100, 1)
            }
        except Exception as e:
            print(f"❌ 디스크 정보 가져오기 실패: {e}")
            return None
    
    def generate_report(self):
        """종합 리포트 생성"""
        print("📊 리포트 생성 중...")
        
        folders = self.get_folder_info()
        disk_info = self.get_total_usage()
        
        if not disk_info:
            print("❌ 디스크 정보를 가져올 수 없습니다.")
            return None
        
        # 90일 이상 폴더들 별도 분류
        archive_candidates = [f for f in folders if f['needs_archive']]
        recent_folders = [f for f in folders if not f['needs_archive']]
        
        print(f"✅ 총 {len(folders)}개 폴더 발견")
        print(f"📦 아카이빙 필요: {len(archive_candidates)}개")
        
        return {
            'timestamp': datetime.now().isoformat(),
            'disk_usage': disk_info,
            'total_folders': len(folders),
            'archive_candidates': len(archive_candidates),
            'folders': folders,
            'archive_list': archive_candidates,
            'recent_list': recent_folders
        }

if __name__ == "__main__":
    print("🎬 Feeldiz NAS 모니터링 시작!")
    
    # ⚠️ 여기를 실제 NAS 경로로 변경하세요!
    nas_path = "/Users/Shared/suuktest"  # 예: "/Volumes/Seoul_Movie_Works"
    
    print(f"📍 NAS 경로: {nas_path}")
    
    monitor = NASMonitor(nas_path)
    report = monitor.generate_report()
    
    if report:
        # JSON 파일로 저장
        output_file = 'nas_report.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 리포트 생성 완료: {output_file}")
    else:
        print("❌ 리포트 생성 실패")

