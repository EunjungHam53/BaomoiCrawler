#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script để chạy Baomoi Spider với các tùy chọn khác nhau
"""

import argparse
import subprocess
import sys
from datetime import datetime


def run_spider(args):
    """Chạy spider với các tham số"""
    
    # Tạo tên file output
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if args.category:
        output_file = f"baomoi_{args.category}_{timestamp}.jsonl"
    else:
        output_file = f"baomoi_all_{timestamp}.jsonl"
    
    # Xây dựng lệnh scrapy
    cmd = ['scrapy', 'crawl', 'baomoi']
    
    # Thêm tham số days
    if args.days:
        cmd.extend(['-a', f'days={args.days}'])
    
    # Thêm tham số category
    if args.category:
        cmd.extend(['-a', f'category={args.category}'])
    
    # Thêm output file
    if args.output:
        cmd.extend(['-o', args.output])
    else:
        cmd.extend(['-o', output_file])
    
    # Thêm log level
    if args.loglevel:
        cmd.extend(['-L', args.loglevel])
    
    # Thêm log file
    if args.logfile:
        cmd.extend(['--logfile', args.logfile])
    
    # Thêm các settings tùy chỉnh
    if args.fast:
        cmd.extend([
            '-s', 'DOWNLOAD_DELAY=0.5',
            '-s', 'CONCURRENT_REQUESTS=16',
            '-s', 'AUTOTHROTTLE_ENABLED=False'
        ])
    
    if args.limit:
        cmd.extend(['-s', f'CLOSESPIDER_ITEMCOUNT={args.limit}'])
    
    # In lệnh sẽ chạy
    print("=" * 80)
    print("Chạy lệnh:")
    print(" ".join(cmd))
    print("=" * 80)
    print()
    
    # Chạy lệnh
    try:
        result = subprocess.run(cmd, check=True)
        print()
        print("=" * 80)
        print(f"✅ Hoàn thành! Dữ liệu đã lưu vào: {args.output or output_file}")
        print("=" * 80)
        return result.returncode
    except subprocess.CalledProcessError as e:
        print()
        print("=" * 80)
        print(f"❌ Lỗi khi chạy spider: {e}")
        print("=" * 80)
        return e.returncode
    except KeyboardInterrupt:
        print()
        print("=" * 80)
        print("⚠️  Đã dừng crawling")
        print("=" * 80)
        return 1


def main():
    parser = argparse.ArgumentParser(
        description='Chạy Baomoi Spider với các tùy chọn',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Crawl 7 ngày gần nhất (mặc định)
  python run_spider.py
  
  # Crawl 30 ngày gần nhất
  python run_spider.py -d 30
  
  # Crawl danh mục thể thao, 15 ngày
  python run_spider.py -c the-thao -d 15
  
  # Crawl nhanh (cẩn thận bị chặn)
  python run_spider.py --fast
  
  # Giới hạn 1000 bài viết
  python run_spider.py --limit 1000
  
  # Crawl với log DEBUG
  python run_spider.py -L DEBUG --logfile debug.log
        """
    )
    
    parser.add_argument(
        '-d', '--days',
        type=int,
        default=7,
        help='Số ngày muốn crawl về trước (mặc định: 7)'
    )
    
    parser.add_argument(
        '-c', '--category',
        type=str,
        help='Danh mục cần crawl (ví dụ: the-thao, kinh-doanh, cong-nghe)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Tên file output (mặc định: tự động tạo theo timestamp)'
    )
    
    parser.add_argument(
        '-L', '--loglevel',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Mức độ log (mặc định: INFO)'
    )
    
    parser.add_argument(
        '--logfile',
        type=str,
        help='Lưu log vào file'
    )
    
    parser.add_argument(
        '--fast',
        action='store_true',
        help='Chế độ crawl nhanh (có thể bị chặn)'
    )
    
    parser.add_argument(
        '--limit',
        type=int,
        help='Giới hạn số lượng bài viết'
    )
    
    args = parser.parse_args()
    
    # Chạy spider
    return run_spider(args)


if __name__ == '__main__':
    sys.exit(main())